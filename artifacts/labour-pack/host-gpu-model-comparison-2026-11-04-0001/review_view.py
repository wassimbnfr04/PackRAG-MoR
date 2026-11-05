"""Show recorded answers and source passages for manual scoring."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PREP = HERE.with_name('host-gpu-model-comparison-2026-11-04-prep-0001')
CORPUS = HERE.parents[3]/'Code_du_travail_Maroc_FR'/'articles'
MODELS = ('gemma4', 'lfm25', 'lfm3', 'qwen35')


def rows(path):
    with path.open(encoding='utf-8-sig') as stream:
        return [json.loads(line) for line in stream]


def readable(answer):
    # Omit exact duplicated paragraphs and collapse whitespace for inspection.
    unique = dict.fromkeys(re.split(r'\n\s*\n', answer))
    return '\n'.join(' '.join(re.sub(r'([^\n.!?]+[.!?]\s+)(?:\1){2,}', r'\1[repeated] ', p).split())
                     for p in unique if p.strip())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('first', type=int)
    parser.add_argument('last', type=int)
    parser.add_argument('--all-sources', action='store_true')
    parser.add_argument('--sources-only', action='store_true')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    questions = rows(PREP/'questions.jsonl')
    plans = {row['case']:row for row in json.loads((HERE/'matched-plan.json').read_text(encoding='utf8'))}
    answers = {m:{r['case']:r for r in rows(HERE/'scored-0001'/m/'answers.jsonl')} for m in MODELS}
    for q in questions[args.first-1:args.last]:
        case = q['id']
        print(f'\n===== {case} {q["support"]} {q["required_articles"]} | {q["question"]}')
        evidence = plans[case]['evidence']
        print('Supplied:', ', '.join(f'S{i}=Art {s["article"]}' for i,s in enumerate(evidence,1)))
        for i, source in enumerate(evidence,1):
            if args.all_sources or int(source['article']) in q['required_articles']:
                print(f'S{i}: {source["canonical_text"]}')
        for article in set(q['required_articles'])-{int(s['article']) for s in evidence}:
            path = CORPUS/f'article_{article:03}.txt'
            if path.is_file():
                print(f'REFERENCE ONLY Art {article}: {path.read_text(encoding="utf-8-sig")}')
        if not args.sources_only:
            for model in MODELS:
                row = answers[model][case]
                print(f'--{model} {row["stop"]}-- {readable(row["final"])}')


if __name__ == '__main__':
    main()
