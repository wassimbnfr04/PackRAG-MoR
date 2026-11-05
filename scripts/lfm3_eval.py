"""Frozen paired host diagnostic, evidence from actual retrieval, no product edits."""
import argparse
from contextlib import contextmanager
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time

from product.packrag.admission import development_context
from product.packrag.config import file_sha, verify_file
from product.packrag.embedding import GraniteEncoder
from product.packrag.output import validate_final
from product.packrag.packs import VerifiedPack
from product.packrag.plain_policy import PLAIN_FR_V2, SYSTEM as FR_SYSTEM, nonclaim_label
from product.packrag.prompt import prepare, user_message
from product.packrag.retrieval import Query, retrieve
from product.packrag.retrieval_m5b import AR_RETRIEVAL, dense_text, retrieve as ar_retrieve
from product.packrag.quantity_provenance import validate_quantities
from scripts.answer_quality_msa import SYSTEM as AR_SYSTEM
from scripts.comparison_host import ComparisonHTTP
from scripts.lfm3_prepare import OUT, ROOT

FRENCH_IDS = ('FR01', 'FR02', 'FR12', 'FR14', 'FR15', 'FR16')
ARABIC_IDS = ('NR02', 'NR04', 'NR11', 'NR12', 'NR14', 'NR16')
LEGAL_NOTE = '\nThis application is a reference aid, not legal advice; do not present an explanation as professional legal advice.'


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def request_body(tokens):
    if not 0 < len(tokens) <= 1024:
        raise ValueError('Prefill outside frozen comparison bounds')
    return dict(prompt=list(tokens), n_predict=2048, stream=False,
        samplers=['penalties', 'top_k', 'temperature'], temperature=0.1, top_k=50,
        top_p=1.0, min_p=0.0, repeat_penalty=1.1, repeat_last_n=64,
        presence_penalty=0.0, frequency_penalty=0.0, seed=0, cache_prompt=False,
        return_tokens=True)


def final_record(response, closing):
    text = response.get('content', '')
    ids = response.get('tokens', [])
    if any(type(t) is not int for t in ids) or len(ids) > 2048:
        raise RuntimeError('Invalid actual emitted IDs')
    stop = response.get('stop_type')
    if stop not in ('eos', 'limit'):
        raise RuntimeError('Unexpected native stop')
    partition = ids.index(closing) + 1 if closing in ids else None
    final = text.split('</think>', 1)[1].strip() if text.count('</think>') == 1 else None
    malformed = final is None or any(tag in final for tag in ('<think>', '</think>', '<|'))
    truncated = bool(response.get('truncated')) or stop == 'limit'
    if not truncated and partition is None:
        raise RuntimeError('Reasoning did not complete')
    echo = response.get('generation_settings', {})
    # b11960 reads the reasoning fields (server-schema.cpp) but deliberately does
    # not serialize them in server-task.cpp. Check the echoed sampler settings;
    # a separately logged zero-budget native control verifies budget wiring.
    expected = dict(n_predict=2048, temperature=0.1, top_k=50, repeat_penalty=1.1, seed=0)
    for key, value in expected.items():
        if key not in echo or abs(echo[key] - value) > 1e-6:
            raise RuntimeError('Native setting not echoed: ' + key)
    return dict(final_only=final if not malformed else None, complete=not truncated and not malformed,
        input_truncated=bool(response.get('truncated')), output_truncated=stop == 'limit',
        malformed_final=malformed, stop_type=stop, emitted_tokens=len(ids),
        reasoning_tokens_including_closer=partition,
        final_and_terminal_tokens=len(ids)-partition if partition is not None else None,
        reasoning_cap_tokens=None,
        cap_note='Natural reasoning, no separate cap; actual combined emitted-token ceiling2048',
        timings=response.get('timings', {}), generation_settings=echo,
        raw_output_sha256=hashlib.sha256(text.encode('utf8')).hexdigest())


def safe_capture(response, closing):
    """Persist final-only data BEFORE any guard can reject an actual completion."""
    text=response.get('content','');ids=response.get('tokens',[])
    final=text.split('</think>',1)[1].strip() if text.count('</think>')==1 else None
    if final is not None and any(t in final for t in ('<think>','</think>','<|')):
        final=None
    return dict(final_only=final, stop_type=response.get('stop_type'),
        input_truncated=response.get('truncated'), emitted_token_count=len(ids),
        reasoning_partition=ids.index(closing)+1 if closing in ids else None,
        timings=response.get('timings',{}),generation_settings=response.get('generation_settings',{}),
        hidden_reasoning_saved=False,raw_output_sha256=hashlib.sha256(text.encode('utf8')).hexdigest())


@contextmanager
def server(model_id, directory):
    pins = json.loads((OUT / 'assets-verified.json').read_text(encoding='utf8'))
    binary = Path(pins['binary'])
    verify_file(binary, pins['binary_sha256'])
    if model_id == 'lfm3':
        model = Path(pins['model'])
        verify_file(model, pins['model_sha256'])
        template_path = OUT / 'official-base-files/chat_template.jinja'
        config = json.loads((OUT / 'official-base-files/tokenizer_config.json').read_text(encoding='utf8'))
    else:
        model = ROOT.parent / 'LFM2.5-2.6B-QAD-Q4_0.gguf'
        lock = json.loads((ROOT / 'product/config/toolchain.lock.json').read_text(encoding='utf8'))
        verify_file(model, lock['generator']['sha256'])
        template_path = ROOT.parent / '04_LFM25_26B_Candidate_Evidence/model/chat_template.jinja'
        verify_file(template_path, lock['generator']['chat_template_sha256'])
        config = dict(bos_token='<|startoftext|>', eos_token='<|im_end|>')
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    command = [str(binary), '-m', str(model), '-c', '3072', '-t', '8', '-tb', '8',
        '-ngl', '0', '-np', '1', '--host', '127.0.0.1', '--port', str(port),
        '--jinja', '--chat-template-file', str(template_path), '--reasoning', 'on',
        '--no-warmup', '--perf', '--log-disable']
    write(directory / 'server-command.json', command)
    write(directory / 'identity.json', dict(model_id=model_id, model=str(model), model_sha256=file_sha(model),
        binary_sha256=file_sha(binary), template_sha256=file_sha(template_path),
        runtime='b11960-8642541b2', context=3072, threads=8, gpu_layers=0))
    with (directory / 'server-stdout.txt').open('wb') as stdout, (directory / 'server-stderr.txt').open('wb') as stderr:
        process = subprocess.Popen(command, cwd=binary.parent, stdout=stdout, stderr=stderr,
            creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            client = ComparisonHTTP(port, template_path.read_text(encoding='utf8'), config, thinking=True)
            deadline = time.monotonic() + 180
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f'{model_id} server exited {process.returncode}')
                try:
                    if client.request('/health').get('status') == 'ok':
                        break
                except OSError:
                    pass
                if time.monotonic() > deadline:
                    raise TimeoutError('Model load timeout')
                time.sleep(.3)
            props = client.request('/props')
            write(directory / 'server-props.json', props)
            yield client
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=15)


class SelectionTokenizer:
    """Selection only: actual tokenizer and explicitly localized research prompt."""
    def __init__(self, client, language):
        self.client = client
        self.system = (FR_SYSTEM if language == 'fr' else AR_SYSTEM) + LEGAL_NOTE
        self.metadata = dict(purpose='research-selection-only', effective_language=language,
            effective_system_sha256=hashlib.sha256(self.system.encode('utf8')).hexdigest())

    def render_tokens(self, ignored_transport_system, user):
        return self.client.render(self.system, user)[1]

    def tokenize(self, text, *, add_special):
        return self.client.request('/tokenize', dict(content=text, add_special=add_special, parse_special=True))['tokens']


def freeze():
    destination = OUT / 'freeze-0001'
    destination.mkdir(exist_ok=False)
    fr_file = ROOT / 'product/tests/fixtures/french-natural-development-2026-10-27.json'
    ar_file = ROOT / 'product/tests/fixtures/natural-retrieval-msa-2026-10-27.json'
    fr = json.loads(fr_file.read_text(encoding='utf8'))['cases']
    ar = json.loads(ar_file.read_text(encoding='utf8'))['cases']
    paths = [Path(__file__), ROOT / 'scripts/lfm3_prepare.py', ROOT / 'scripts/comparison_host.py',
        ROOT / 'scripts/answer_quality_msa.py', fr_file, ar_file,
        OUT / 'REVIEW_PROTOCOL.md',
        ROOT / 'docs/adr/ADR-024-lfm3-host-completeness-comparison.md']
    paths += list((ROOT / 'product/packrag').rglob('*.py')) + list((ROOT / 'product/config').glob('*.json'))
    cases = []
    encoder = GraniteEncoder(ROOT.parent / 'models/v1.3/granite')
    with server('lfm3', destination) as client:
        for language, originals, ids in (('fr', fr, FRENCH_IDS), ('ar', ar, ARABIC_IDS)):
            if language == 'fr':
                fixture = ROOT / 'artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack'
                pack_path, key_path = fixture / 'development-only.kpack', fixture / 'public-key.raw'
                as_of = '2011-10-26'
            else:
                fixture = ROOT / 'artifacts/answer-quality/inputs-0003'
                pack_path, key_path = fixture / 'annotated.kpack', fixture / 'public-key.raw'
                as_of = '2021-02-09'
            paths += [pack_path, key_path]
            with VerifiedPack(pack_path, [key_path.read_bytes()], developer_mode=True) as pack:
                for case_id in ids:
                    original = next(c for c in originals if c['id'] == case_id)
                    query = Query(original['question'], as_of, 'MA')
                    start = time.perf_counter()
                    vector = encoder.encode(query.normalized if language == 'fr' else dense_text(query.raw, AR_RETRIEVAL))
                    embedding_ms = (time.perf_counter()-start)*1000
                    start = time.perf_counter()
                    if language == 'fr':
                        candidates, ambiguous = retrieve((pack,), query, vector, candidate_wise=True)
                    else:
                        candidates, ambiguous = ar_retrieve((pack,), query, vector, AR_RETRIEVAL)
                    trace = [dict(chunk_id=c.chunk['chunk_id'], article=c.chunk['article'], dense_cosine=c.dense_cosine,
                        dense_rank=c.dense_rank, sparse_rank=c.sparse_rank, fused_rank=c.final_rank,
                        relevant=c.relevant, exact=c.exact) for c in candidates]
                    if ambiguous:
                        raise RuntimeError('Unexpected ambiguous query')
                    admitted, required, admission = development_context(candidates, query, dense_margin=.025)
                    tokenizer = SelectionTokenizer(client, language)
                    prepared = prepare(query, (pack.identity,), admitted, tokenizer, PLAIN_FR_V2, required_by_origin=required)
                    rendering = {e.origin_key:r for e,r in zip(prepared.evidence, prepared.representations, strict=True)}
                    user = user_message(query, (pack.identity,), prepared.evidence, rendering, grounded=True)
                    _, tokens = client.render(tokenizer.system, user)
                    if tokens != list(prepared.tokens) or len(tokens) > 1024:
                        raise RuntimeError('Selected/persisted message mismatch')
                    sources = [dict(id=f'S{i}', article=e.chunk['article'], chunk_id=e.chunk['chunk_id'],
                        canonical_text=e.chunk['canonical_text'], canonical_sha256=e.chunk['text_sha256'],
                        generator_text=r.text, generator_sha256=r.text_sha256, parent_scope=e.parent_scope)
                        for i,(e,r) in enumerate(zip(prepared.evidence, prepared.representations, strict=True),1)]
                    cases.append(dict(id=case_id, language=language, question=query.raw, system=tokenizer.system,
                        user=user, sources=sources, candidates=trace, admission=admission,
                        selection=asdict(prepared.selection), parent_evidence=[asdict(p) for p in prepared.parent_evidence],
                        lfm3_prefill_tokens=len(tokens), embedding_ms=embedding_ms,
                        retrieval_and_selection_ms=(time.perf_counter()-start)*1000,
                        pack_identity=pack.identity, as_of=as_of, supported=original.get('supported', bool(original.get('roots'))),
                        evaluator_context_override=False, label_not_passed_to_retrieval=True))
                    print('FROZEN', language, case_id, [s['article'] for s in sources], len(tokens), flush=True)
    write(destination / 'cases.json', cases)
    protected = {}
    for path in dict.fromkeys(paths):
        name = path.relative_to(ROOT)
        target = destination / 'source-capsule' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        protected[name.as_posix()] = file_sha(path)
    write(destination / 'frozen.json', dict(cases_sha256=file_sha(destination / 'cases.json'), protected=protected,
        count=12, maximum_completions=24, first_generator='lfm3', thinking=True, reasoning_cap=1024,
        generated_cap=2048, prefill_cap=1024, context=3072,
        selection_transport='PLAIN_FR_V2 with explicitly localized research system; no product Arabic profile claim',
        source_selection='actual Granite/retrieval/development admission/prepare, frozen before first completion',
        status='SEEN_DEVELOPER_DIAGNOSTIC_NOT_INDEPENDENT_EVALUATION'))


def check_freeze():
    directory = OUT / ('freeze-0003' if (OUT/'freeze-0003/frozen.json').exists() else 'freeze-0002' if (OUT/'freeze-0002/frozen.json').exists() else 'freeze-0001')
    frozen = json.loads((directory / 'frozen.json').read_text(encoding='utf8'))
    if file_sha(directory / 'cases.json') != frozen['cases_sha256']:
        raise RuntimeError('Frozen cases changed')
    for name, sha in frozen['protected'].items():
        if file_sha(ROOT / name) != sha:
            raise RuntimeError('Frozen code changed: ' + name)
    return json.loads((directory / 'cases.json').read_text(encoding='utf8'))


def repair_freeze():
    previous=OUT/'freeze-0001'
    frozen=json.loads((previous/'frozen.json').read_text(encoding='utf8'))
    if file_sha(previous/'cases.json')!=frozen['cases_sha256']:
        raise RuntimeError('Original questions/evidence changed')
    for name,sha in frozen['protected'].items():
        if name!='scripts/lfm3_eval.py' and file_sha(ROOT/name)!=sha:
            raise RuntimeError('Unexpected source change during recorder repair: '+name)
    dest=OUT/'freeze-0002';dest.mkdir(exist_ok=False)
    shutil.copyfile(previous/'cases.json',dest/'cases.json')
    protected=dict(frozen['protected']);protected['scripts/lfm3_eval.py']=file_sha(Path(__file__))
    frozen.update(protected=protected,repair='b11960 omits reasoning-budget response echo; verify source plus zero-budget native probe',
        first_FR01_completion='Returned, then recorder failed before saving final. Unscorable; no answer claimed or regenerated.',
        scorable_cases=[c['id'] for c in json.loads((dest/'cases.json').read_text(encoding='utf8')) if c['id']!='FR01'],
        planned_allocation=dict(initial_unscorable=1,zero_budget_probe=1,lfm3_remaining=11,lfm2_matched=11,total=24),
        original_frozen_sha256=file_sha(previous/'frozen.json'))
    shutil.copyfile(Path(__file__),dest/'lfm3_eval.py')
    write(dest/'frozen.json',frozen)
    write(OUT/'lfm3-0001/failed-attempt.json',dict(case='FR01',completion_returned=True,final_retained=False,
        scorable=False,error='Recorder required reasoning_budget_tokens in generation_settings; pinned runtime does not serialize this field',
        hidden_reasoning_retained=False,automatic_retry=False))


def probe():
    check_freeze();directory=OUT/'budget-control-0001';directory.mkdir(exist_ok=False)
    with server('lfm3',directory) as client:
        _,tokens=client.render('Réponds brièvement.', 'Bonjour.')
        closing=client.request('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens']
        if len(closing)!=1:raise RuntimeError('Unexpected closer')
        body=request_body(tokens);body.update(n_predict=1,reasoning_budget_tokens=0)
        ledger=OUT/'native-calls.jsonl'
        prior=[json.loads(s) for s in ledger.read_text().splitlines()]
        if len(prior)!=1:raise RuntimeError('Unexpected probe allocation')
        with ledger.open('a',encoding='utf8') as stream:
            stream.write(json.dumps(dict(index=2,model='lfm3',case='BUDGET_ZERO_CONTROL',
                started_unix=time.time(),request={k:v for k,v in body.items() if k!='prompt'}))+'\n')
        response=client.request('/completion',body)
        capture=safe_capture(response,closing[0]);capture['passed']=response.get('tokens')==closing
        capture['expected']='One native forced closing token with budget0 and n_predict1; not a semantic trial'
        write(directory/'result.json',capture)
        if not capture['passed']:raise RuntimeError('Native budget-zero control failed')
        print('Native zero-budget control PASS',flush=True)


def freeze_uncapped():
    previous=OUT/'freeze-0002'
    frozen=json.loads((previous/'frozen.json').read_text(encoding='utf8'))
    if file_sha(previous/'cases.json')!=frozen['cases_sha256']:raise RuntimeError('Cases changed')
    for name,sha in frozen['protected'].items():
        if name!='scripts/lfm3_eval.py' and file_sha(ROOT/name)!=sha:
            raise RuntimeError('Unexpected source change: '+name)
    probe_result=json.loads((OUT/'budget-control-0001/result.json').read_text())
    if probe_result['passed'] is not False:raise RuntimeError('Unexpected native control result')
    dest=OUT/'freeze-0003';dest.mkdir(exist_ok=False)
    shutil.copyfile(previous/'cases.json',dest/'cases.json')
    protected=dict(frozen['protected']);protected['scripts/lfm3_eval.py']=file_sha(Path(__file__))
    protected[(OUT/'UNCAPPED_PROTOCOL.md').relative_to(ROOT).as_posix()]=file_sha(OUT/'UNCAPPED_PROTOCOL.md')
    frozen.update(protected=protected,reasoning_cap=None,generated_cap=2048,
        repair='Zero-budget control failed: raw API schema omits generation_prompt; natural reasoning within2048 total for both models',
        previous_frozen_sha256=file_sha(previous/'frozen.json'))
    shutil.copyfile(Path(__file__),dest/'lfm3_eval.py');write(dest/'frozen.json',frozen)


def run(model_id):
    cases = check_freeze()
    repaired=(OUT/'freeze-0003/frozen.json').exists()
    if repaired:
        cases=[c for c in cases if c['id']!='FR01']
        # The failed zero-budget control motivated the explicit uncapped profile.
        # No unsupported budget fields are sent in the actual paired trials.
    directory = OUT / (model_id + ('-0002' if repaired and model_id=='lfm3' else '-0001'))
    directory.mkdir(exist_ok=False)
    ledger = OUT / 'native-calls.jsonl'
    if model_id == 'lfm2' and not (OUT / ('lfm3-0002/finished.json' if repaired else 'lfm3-0001/finished.json')).exists():
        raise RuntimeError('LFM3 must be tested first')
    with server(model_id, directory) as client:
        closing = client.request('/tokenize', dict(content='</think>', add_special=False, parse_special=True))['tokens']
        if len(closing) != 1:
            raise RuntimeError('Reasoning closer not a single actual token')
        for case in cases:
            check_freeze()
            _, tokens = client.render(case['system'], case['user'])
            body = request_body(tokens)
            prior = [json.loads(line) for line in ledger.read_text(encoding='utf8').splitlines()] if ledger.exists() else []
            if len(prior) >= 24 or any(p['model']==model_id and p['case']==case['id'] for p in prior):
                raise RuntimeError('No inference retries or extra calls')
            with ledger.open('a', encoding='utf8') as stream:
                stream.write(json.dumps(dict(index=len(prior)+1, model=model_id, case=case['id'],
                    started_unix=time.time(), prefill=len(tokens), request={k:v for k,v in body.items() if k!='prompt'},
                    prompt_token_sha256=hashlib.sha256(json.dumps(tokens).encode()).hexdigest()))+'\n')
            start = time.perf_counter()
            response = client.request('/completion', body)
            write(directory / ('native-final-capture-'+case['id']+'.json'),safe_capture(response,closing[0]))
            row = final_record(response, closing[0])
            row.update(model=model_id, case=case['id'], language=case['language'], question=case['question'],
                prefill_tokens=len(tokens), host_wall_ms=(time.perf_counter()-start)*1000,
                semantic_review='PENDING_SOURCE_BASED_REVIEW', phone_performance_measured=False)
            known = {s['id'] for s in case['sources']}
            structural = validate_final(row['final_only'] or '', known, truncated=not row['complete'], nonclaim_paragraph=nonclaim_label)
            row['structural'] = asdict(structural)
            if row['complete'] and structural.state == 'ANSWER_ACCEPTED':
                quantity = []
                for paragraph in re.split(r'\n\s*\n', row['final_only']):
                    if nonclaim_label(paragraph):
                        continue
                    cited = set(re.findall(r'\[(S[1-9][0-9]*)\]', paragraph))
                    text = '\n'.join(s['generator_text'] for s in case['sources'] if s['id'] in cited)
                    reason, entries = validate_quantities(paragraph, text, case['question'], language='fr' if case['language']=='fr' else None)
                    quantity.append(dict(reason=reason, entries=entries))
                row['quantity_checks'] = quantity
            write(directory / (case['id'] + '.json'), row)
            with (directory / 'records.jsonl').open('a', encoding='utf8') as stream:
                stream.write(json.dumps(row, ensure_ascii=False)+'\n')
            print(model_id, case['id'], row['structural']['state'], 'complete', row['complete'],
                'tokens', row['emitted_tokens'], 'reason', row['reasoning_tokens_including_closer'],
                'seconds', round(row['host_wall_ms']/1000,2), flush=True)
    write(directory / 'finished.json', dict(cases=len(cases), calls=len(cases), semantic_review='PENDING', product_promotion=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=('freeze', 'repair-freeze', 'freeze-uncapped', 'probe', 'lfm3', 'lfm2'))
    args = parser.parse_args()
    if args.phase=='freeze':freeze()
    elif args.phase=='repair-freeze':repair_freeze()
    elif args.phase=='probe':probe()
    elif args.phase=='freeze-uncapped':freeze_uncapped()
    else:run(args.phase)
