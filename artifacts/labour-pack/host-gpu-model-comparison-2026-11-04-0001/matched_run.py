"""Reproducible matched comparison, with a distinct budget and generation phase."""
import argparse
from contextlib import contextmanager
import csv
from hashlib import sha256
import json
import re
import subprocess
import time

from gpu_run import ASSETS, CONTEXT, MODELS, OUT, PREP, SAMPLER, SYSTEM, save, server

CONFIG = ASSETS['budget']


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]


def evidence_prefixes(hits):
    """Keep retrieved chunks sharing a source together as an atomic group."""
    prefixes = [[]]
    for source in dict.fromkeys(hit['source_id'] for hit in hits):
        group = [hit for hit in hits if hit['source_id'] == source]
        combined = prefixes[-1] + group
        if len(combined) > 6:
            break
        prefixes.append(combined)
    return prefixes


def messages(question, hits):
    lines = [f"[S{i}] Article {hit['article']}\n{hit['canonical_text']}"
             for i, hit in enumerate(hits, 1)]
    evidence = '\n\n'.join(lines)
    return [dict(role='system', content=SYSTEM),
            dict(role='user', content=f'Question:\n{question}\n\nEvidence:\n{evidence}')]


def prepare(model):
    with server(model, 'count-0001') as (client, directory):
        counts = {}
        for row in read_rows(OUT/'retrieval.jsonl'):
            variants = []
            for hits in evidence_prefixes(row['hits']):
                prompt = client.request('/apply-template', dict(messages=messages(row['question'], hits)))['prompt']
                variants.append(dict(tokens=len(client.tokens(prompt, True)),
                                     sha256=sha256(prompt.encode()).hexdigest()))
            counts[row['case']] = variants
        save(directory/'counts.json', counts)


def review_id(case, model):
    return sha256(f'packrag-gpu-0001/{case}/{model}'.encode()).hexdigest()[:12]


def freeze():
    cases = {row['id']:row for row in read_rows(PREP/'questions.jsonl')}
    counts = {m:json.loads((OUT/'count-0001'/m/'counts.json').read_text(encoding='utf8')) for m in MODELS}
    plan = []
    for row in read_rows(OUT/'retrieval.jsonl'):
        case = row['case']
        if cases[case]['question'] != row['question']:
            raise ValueError(f'Retrieval question mismatch for {case}')
        variants = evidence_prefixes(row['hits'])
        for i in reversed(range(len(variants))):
            prompts = {m:counts[m][case][i] for m in MODELS}
            max_prefill = max(p['tokens'] for p in prompts.values())
            if max_prefill <= CONFIG['max_prefill']:
                break
        else:
            raise ValueError(f'Question alone exceeds prefill cap for {case}')
        if row['hits'] and not variants[i]:
            raise ValueError(f'First evidence group cannot fit for {case}')
        output = CONTEXT - CONFIG['boundary_margin'] - max_prefill
        plan.append(dict(case=case, question=row['question'], evidence=variants[i], prompts=prompts,
                         output_cap=output, reasoning_cap=output-CONFIG['final_reserve']))
    if len(plan) != 80 or len({row['case'] for row in plan}) != 80:
        raise ValueError('Expected all 80 frozen questions')
    save(OUT/'matched-plan.json', plan)
    metrics = []
    for row, planned in zip(read_rows(OUT/'retrieval.jsonl'), plan, strict=True):
        required = {str(article) for article in cases[row['case']]['required_articles']}
        hit4 = {str(hit['article']) for hit in row['hits'][:4]}
        selected = {str(hit['article']) for hit in planned['evidence']}
        metrics.append(dict(case=row['case'], required=sorted(required),
                            recall_at_4=len(required & hit4)/len(required) if required else None,
                            selected_recall=len(required & selected)/len(required) if required else None,
                            all_required_in_selected=required <= selected if required else None))
    save(OUT/'retrieval-review-metrics.json', metrics)


def gpu_snapshot():
    result = subprocess.run(['nvidia-smi','--query-gpu=memory.used,utilization.gpu',
                             '--format=csv,noheader,nounits'], capture_output=True, text=True,
                            creationflags=subprocess.CREATE_NO_WINDOW, check=True)
    memory, utilization = (int(value.strip()) for value in result.stdout.splitlines()[0].split(','))
    return dict(memory_mib=memory, utilization_pct=utilization)


@contextmanager
def monitor_gpu(directory):
    with (directory/'gpu-samples.csv').open('xb') as log:
        monitor = subprocess.Popen(
            ['nvidia-smi','--query-gpu=timestamp,memory.used,utilization.gpu,power.draw,temperature.gpu',
             '--format=csv,nounits','-l','1'], stdout=log, stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            yield
        finally:
            if monitor.poll() is None:
                monitor.terminate()
                monitor.wait(timeout=10)


def generate(model):
    for arm in MODELS:
        probe = OUT/'preflight-0003'/arm/'probe.json'
        if not probe.is_file():
            raise RuntimeError(f'Missing technical preflight for {arm}')
        rows = json.loads(probe.read_text(encoding='utf8'))
        if (rows[0]['reason_retokenized'] > 2
            or any(r['finish'] != 'stop' or not r['final'] or not 0 < r['reason_retokenized'] <= r['cap']+2
                   for r in rows[1:])):
            raise RuntimeError(f'Unverified native reasoning cap for {arm}')
    plan = json.loads((OUT/'matched-plan.json').read_text(encoding='utf8'))
    with (server(model,'scored-0001') as (client,directory),
          monitor_gpu(directory),
          (directory/'answers.jsonl').open('x',encoding='utf8') as log):
        for row in plan:
            message_list = messages(row['question'], row['evidence'])
            started = time.monotonic()
            response = client.request('/v1/chat/completions',
                                      dict(SAMPLER,messages=message_list,max_tokens=row['output_cap'],
                                           reasoning_budget_tokens=row['reasoning_cap'],
                                           reasoning_budget_message='',return_tokens=True))
            elapsed = time.monotonic()-started
            choice = response['choices'][0]
            usage = response['usage']
            completion = usage['completion_tokens']
            prefill = usage['prompt_tokens']
            reply = choice['message']
            answer = reply.get('content') or ''
            reasoning = reply.get('reasoning_content') or ''
            cited = sorted({int(n) for n in re.findall(r'\[S(\d+)\]',answer)})
            ids_valid = all(1 <= n <= len(row['evidence']) for n in cited)
            record = dict(case=row['case'], review_id=review_id(row['case'],model), model=model,
                          final=answer, stop=choice['finish_reason'], usage=usage,
                          reasoning_retokenized=len(client.tokens(reasoning)) if reasoning else 0,
                          final_retokenized=len(client.tokens(answer)) if answer else 0,
                          timing=response.get('timings'), host_seconds=elapsed, gpu_after=gpu_snapshot(),
                          citations=cited, citation_ids_valid=ids_valid,
                          output_cap=row['output_cap'],reasoning_cap=row['reasoning_cap'])
            log.write(json.dumps(record,ensure_ascii=False)+'\n')
            log.flush()
            if (completion > row['output_cap'] or prefill + completion > CONTEXT
                or prefill != row['prompts'][model]['tokens']):
                raise RuntimeError(f'Native token contract failed for {row["case"]}')
            print(model,row['case'],completion,round(elapsed,2),flush=True)


def export_review():
    plan = {row['case']:row for row in json.loads((OUT/'matched-plan.json').read_text(encoding='utf8'))}
    items = []
    key = {}
    for path in sorted((OUT/'scored-0001').glob('*/answers.jsonl')):
        for answer in read_rows(path):
            row = plan[answer['case']]
            key[answer['review_id']] = answer['model']
            items.append(dict(review_id=answer['review_id'],case=answer['case'],
                              question=row['question'],evidence=row['evidence'],answer=answer['final']))
    items.sort(key=lambda item:(item['case'],item['review_id']))
    save(OUT/'blinded-answers.json',items)
    save(OUT/'review-key.json',key)
    with (OUT/'manual-review-template.csv').open('x',encoding='utf-8-sig',newline='') as f:
        columns = ['review_id','case','correctness','completeness','citation_support','language',
                   'abstention_or_gap','material_error','review_notes']
        writer=csv.DictWriter(f,fieldnames=columns)
        writer.writeheader()
        writer.writerows({key:item[key] for key in ('review_id','case')} for item in items)


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=('prepare','freeze','generate','export'))
    parser.add_argument('--model',choices=MODELS)
    args=parser.parse_args()
    if args.action in ('prepare','generate') and not args.model:
        parser.error('--model is required for prepare and generate')
    if args.action == 'prepare':
        prepare(args.model)
    elif args.action == 'generate':
        generate(args.model)
    elif args.action == 'freeze':
        freeze()
    else:
        export_review()
