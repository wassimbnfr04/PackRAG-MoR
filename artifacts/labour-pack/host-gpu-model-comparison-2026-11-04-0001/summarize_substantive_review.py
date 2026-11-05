"""Validate coverage and export manual substantive judgments with exact inputs."""
import csv
from hashlib import sha256
import json

from review_view import HERE, MODELS, PREP, rows


def by_id(items, field):
    result = {item[field]:item for item in items}
    if len(result) != len(items):
        raise ValueError(f'Duplicate {field}')
    return result


def main():
    frozen = PREP/'questions.jsonl'
    freeze = json.loads((PREP/'freeze.json').read_text(encoding='utf-8-sig'))
    if sha256(frozen.read_bytes()).hexdigest() != freeze['question_manifest_sha256']:
        raise ValueError('Question manifest checksum mismatch')
    questions = by_id(rows(frozen), 'id')
    plans = by_id(json.loads((HERE/'matched-plan.json').read_text(encoding='utf8')), 'case')
    answers = {m:by_id(rows(HERE/'scored-0001'/m/'answers.jsonl'), 'case') for m in MODELS}
    with (HERE/'substantive-review-0001.psv').open(encoding='utf-8-sig',newline='') as stream:
        judgments = by_id(list(csv.DictReader(stream,delimiter='|')), 'case')
    for mapping in (plans, judgments, *answers.values()):
        if len(questions) != 80 or mapping.keys() != questions.keys():
            raise ValueError('Expected the same 80 unique cases in each input')
    if len({a['review_id'] for model in answers.values() for a in model.values()}) != 320:
        raise ValueError('Expected 320 unique answer IDs')
    output = []
    totals = {m:{} for m in MODELS}
    for case, q in questions.items():
        plan = plans[case]
        if q['question'] != plan['question']:
            raise ValueError(f'Question text differs for {case}')
        articles = [int(hit['article']) for hit in plan['evidence']]
        missing = sorted(set(q['required_articles'])-set(articles))
        coverage = 'unsupported-control' if q['support']=='unsupported' else 'missing-article' if missing else 'all-labeled-articles'
        evidence = '\n\n'.join(f'[S{i}] Article {hit["article"]}\n{hit["canonical_text"]}'
                               for i,hit in enumerate(plan['evidence'],1))
        for model in MODELS:
            if answers[model][case]['model'] != model:
                raise ValueError(f'Model mismatch for {case}')
            score, separator, note = judgments[case][model].partition(' ')
            if score not in ('0','1') or not separator or not note.strip():
                raise ValueError(f'Missing verdict or reason for {case} {model}')
            output.append(dict(case=case,model=model,score=int(score),reason=note,cohort=q['cohort'],
                               language=q['language'],support=q['support'],evidence_coverage=coverage,
                               required_articles=' '.join(map(str,q['required_articles'])),
                               missing_articles=' '.join(map(str,missing)),
                               question=q['question'], answer=answers[model][case]['final'],
                               supplied_evidence=evidence, review_id=answers[model][case]['review_id']))
            for group in ('overall',q['cohort'],q['language'],q['support'],coverage):
                scores = totals[model].setdefault(group,dict(correct=0,total=0))
                scores['correct'] += int(score)
                scores['total'] += 1
    with (HERE/'substantive-review-0001.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    summary = {'pairs_reviewed':len(output),'models':totals}
    (HERE/'substantive-review-0001-summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    main()
