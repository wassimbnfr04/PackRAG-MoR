"""Host-only comparison. The sole generation call per question rewrites search text."""
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
import argparse
import json
from pathlib import Path
import re
from statistics import median, quantiles
import sys
import tempfile
from time import perf_counter

from nacl.signing import SigningKey
from product.packrag.admission import development_context
from product.packrag.config import PROFILE, RuntimeContractError, file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_policy import GROUNDED
from product.packrag.normalization import normalize
from product.packrag.packs import VerifiedPack
from product.packrag.prompt import prepare
from product.packrag.retrieval import Query, retrieve
from scripts.v13_query_identifier_fixtures import make_pack

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GPU = ROOT / 'artifacts/labour-pack/host-gpu-model-comparison-2026-11-04-0001'
sys.path.insert(0, str(GPU))
from gpu_run import SAMPLER, server

LAW = ROOT / 'export/labour-code-L3-android-dev-0001.kpack'
REPAIR = ROOT / 'artifacts/v1.3/m4/chat-and-repair-0001/repair-documents-frozen-0001.json'
SOFTWARE = HERE.parent / 'cross-domain-retrieval-2026-11-04-0001/run-0003/software-reference.kpack'
LANGUAGE = {'labour': 'French', 'repair': 'English', 'software': 'English'}
ARMS = ('original', 'terminology', 'model')
SYSTEM = ('You paraphrase queries for a local document index. Rewrite the user question as one concise search query in {language}. '
          'Preserve every requested part, all stated conditions, negations, numbers, identifiers and uncertainty. '
          'Use terminology likely to occur in reference documents. Do not use any tools, web search, JSON or API calls. '
          'Never answer the question, guess a cause or add facts. Output only the paraphrased query on one line.')
GRAMMAR = r'root ::= [^\x00-\x1f<>{}\[\]]{6,350}'
EXAMPLES = {
    'English': ('Where does the museum keep the paperwork for items lent to other galleries?',
                'Where are the museum’s outgoing loan records stored?'),
    'French': ('Where does the museum keep the paperwork for items lent to other galleries?',
               'Où sont conservés les dossiers de prêt sortant du musée ?'),
}
REWRITE_PREFIX = 'Search query: '
LIMIT = 96
ROOT_CAP = 4
NUMBERS = re.compile(r'(?<!\d)\d+(?:[.,]\d+)?')


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def repair_chunks():
    chunks = []
    for document in load(REPAIR)['documents']:
        sentences = re.split(r'(?<=\.)\s+', document['text'])
        for offset in range(0, len(sentences), 2):
            label = f'{document["id"]}-{offset + 1}'
            chunks.append(dict(id=label, source=document['source'], original=document['text'],
                               title=document['title'], locator=label,
                               text=' '.join(sentences[offset:offset + 2])))
    return chunks


def evidence_labels(dataset, pack, labels):
    groups = []
    for label in labels:
        if dataset == 'labour':
            hits = [c['chunk_id'] for c in pack.chunks if c['article'] == label]
        else:
            source, anchor = label.split('|', 1)
            matches = lambda c: (c['source_title'].startswith(source) if dataset == 'repair'
                                 else c['source_id'] == source)
            hits = [c['chunk_id'] for c in pack.chunks if matches(c) and anchor in c['canonical_text']]
        if not hits:
            raise ValueError(f'Missing evidence label {dataset}: {label}')
        groups.append(hits)
    return groups


class NativeTokenizer:
    metadata = {'identity': 'LFM2.5 GPU development host; native template and tokenizer only'}

    def __init__(self, client):
        self.client = client

    def tokenize(self, text, *, add_special):
        return self.client.tokens(text, add_special)

    def render_tokens(self, system, user):
        messages = [dict(role='system', content=system), dict(role='user', content=user)]
        rendered = self.client.request('/apply-template', dict(messages=messages, add_generation_prompt=True))['prompt']
        bos = '<|startoftext|>'
        assert rendered.endswith('<|im_start|>assistant\n<think>')
        return self.tokenize(rendered.removeprefix(bos), add_special=True)


def model_rewrite(client, question, language):
    sample, example = EXAMPLES[language]
    messages = [dict(role='system', content=SYSTEM.format(language=language)),
                dict(role='user', content=sample), dict(role='assistant', content=REWRITE_PREFIX + example),
                dict(role='user', content=question)]
    started = perf_counter()
    rendered = client.request('/apply-template', dict(messages=messages, add_generation_prompt=True))['prompt']
    assert rendered.endswith('<|im_start|>assistant\n<think>')
    prefix = rendered.removeprefix('<|startoftext|>') + '</think>\n\n' + REWRITE_PREFIX
    tokens = client.tokens(prefix, True)
    result = client.request('/completion', dict(SAMPLER, prompt=tokens, n_predict=LIMIT, grammar=GRAMMAR,
                                                stream=False, return_tokens=True))
    latency = (perf_counter() - started) * 1000
    text = result['content'].strip()
    finish = result['stop_type']
    used = len(result['tokens'])
    if not 0 < used <= LIMIT:
        raise RuntimeError('REWRITE_TOKEN_CONTRACT_FAILED')
    error = None
    if finish != 'eos' or result.get('truncated') or not text or len(text.splitlines()) != 1 or any(c in text for c in '<>{}[]'):
        error = 'unusable-output'
    elif Counter(NUMBERS.findall(text)) != Counter(NUMBERS.findall(question)):
        error = 'changed-numeric-literals'
    elif re.match(r"(?i)^(?:i(?:['’]ll| will| need)|let me|je vais|je dois|paraphrase_query\s*=|search query\s*:)", text):
        error = 'protocol-commentary'
    return dict(text=text, fallback=error, latency_ms=latency, prompt_tokens=len(tokens), emitted_tokens=used,
                reasoning_prefilled_closed=True, finish=finish)


def hints_query(query, hints):
    extra = [addition for phrase, addition in hints.items()
             if re.search(r'(?<!\w)' + re.escape(normalize(phrase)) + r'(?!\w)', query.normalized)]
    return ' '.join([query.raw, *extra]) if extra else None


def fuse(original, secondary):
    """Original keeps a full vote and sole authority to supply exact hits."""
    if not secondary:
        return original
    first = {c.origin_key: c for c in original}
    second = {c.origin_key: c for c in secondary if c.origin_key in first or not c.exact}
    rows = {**second, **first}
    def order(key):
        votes = (1 / (10 + first[key].final_rank) if key in first else 0)
        votes += (0.5 / (10 + second[key].final_rank) if key in second else 0)
        return not rows[key].exact, -votes, key
    keys = sorted(rows, key=order)
    capped = keys[:PROFILE['per_pack_fused_cap']]
    return [replace(rows[key], final_rank=index)
            for index, key in enumerate(capped, 1)]


def pack_prompt(query, pack, ranked, ambiguous, tokenizer):
    if ambiguous:
        return dict(state='IDENTIFIER_AMBIGUOUS', selected=[], admitted=[], prefill=None)
    admitted = []
    try:
        rows, companions, _ = development_context(ranked, query, root_cap=ROOT_CAP)
        admitted = [c.chunk['chunk_id'] for c in rows]
        if not rows:
            return dict(state='NO_RELEVANT_EVIDENCE', selected=[], admitted=admitted, prefill=None)
        prompt = prepare(query, (pack.identity,), rows, tokenizer, GROUNDED, required_by_origin=companions)
    except RuntimeContractError as error:
        return dict(state=str(error), selected=[], admitted=admitted, prefill=None)
    assert prompt.context.query.raw == query.raw
    assert prompt.prefill_tokens <= 1536 and prompt.evidence_tokens <= 1200 and len(prompt.evidence) <= 4
    return dict(state='PROMPT_READY', selected=[c.chunk['chunk_id'] for c in prompt.evidence],
                admitted=admitted, prefill=prompt.prefill_tokens, evidence_tokens=prompt.evidence_tokens)


def run_case(dataset, pack, question, hints, encoder, tokenizer, client):
    original = Query(question, '2026-11-04')
    started = perf_counter()
    vector = encoder.encode(original.normalized)
    ranked, ambiguous = retrieve((pack,), original, vector, candidate_wise=True)
    original_ms = (perf_counter() - started) * 1000
    wording = model_rewrite(client, question, LANGUAGE[dataset])
    variants = {'original': None, 'terminology': hints_query(original, hints),
                'model': wording['text'] if not wording['fallback'] else None}
    arms = {}
    for name, text in variants.items():
        started = perf_counter()
        combined = ranked
        reason = None
        extra = []
        if text and normalize(text) != original.normalized and not ambiguous:
            query = Query(text, original.as_of, original.jurisdiction, original.current_law)
            rewritten_vector = vector if name == 'terminology' else encoder.encode(query.normalized)
            extra, extra_ambiguous = retrieve((pack,), query, rewritten_vector, candidate_wise=True)
            if extra_ambiguous:
                reason = 'alternative-identifier-ambiguity'
            else:
                combined = fuse(ranked, extra)
        phase_ms = (perf_counter() - started) * 1000
        context = pack_prompt(original, pack, combined, ambiguous, tokenizer)
        arms[name] = dict(**context, search_text=text, alternate_fallback=reason,
                          ranked=[c.chunk['chunk_id'] for c in combined],
                          alternate_ranked=[c.chunk['chunk_id'] for c in extra],
                          relevant=[c.chunk['chunk_id'] for c in combined if c.relevant],
                          search_ms=original_ms + phase_ms + (wording['latency_ms'] if name == 'model' else 0))
    return dict(question=question, rewrite=wording, arms=arms)


def report(rows):
    answerable = [r for r in rows if r['targets']]
    def covered(row, ids):
        return sum(bool(set(group).intersection(ids)) for group in row['targets'])
    def complete(row, arm):
        return covered(row, row['arms'][arm]['selected']) == len(row['targets'])
    return {name: dict(questions=len(rows), supported=len(answerable),
        recall4=sum(covered(r, r['arms'][name]['ranked'][:4]) / len(r['targets']) for r in answerable) / len(answerable),
        full_shortlist=sum(covered(r, r['arms'][name]['ranked']) == len(r['targets']) for r in answerable),
        full_prompt=sum(complete(r, name) for r in answerable),
        gains=[r['id'] for r in answerable if complete(r, name) and not complete(r, 'original')],
        losses=[r['id'] for r in answerable if not complete(r, name) and complete(r, 'original')],
        negative_prompts=sum(bool(r['arms'][name]['selected']) for r in rows if not r['targets']),
        search_p50_ms=median(r['arms'][name]['search_ms'] for r in rows),
        search_p95_ms=quantiles([r['arms'][name]['search_ms'] for r in rows], n=20, method='inclusive')[-1],
        states=dict(Counter(r['arms'][name]['state'] for r in rows))) for name in ARMS}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run')
    args = parser.parse_args()
    if not re.fullmatch(r'run-\d{4}', args.run):
        parser.error('expected a fresh versioned run name')
    out = HERE / args.run
    out.mkdir()
    scratch = out / 'temporary'
    scratch.mkdir()
    tempfile.tempdir = str(scratch)
    source = load(HERE / 'cases.json')
    encoder = GraniteEncoder(ROOT.parent / 'models/v1.3/granite')
    signer = SigningKey.generate()
    repair, _ = make_pack(out, 'repair-sections', repair_chunks(), encoder, signer)
    public = bytes(signer.verify_key)
    (out / 'repair-sections-public-key.raw').write_bytes(public)
    software_key = SOFTWARE.with_name('software-reference-public-key.raw')
    files = (HERE / 'cases.json', Path(__file__), LAW, REPAIR, SOFTWARE, software_key, repair,
             GPU / 'gpu_run.py', ROOT / 'product/packrag/retrieval.py', ROOT / 'product/packrag/admission.py',
             ROOT / 'product/packrag/prompt.py', ROOT / 'product/config/runtime-profile.json')
    with ExitStack() as stack:
        packs = {'labour': stack.enter_context(VerifiedPack(LAW, [], developer_mode=True, allow_unsigned_development=True)),
                 'repair': stack.enter_context(VerifiedPack(repair, [public], developer_mode=True)),
                 'software': stack.enter_context(VerifiedPack(SOFTWARE, [software_key.read_bytes()], developer_mode=True))}
        frozen = {domain: [dict(id=key, question=question, targets=evidence_labels(domain, pack, labels), labels=labels)
                  for key, question, labels in source[domain]] for domain, pack in packs.items()}
        save(out / 'frozen.json', dict(inputs={str(path.relative_to(ROOT)): file_sha(path) for path in files}, cases=frozen,
            chunks={d: len(p.chunks) for d, p in packs.items()}, rewrite_system=SYSTEM, examples=EXAMPLES,
            rewrite_prefix=REWRITE_PREFIX, sampler=SAMPLER,
            max_rewrite_tokens=LIMIT, rewriter_reasoning='closing tag prefilled', rewrite_grammar=GRAMMAR, admission_roots=ROOT_CAP,
            prompt_profile=GROUNDED.runtime_profile(PROFILE), answer_completions=0))
        for dataset, pack in packs.items():
            save(out / f'{dataset}-catalog.json', {c['chunk_id']: {key: c[key] for key in
                ('source_title', 'locator', 'canonical_text', 'article')} for c in pack.chunks})
        with server('lfm25', out / 'native') as (client, _), (out / 'records.jsonl').open('x', encoding='utf8') as stream:
            tokenizer = NativeTokenizer(client)
            summary = {}
            for dataset, pack in packs.items():
                rows = []
                for case in frozen[dataset]:
                    record = run_case(dataset, pack, case['question'], source['hints'][dataset], encoder, tokenizer, client)
                    row = dict(**case, **{key: value for key, value in record.items() if key != 'question'}, dataset=dataset)
                    stream.write(json.dumps(row, ensure_ascii=False) + '\n')
                    stream.flush()
                    print(dataset, case['id'], *(len(row['arms'][arm]['selected']) for arm in ARMS), flush=True)
                    rows.append(row)
                summary[dataset] = report(rows)
            save(out / 'summary.json', summary)


if __name__ == '__main__':
    main()
