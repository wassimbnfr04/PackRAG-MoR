"""Export case-level audit rows from the frozen benchmark output."""

from argparse import ArgumentParser
from collections import Counter
import csv
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def main():
    parser = ArgumentParser()
    parser.add_argument('run', type=Path)
    run = parser.parse_args().run
    fixture = {row['source']: row['device'] for row in read(run/'frozen.json')['new_repair_sources']}
    rows = []
    for cohort in ('labour', 'repair', 'software', 'repair_stress'):
        catalog = read(run/f'{cohort}-catalog.json')
        counts = Counter()
        for case in read(run/f'{cohort}-cases.json'):
            targets = case['requirements']
            n = len(targets)
            stages = case['counts']

            def sources(keys):
                return ' | '.join(catalog[key]['source_title']+' / '+catalog[key]['locator'] for key in keys)

            allowed = {fixture[catalog[key]['source_id']] for group in targets for key in group} if cohort == 'repair_stress' else set()
            wrong = {}
            for arm, stage in (('rank', 'rank_prompt'), ('coverage', 'coverage_prompt')):
                wrong[arm] = [key for key in case['stage_ids'][stage] if allowed and fixture[catalog[key]['source_id']] not in allowed]
                counts[(case['kind'], arm, 'wrong-device')] += bool(wrong[arm])
                counts[(case['kind'], arm, 'complete')] += n > 0 and stages[stage] == n
            counts[(case['kind'], 'cases')] += 1
            first = next((stage for stage in ('branch','shortlist','rank_prompt') if stages[stage]<n), '') if n else ''
            rows.append(dict(cohort=cohort, id=case['id'], kind=case['kind'], question=case['question'],
                             required=n, **stages, first_loss=first, oracle=case['oracle'],
                             actual_state=case['actual']['state'],
                             required_passages=' AND '.join(' OR '.join(sources([k]) for k in group) for group in targets),
                             top4_sources=sources(case['stage_ids']['top4']),
                             rank_prompt_sources=sources(case['stage_ids']['rank_prompt']),
                             coverage_prompt_sources=sources(case['stage_ids']['coverage_prompt']),
                             wrong_device_rank=sources(wrong['rank']), wrong_device_coverage=sources(wrong['coverage'])))
        print(cohort)
        print('\n'.join(f'{" / ".join(key)} = {count}' for key, count in sorted(counts.items())))
    with (run/'case-audit.csv').open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
