"""Host ranking, admission and native-tokenizer benchmark. Zero completions."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from itertools import islice, product
import json
from math import ceil, log
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter

from nacl.signing import SigningKey

from product.packrag.admission import focused_candidates
from product.packrag.config import PROFILE, RuntimeContractError, file_sha
from product.packrag.coverage_context import request_spans_v2
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_policy import GROUNDED
from product.packrag.normalization import normalize
from product.packrag.packs import VerifiedPack
from product.packrag.prompt import prepare
from product.packrag.query_unicode import word_terms
from product.packrag.retrieval import Query, retrieve, retrieve_pack
from scripts.m5_host_runtime import host_server
from scripts.v13_query_identifier_fixtures import make_pack

import repair_fixture


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / 'cross-domain-retrieval-2026-11-04-0001'
DAY = '2026-11-04'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def historical_cases(name):
    labels = read(PRIOR / f'reviewed-{name}-labels.json')
    return [dict(id=r['id'], question=r['question'], requirements=labels[r['id']],
                 kind='multiple' if len(labels[r['id']]) > 1 else 'single' if labels[r['id']] else 'unsupported')
            for r in read(PRIOR / f'run-0003/{name}-cases.json')]


def ids(items):
    return [item.chunk['chunk_id'] for item in items]


def recall(targets, values):
    found = set(values)
    return sum(bool(found.intersection(group)) for group in targets)


def term_set(text):
    return set(word_terms(normalize(text)))


def term_index(pack):
    terms = {row['chunk_id']: term_set(row['search_text']) for row in pack.chunks}
    counts = Counter(t for tokens in terms.values() for t in tokens)
    return terms, {t: log((len(terms) + 1) / (n + 1)) for t, n in counts.items()}


def coverage_order(query, candidates, index):
    """Reserve a slot for the second explicit ask using shortlist terms only."""
    spans = request_spans_v2(query.raw)
    if len(spans) != 2 or not candidates:
        return None, []
    terms, weights = index
    parts = [term_set(span.text) for span in spans]
    distinctive = parts[1] - parts[0]
    protected = [item for item in candidates if item.exact]
    first = next((item for item in candidates if not item.exact), None)
    if first is not None:
        protected.append(first)
    key_set = {item.origin_key for item in protected}
    alternatives = [item for item in candidates if item.origin_key not in key_set and not item.conflicts]
    if not alternatives or not distinctive or any(item.conflicts for item in candidates):
        return None, [span.text for span in spans]

    def support(item):
        return sum(weights.get(t, 0.) for t in sorted(terms[item.chunk['chunk_id']] & distinctive))

    def value(item):
        return support(item) + .25 * sum(weights.get(t, 0.) for t in sorted(terms[item.chunk['chunk_id']] & parts[0])), -item.final_rank

    best = max(alternatives, key=value)
    if support(best) <= max((support(item) for item in protected), default=0.):
        return None, [span.text for span in spans]
    order = protected + [best] + [item for item in alternatives if item != best]
    assert set(ids(order)) == set(ids(candidates)) and len(order) == len(candidates)
    return [item.origin_key for item in order], [span.text for span in spans]


def pack_prompt(query, pack, candidates, backend, order=None):
    if not candidates or not any(item.relevant for item in candidates):
        return dict(state='NO_RELEVANT_EVIDENCE', sources=[])
    try:
        prompt = prepare(query, (pack.identity,), candidates, backend, GROUNDED, selection_order=order)
    except RuntimeContractError as error:
        return dict(state=str(error), sources=[], decisions=[dict(id=d.key, reason=d.reason)
                    for d in error.selection.decisions] if hasattr(error, 'selection') else [])
    return dict(state='PROMPT_READY', prefill=prompt.prefill_tokens, evidence_tokens=prompt.evidence_tokens,
                sources=[dict(id=item.chunk['chunk_id'], text=rep.text)
                         for item, rep in zip(prompt.evidence, prompt.representations, strict=True)],
                decisions=[dict(id=d.key, reason=d.reason) for d in prompt.selection.decisions])


def trace(case, pack, encoder, backend, index):
    query = Query(case['question'], DAY)
    embedding_started = perf_counter()
    vector = encoder.encode(query.normalized)
    encoded = perf_counter()
    shortlist, ambiguous = retrieve((pack,), query, vector, candidate_wise=True)
    searched = perf_counter()
    branch, _ = retrieve_pack(pack, query, vector, limit=False)
    admitted = [] if ambiguous else focused_candidates(shortlist)
    actual = pack_prompt(query, pack, admitted, backend)

    # Selection-only diagnostic. All shortlist members are made eligible for
    # packing, never for generation. The normal admission score is kept above.
    diagnostic = [replace(item, relevant=True) for item in shortlist] if not ambiguous else []
    baseline = pack_prompt(query, pack, diagnostic, backend)
    started = perf_counter()
    order, parts = coverage_order(query, diagnostic, index)
    overhead_ms = (perf_counter() - started) * 1000
    candidate = pack_prompt(query, pack, diagnostic, backend, order) if order else baseline
    targets = case['requirements']

    def in_prompt(value):
        result = []
        for source in value['sources']:
            # A source counts only if the exact canonical span survives rendering.
            if pack.by_id[source['id']]['canonical_text'] == source['text']:
                result.append(source['id'])
        return result

    stages = dict(branch=ids(branch), shortlist=ids(shortlist), top4=ids(shortlist[:4]),
                  admitted=ids(admitted), actual_prompt=in_prompt(actual),
                  rank_prompt=in_prompt(baseline), coverage_prompt=in_prompt(candidate))
    counts = {name: recall(targets, values) for name, values in stages.items()}
    oracle = None
    if targets and counts['shortlist'] == len(targets) and counts['rank_prompt'] < len(targets):
        by_id = {item.chunk['chunk_id']: item for item in diagnostic}
        choices = [[key for key in group if key in by_id] for group in targets]
        combinations = list(islice(product(*choices), 17))
        oracle = 'TRIAL_LIMIT' if len(combinations) > 16 else 'REQUIRED_SET_NOT_PACKED'
        for combo in combinations[:16]:
            needed = set(combo)
            if len(needed) <= PROFILE['max_evidence_chunks']:
                attempt = pack_prompt(query, pack, [row for key, row in by_id.items() if key in needed], backend)
                if recall(targets, in_prompt(attempt)) == len(targets):
                    oracle = 'REQUIRED_SET_FITS'
                    break
    return dict(**case, ambiguous=ambiguous, stage_ids=stages, counts=counts, parts=parts, changed_order=bool(order),
                actual=actual, rank_only=baseline, coverage=candidate, oracle=oracle,
                timings=dict(embedding_ms=(encoded-embedding_started)*1000,
                             retrieval_ms=(searched-encoded)*1000, selector_ms=overhead_ms))


def summarize(records):
    supported = [r for r in records if r['requirements']]
    negative = [r for r in records if not r['requirements']]
    stages = tuple(records[0]['counts'])

    def complete(record, stage):
        return record['counts'][stage] == len(record['requirements'])

    def latency(key):
        values = sorted(r['timings'][key] for r in records)
        return dict(p50=median(values), p95=values[ceil(.95*len(values))-1])

    return dict(questions=len(records), supported=len(supported), unsupported=len(negative),
        recall_at_4=sum(r['counts']['top4']/len(r['requirements']) for r in supported)/len(supported),
        complete={stage: sum(complete(r, stage) for r in supported) for stage in stages},
        multiple={stage: sum(complete(r, stage) for r in supported if len(r['requirements']) > 1) for stage in stages},
        multiple_total=sum(len(r['requirements']) > 1 for r in supported),
        actual_states=dict(Counter(r['actual']['state'] for r in records)),
        unsupported_prompt_ready=[r['id'] for r in negative if r['actual']['state']=='PROMPT_READY'],
        selection_gains=[r['id'] for r in supported if complete(r, 'coverage_prompt') and not complete(r, 'rank_prompt')],
        selection_losses=[r['id'] for r in supported if complete(r, 'rank_prompt') and not complete(r, 'coverage_prompt')],
        oracle=dict(Counter(r['oracle'] for r in supported if r['oracle'])),
        changed_order=sum(r['changed_order'] for r in records),
        timings_ms={name: latency(name) for name in records[0]['timings']})


def main():
    parser = ArgumentParser()
    parser.add_argument('run', choices=('run-0001', 'run-0002'))
    run = HERE / parser.parse_args().run
    run.mkdir()
    scratch = run / 'scratch'
    scratch.mkdir()
    tempfile.tempdir = str(scratch)
    repair_rows = repair_fixture.chunks()
    repair_cases = [dict(id=f'REP-{i:02d}', kind=kind, question=question, fixture_ids=targets, missing=missing)
                    for i, (kind, question, targets, missing) in enumerate(repair_fixture.CASES, 1)]
    base = PRIOR / 'run-0003'
    old = {name: historical_cases(name) for name in ('labour', 'repair', 'software')}
    repair_path = ROOT / 'artifacts/v1.3/m4/repair-skills-prepared-0001/repair-skills.kpack'
    paths = {'labour': (ROOT / 'export/labour-code-L3-android-dev-0001.kpack', None),
             'repair': (repair_path, repair_path.with_name('public-key.raw')),
             'software': (base / 'software-reference.kpack', base / 'software-reference-public-key.raw')}
    pinned = [file for pair in paths.values() for file in pair if file]
    pinned += [Path(__file__), HERE/'repair_fixture.py', *(ROOT/'product/packrag').glob('*.py'),
               *(ROOT/'product/config').glob('*.json'), ROOT/'scripts/m5_host_runtime.py',
               ROOT/'scripts/v13_query_identifier_fixtures.py', ROOT/'kpack_builder/schema.sql',
               *(PRIOR / f'reviewed-{name}-labels.json' for name in old), *(base / f'{name}-cases.json' for name in old)]
    hashes = {str(path.relative_to(ROOT)): file_sha(path) for path in pinned}
    dump(run/'frozen.json', dict(as_of=DAY, policy=GROUNDED.runtime_profile(PROFILE), inputs_sha256=hashes,
                               existing_cases=old, new_repair_cases=repair_cases, new_repair_sources=repair_rows,
                               planned_completions=0, evaluation='Development labels, one active pack per case'))
    encoder = GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    signer = SigningKey.generate()
    path, hashed_ids = make_pack(run, 'repair-stress', repair_rows, encoder, signer)
    pub = run/'repair-stress-public-key.raw'
    pub.write_bytes(bytes(signer.verify_key))
    paths['repair_stress'] = path, pub
    lookup = {row['id']: key for row, key in zip(repair_rows, hashed_ids, strict=True)}
    old['repair_stress'] = [dict(**case, requirements=[[lookup[target]] for target in case['fixture_ids']]) for case in repair_cases]
    summary = {}
    endpoint_counts = Counter()
    with host_server(ROOT.parent, run, policy=GROUNDED) as backend:
        request = backend.request

        def tokenize_only(endpoint, body=None):
            assert endpoint in ('/tokenize', '/apply-template'), endpoint
            endpoint_counts[endpoint] += 1
            return request(endpoint, body)

        backend.request = tokenize_only
        for name, (pack_path, key) in paths.items():
            with VerifiedPack(pack_path, [key.read_bytes()] if key else [], developer_mode=True,
                              allow_unsigned_development=key is None) as pack:
                index = term_index(pack)
                records = []
                expected = {row['id']:row['ranked']['baseline']['ranked'] for row in read(base/f'{name}-cases.json')} if name != 'repair_stress' else {}
                for case in old[name]:
                    assert all(all(k in pack.by_id for k in group) for group in case['requirements']), case['id']
                    record = trace(case, pack, encoder, backend, index)
                    if case['id'] in expected:
                        assert record['stage_ids']['shortlist'] == expected[case['id']], case['id']
                    records.append(record)
                dump(run/f'{name}-cases.json', records)
                dump(run/f'{name}-catalog.json', {row['chunk_id']: {k:row[k] for k in ('source_id','source_title','locator','canonical_text')}
                                                for row in pack.chunks})
                summary[name] = dict(**summarize(records), chunks=len(pack.chunks), calibration=pack.manifest['calibration']['status'],
                                     pack_sha256=file_sha(pack_path), baseline_replays_matched=len(expected))
                print(name, json.dumps(summary[name]), flush=True)
    assert all(file_sha(ROOT/name) == digest for name, digest in hashes.items())
    dump(run/'summary.json', dict(cohorts=summary, endpoints=dict(endpoint_counts), completions=0))


if __name__ == '__main__':
    main()
