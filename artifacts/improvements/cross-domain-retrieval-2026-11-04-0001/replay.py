"""Isolated host ranking contrast using the actual pack reader, Granite and FTS."""
from contextlib import ExitStack
import argparse
import json
from math import log
from pathlib import Path
import re
from statistics import median
import tempfile
from time import perf_counter

from nacl.signing import SigningKey
from product.packrag.config import PROFILE, file_sha
from product.packrag.embedding import GraniteEncoder, document_input
from product.packrag.normalization import normalize
from product.packrag.packs import VerifiedPack
from product.packrag.query_unicode import word_terms
from product.packrag.retrieval import Candidate, Query, eligible, exact_alias_matches, merge_candidates, retrieve
from scripts.v13_query_identifier_fixtures import make_pack
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LABOUR = ROOT / 'artifacts/labour-pack'
LAW_CASES = LABOUR / 'host-gpu-model-comparison-2026-11-04-prep-0001/questions.jsonl'
LAW_TRACE = LABOUR / 'host-gpu-model-comparison-2026-11-04-0001/retrieval.jsonl'
LAW_PACK = ROOT / 'export/labour-code-L3-android-dev-0001.kpack'
REPAIR = ROOT / 'artifacts/v1.3/m4/repair-skills-prepared-0001/repair-skills.kpack'
REPAIR_CASES = HERE.parent / 'retrieval-scope-2026-10-28-0002/records.json'
FRESH_REPAIR = ROOT / 'product/tests/fixtures/coverage-revision-development-2026-10-29.json'
DOCS = ROOT / 'vendor/llama.cpp/docs'
DOC_NAMES = ('android', 'build', 'build-profiling', 'docker', 'install', 'models', 'multi-gpu',
             'preset', 'release', 'speculative')
BASE = (PROFILE['sparse_candidate_k'], PROFILE['dense_candidate_k'], PROFILE['rrf_k'])
RANKERS = {'baseline': BASE, 'wide': (64, 64, 60), 'steep': (24, 24, 10), 'wide-steep': (64, 64, 10)}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]


def dump(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def fit_parts(text, fits):
    if fits(text):
        return [text]
    # Prefer paragraph, then line, then whitespace boundaries near the center.
    for separator in (r'\n\n+', r'\n', r'\s+'):
        boundaries = [m for m in re.finditer(separator, text) if len(text) / 4 < m.start() < 3 * len(text) / 4]
        if boundaries:
            split = min(boundaries, key=lambda m: abs(m.start() - len(text) / 2))
            return fit_parts(text[:split.start()], fits) + fit_parts(text[split.end():], fits)
    raise ValueError('Reference span cannot fit without splitting a token string')


def doc_chunks(encoder):
    chunks = []
    for name in DOC_NAMES:
        text = (DOCS / f'{name}.md').read_text(encoding='utf8')
        title = next(line.lstrip('# ') for line in text.splitlines() if re.match(r'^#{1,4} \S', line))
        # Ignore apparent headings inside fenced examples; keep whole code blocks.
        heading, lines, fence, sections = title, [], False, []
        for line in text.splitlines():
            if line.lstrip().startswith(('```', '~~~')):
                fence = not fence
            if not fence and re.match(r'^#{1,4} ', line):
                sections.append((heading, '\n'.join(lines).strip()))
                heading, lines = line.lstrip('# '), []
            else:
                lines.append(line)
        sections.append((heading, '\n'.join(lines).strip()))
        for section, body in sections:
            if not body:
                continue
            blocks = re.split(r'\n\n+', body) if '```' not in body and '~~~' not in body else [body]
            pending = []
            parts = []
            for block in blocks:
                if pending and sum(map(len, pending)) + len(block) > 1250:
                    parts.append('\n\n'.join(pending))
                    pending = []
                pending.append(block)
            parts.append('\n\n'.join(pending))
            def fits(part):
                locator = f'{section} ({name}-000)'
                count = len(encoder.tokenizer.encode(document_input(title, locator, '', part)).ids)
                return count <= encoder.profile['max_input_length'] - 8
            for part in parts:
                for span in fit_parts(part, fits):
                    ident = f'{name}-{len(chunks):03d}'
                    chunks.append(dict(id=ident, source=name, title=title, locator=f'{section} ({ident})',
                                       original=text, text=span))
    return chunks


def software_cases(chunks):
    specs = [
        ('How can I install a prebuilt llama.cpp with the standard Windows package manager?', [('install', 'winget install llama.cpp')]),
        ('What command installs llama.cpp through Homebrew?', [('install', 'brew install llama.cpp')]),
        ('What is the CUDA configuration flag for a local OpenBLAS build on a CPU-only machine?', []),
        ('How can I configure a CPU-only build to use OpenBLAS?', [('build', '-DGGML_BLAS_VENDOR=OpenBLAS')]),
        ('How can I target two different NVIDIA compute capabilities in one CMake build?', [('build', 'CMAKE_CUDA_ARCHITECTURES="86;89"')]),
        ('In pipeline parallel mode, which card owns each layer’s cache?', [('multi-gpu', 'lives on the GPU that owns layer')]),
        ('Which single-GPU selection flag should I use, and how do I hide the first CUDA device from llama.cpp?', [('multi-gpu', 'Pick which one with `--main-gpu`'), ('build', '# Use `CUDA_VISIBLE_DEVICES` to hide the first compute device.')]),
        ('How do I remove the development suffix when building a release, and which script installs official prebuilt release binaries?', [('release', '-DLLAMA_BUILD_IS_DEV=OFF'), ('release', 'downloads pre-built binaries built from the release tag')]),
        ('For speculative decoding without a draft model, how do I require an n-gram to have been seen repeatedly before using it?', [('speculative', 'minimum number of occurrences')]),
        ('Can the n-gram cache load statistics from another file?', [('speculative', 'External statistics can also be loaded')]),
        ('Where can I put a system-wide Windows INI configuration, and does a command-line option override it?', [('preset', '%PROGRAMDATA%\\llama.cpp\\config.ini'), ('preset', 'overridden by ENV variables')]),
        ('How can I select a named Hugging Face preset for llama-server, and where is the user-level configuration on Windows?', [('preset', '-hf user/repo:gpt-oss-120b-hf'), ('preset', '%APPDATA%\\llama.cpp\\config.ini')]),
        ('Which flag turns off Metal at compile time and which CMake flag builds the Vulkan backend?', [('build', 'To disable the Metal build at compile time'), ('build', '-DGGML_VULKAN=')]),
        ('How can I use the published Docker server image and expose port 8080 on the host?', [('docker', 'llama.cpp:server -m /models/7B/ggml-model-q4_0.gguf --port 8080')]),
        ('What is the documented CUDA tensor split ratio for an RTX 5090 paired with a 12 GB card?', []),
        ('What specific Android SDK tools and arm64 ABI do I pass when cross-compiling the CLI from a host machine?', [('android', 'set `ANDROID_NDK` to the NDK root'), ('android', '-DANDROID_ABI=arm64-v8a')]),
    ]
    cases = []
    for index, (question, anchors) in enumerate(specs, 1):
        targets = []
        for source, anchor in anchors:
            matches = [c['id'] for c in chunks if c['source'] == source and anchor in c['text']]
            if not matches:
                raise ValueError((index, source, anchor))
            targets.append(dict(alternatives=matches, anchor=anchor))
        cases.append(dict(id=f'SW-{index:02d}', question=question, targets=targets, as_of='2026-11-04'))
    return cases


def score_ranking(pack, aliases, exact, sparse, dense, scores, profile):
    sparse_k, dense_k, offset = profile
    sr = {key: rank for rank, key in enumerate(sparse[:sparse_k], 1)}
    dr = {key: rank for rank, key in enumerate(dense[:dense_k], 1)}
    candidates = []
    for key in sr.keys() | dr.keys() | exact:
        rrf = sum(1 / (offset + rank) for rank in (sr.get(key), dr.get(key)) if rank is not None)
        candidates.append(Candidate(pack, pack.by_id[key], key in exact, sr.get(key), dr.get(key),
                                    scores[key], rrf, origins=(pack.identity,)))
    candidates.sort(key=lambda candidate: candidate.key)
    ranked, ambiguous = merge_candidates((pack,), candidates, aliases, candidate_wise=True)
    return ranked, ambiguous, set(sr) | set(dr) | exact


def lexical_coverage(ranked, query_terms, postings, corpus_size, cap):
    """Greedily cover novel query vocabulary while keeping the first hit.

    This is a ranking experiment. Matching another word does not prove coverage.
    """
    weights = {term: log((corpus_size + 1) / (len(postings[term]) + 1))
               for term in query_terms if postings[term]}
    total = sum(weights.values())
    if not ranked or not total:
        return ranked[:cap]
    terms = {c.origin_key: {t for t in weights if c.chunk['chunk_id'] in postings[t]} for c in ranked}
    selected = []
    covered = set()
    pending = list(enumerate(ranked, 1))
    while pending and len(selected) < cap:
        if not selected or pending[0][1].exact:
            index = 0
        else:
            def value(item):
                rank, candidate = item
                novel = sum(weights[t] for t in sorted(terms[candidate.origin_key] - covered)) / total
                return 1 / rank + novel, -rank
            index = max(range(len(pending)), key=lambda i: value(pending[i]))
        _, candidate = pending.pop(index)
        covered.update(terms[candidate.origin_key])
        selected.append(candidate)
    return selected


def case_trace(pack, case, encoder, postings, historical):
    query = Query(case['question'], case['as_of'])
    started = perf_counter()
    vector = encoder.encode(query.normalized)
    embedding_ms = (perf_counter() - started) * 1000
    baseline, ambiguous = retrieve((pack,), query, vector, candidate_wise=True)
    started = perf_counter()
    rows = [row for row in pack.chunks if eligible(row, query)]
    allowed = {row['chunk_id'] for row in rows}
    local_aliases = exact_alias_matches(pack, query, allowed)
    exact = set().union(*local_aliases.values())
    prefix = f'{pack.identity[0]}@{pack.identity[1]}:{pack.identity[2]}#'
    aliases = {alias: {prefix + key for key in keys} for alias, keys in local_aliases.items()}
    terms = word_terms(query.normalized)
    expression = ' OR '.join(f'"{term}"' for term in terms)
    sql = ('SELECT c.chunk_id,bm25(chunks_fts) AS score FROM chunks_fts '
           'JOIN chunks c ON c.rowid=chunks_fts.rowid WHERE chunks_fts MATCH ? '
           'ORDER BY score ASC,c.chunk_id ASC')
    sparse = [key for key, _ in pack.db.execute(sql, (expression,)) if key in allowed] if terms else []
    scores = {row['chunk_id']: float(np.dot(pack.vectors[row['dense_row']], vector)) for row in rows}
    dense = sorted(scores, key=lambda key: (-scores[key], key))
    search_ms = (perf_counter() - started) * 1000
    rank_rows = {}
    for name, profile in RANKERS.items():
        started = perf_counter()
        ranked, conflict, branch = score_ranking(pack, aliases, exact, sparse, dense, scores, profile)
        rank_ms = (perf_counter() - started) * 1000
        ids = [c.chunk['chunk_id'] for c in ranked]
        if name == 'baseline':
            assert ranked == baseline and conflict == ambiguous, case['id']
            if historical:
                assert ids == [r['chunk_id'] for r in historical['hits']], case['id']
        rank_rows[name] = dict(ranked=ids, top6=ids[:6], top4=ids[:4], branch=sorted(branch),
                               relevant=[c.chunk['chunk_id'] for c in ranked if c.relevant],
                               ambiguous=conflict, rank_ms=rank_ms)
        if name == 'baseline':
            started = perf_counter()
            selected = lexical_coverage(ranked, terms, postings, len(pack.chunks), 6)
            rank_rows['coverage'] = {**rank_rows['baseline'],
                'top6': [c.chunk['chunk_id'] for c in selected],
                'top4': [c.chunk['chunk_id'] for c in selected[:4]],
                'rank_ms': rank_ms + (perf_counter() - started) * 1000}
    return dict(id=case['id'], question=case['question'], embedding_ms=embedding_ms, search_ms=search_ms,
                ranked=rank_rows)


def metrics(records):
    summary = {}
    for name in records[0]['ranked']:
        supported = [r for r in records if r['targets']]
        negative = [r for r in records if not r['targets']]
        def hits(record, field):
            retrieved = set(record['ranked'][name][field])
            return sum(bool(retrieved.intersection(group)) for group in record['targets'])
        summary[name] = dict(supported=len(supported), negative=len(negative),
            all_required={field: sum(hits(r, field) == len(r['targets']) for r in supported)
                          for field in ('branch', 'ranked', 'top4', 'top6')},
            recall4=sum(hits(r, 'top4') / len(r['targets']) for r in supported) / len(supported),
            rank_p50_ms=median(r['ranked'][name]['rank_ms'] for r in records),
            gains=[r['id'] for r in supported if hits(r, 'top6') == len(r['targets'])
                   and not all(set(r['ranked']['baseline']['top6']).intersection(t) for t in r['targets'])],
            losses=[r['id'] for r in supported if hits(r, 'top6') < len(r['targets'])
                    and all(set(r['ranked']['baseline']['top6']).intersection(t) for t in r['targets'])])
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run', choices=('run-0001', 'run-0002', 'run-0003'))
    out = HERE / parser.parse_args().run
    out.mkdir()
    scratch = out / 'temporary'
    scratch.mkdir()
    tempfile.tempdir = str(scratch)
    encoder = GraniteEncoder(ROOT.parent / 'models/v1.3/granite')
    docs = doc_chunks(encoder)
    software = software_cases(docs)
    law = [dict(id=r['id'], question=r['question'], required=list(map(str, r['required_articles'])),
                as_of='2026-11-04') for r in jsonl(LAW_CASES)]
    repair = [r for r in read(REPAIR_CASES) + read(FRESH_REPAIR)['cases'] if r['dataset'] == 'repair']
    history = {r['case']: r for r in jsonl(LAW_TRACE)}
    files = (LAW_CASES, LAW_TRACE, LAW_PACK, REPAIR, REPAIR_CASES, FRESH_REPAIR, Path(__file__),
             ROOT / 'product/packrag/retrieval.py', ROOT / 'product/config/runtime-profile.json',
             REPAIR.parent / 'public-key.raw', *(DOCS / f'{name}.md' for name in DOC_NAMES))
    freeze = {path.relative_to(ROOT).as_posix(): file_sha(path) for path in files}
    dump(out / 'frozen.json', dict(ranking=RANKERS, chunk_limit=6, source_hashes=freeze,
         software_cases=software, software_chunks=len(docs), law_questions=len(law), repair_questions=len(repair),
         score='Physical top four and six before prompt packing, with zero native completions.'))
    signer = SigningKey.generate()
    doc_pack, doc_ids = make_pack(out, 'software-reference', docs, encoder, signer)
    public = bytes(signer.verify_key)
    (out / 'software-reference-public-key.raw').write_bytes(public)
    docs_by_id = {d['id']: key for d, key in zip(docs, doc_ids, strict=True)}
    cohorts = {'labour': (LAW_PACK, None, law), 'repair': (REPAIR, (REPAIR.parent / 'public-key.raw').read_bytes(), repair),
               'software': (doc_pack, public, software)}
    summary = {}
    for dataset, (path, key, cases) in cohorts.items():
        with VerifiedPack(path, [key] if key else [], developer_mode=True, allow_unsigned_development=key is None) as pack:
            postings = {}
            for chunk in pack.chunks:
                for term in word_terms(normalize(chunk['search_text'])):
                    postings.setdefault(term, set()).add(chunk['chunk_id'])
            postings = _Postings(postings)
            records = []
            for case in cases:
                if dataset == 'software':
                    targets = [[docs_by_id[i] for i in label['alternatives']] for label in case['targets']]
                else:
                    field = 'article' if dataset == 'labour' else 'source_id'
                    targets = [[c['chunk_id'] for c in pack.chunks if c[field] == term] for term in case['required']]
                    if case['id'] == 'DEV-039-fr':
                        # Mark the exact sibling gap already verified in the root-cause trace.
                        targets.append([c['chunk_id'] for c in pack.chunks
                                        if c['article'] == '105' and 'les affaires sociales' in c['canonical_text']])
                assert all(targets), case['id']
                record = case_trace(pack, case, encoder, postings, history.get(case['id']) if dataset == 'labour' else None)
                records.append(dict(**record, targets=targets))
            dump(out / f'{dataset}-cases.json', records)
            dump(out / f'{dataset}-catalog.json', {c['chunk_id']: {k: c[k] for k in
                 ('title', 'source_id', 'locator', 'article', 'canonical_text', 'text_sha256')} for c in pack.chunks})
            summary[dataset] = dict(chunks=len(pack.chunks), embedding_p50_ms=median(r['embedding_ms'] for r in records),
                search_p50_ms=median(r['search_ms'] for r in records), variants=metrics(records))
    assert all(file_sha(ROOT / name) == digest for name, digest in freeze.items())
    dump(out / 'summary.json', summary)
    print(json.dumps(summary, indent=2))


class _Postings(dict):
    def __missing__(self, key):
        return ()


if __name__ == '__main__':
    main()
