"""Source review and conservative rescoring of the saved ranking experiment."""
from collections import Counter

from replay import HERE, dump, metrics, read


def main():
    source = HERE / 'run-0003'
    result = {}
    for dataset in ('labour', 'repair', 'software'):
        rows = read(source / f'{dataset}-cases.json')
        catalog = read(source / f'{dataset}-catalog.json')
        for row in rows:
            if row['id'] == 'DEV-039-fr':
                # The main text and the final list item are both required.
                main, = [key for key, c in catalog.items() if c['locator'].endswith(':art105:p01')]
                tail, = [key for key, c in catalog.items() if c['locator'].endswith(':art105:p02')]
                row['targets'] = [[main], [tail]]
            if row['id'] == 'SW-09':
                # Other sections give the same flag and semantics. Credit them too.
                alternatives = [key for key, c in catalog.items()
                                if '--spec-ngram-map-k-min-hits' in c['canonical_text']
                                and ('minimum' in c['canonical_text'] or 'how often' in c['canonical_text'])]
                assert len(alternatives) == 3
                row['targets'] = [alternatives]
        stages = Counter()
        for row in rows:
            if not row['targets']:
                continue
            for stage in ('branch', 'ranked', 'top6'):
                ids = set(row['ranked']['baseline'][stage])
                if not all(ids.intersection(group) for group in row['targets']):
                    stages[stage] += 1
                    break
            else:
                stages['complete_top6'] += 1
        summary = metrics(rows)
        result[dataset] = dict(first_baseline_loss=dict(stages), variants=summary,
            unsupported_with_relevant_hits={variant: sum(bool(row['ranked'][variant]['relevant'])
                for row in rows if not row['targets']) for variant in summary})
        dump(HERE / f'reviewed-{dataset}-labels.json', {r['id']: r['targets'] for r in rows})
    dump(HERE / 'reviewed-summary.json', result)


if __name__ == '__main__':
    main()
