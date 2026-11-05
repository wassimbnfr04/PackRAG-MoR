"""Summarize observed execution without treating structural checks as quality."""
import argparse
import csv
from collections import Counter
import json
import re
from statistics import mean, median

from gpu_run import MODELS, OUT, PREP, save
from matched_run import read_rows

CITATION_GROUP = re.compile(r'\[(S\d+(?:\s*[,;]\s*S\d+)*)\]')


def cited_ids(answer):
    return {int(identifier) for group in CITATION_GROUP.findall(answer)
            for identifier in re.findall(r'S(\d+)',group)}


def summarize():
    questions = {q['id']:q for q in read_rows(PREP/'questions.jsonl')}
    retrieval = read_rows(OUT/'retrieval.jsonl')
    plan = {row['case']:row for row in json.loads((OUT/'matched-plan.json').read_text(encoding='utf8'))}
    available = []
    for row in retrieval:
        required = set(questions[row['case']]['required_articles'])
        if required:
            available.append((required, [int(hit['article']) for hit in row['hits']],
                              {int(hit['article']) for hit in plan[row['case']]['evidence']}))
    recall = {}
    for k in (1, 4, 6, 16, 'prompt'):
        pairs = [(required, selected if k == 'prompt' else set(hits[:k]))
                 for required, hits, selected in available]
        recall[str(k)] = dict(macro=mean(len(required & found)/len(required) for required, found in pairs),
                              all_required=sum(required <= found for required, found in pairs),
                              n=len(pairs))
    arms = {}
    for model in MODELS:
        folder = OUT/'scored-0001'/model
        path = folder/'answers.jsonl'
        rows = read_rows(path) if path.exists() else []
        if not rows:
            arms[model] = dict(n=0)
            continue
        gpu_path = folder/'gpu-samples.csv'
        gpu = []
        with gpu_path.open(encoding='utf8',newline='') as f:
            for sample in csv.reader(f):
                if len(sample) == 5 and sample[1].strip().isdigit():
                    gpu.append([int(sample[1]), int(sample[2])])
        speeds = [row['timing']['predicted_per_second'] for row in rows
                  if row['timing'] and 'predicted_per_second' in row['timing']]
        ids = [(row, cited_ids(row['final'])) for row in rows]
        arms[model] = dict(n=len(rows), stops=dict(Counter(row['stop'] for row in rows)),
                           exact_abstentions=sum(row['final'].strip()=='INSUFFICIENT_EVIDENCE' for row in rows),
                           empty=sum(not row['final'].strip() for row in rows),
                           invalid_citation_id=sum(any(not 1 <= n <= len(plan[row['case']]['evidence']) for n in found)
                                                   for row, found in ids),
                           answers_without_citation=sum(bool(row['final'].strip()) and
                                                        row['final'].strip()!='INSUFFICIENT_EVIDENCE' and not found
                                                        for row, found in ids),
                           maximum_context=max(row['usage']['total_tokens'] for row in rows),
                           median_host_seconds=median(row['host_seconds'] for row in rows),
                           median_decode_tps=median(speeds) if speeds else None,
                           median_native_completion=median(row['usage']['completion_tokens'] for row in rows),
                           median_retokenized_reasoning=median(row['reasoning_retokenized'] for row in rows),
                           median_retokenized_final=median(row['final_retokenized'] for row in rows),
                           observed_gpu_peak_mib=max((sample[0] for sample in gpu),default=None),
                           observed_gpu_peak_utilization=max((sample[1] for sample in gpu),default=None))
    return dict(questions=len(questions), expected_outputs=len(questions)*len(MODELS),
                retrieval_article_recall=recall, execution=arms)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--save',action='store_true')
    args = parser.parse_args()
    report = summarize()
    if args.save:
        save(OUT/'mechanical-summary.json',report)
    print(json.dumps(report,indent=2))
