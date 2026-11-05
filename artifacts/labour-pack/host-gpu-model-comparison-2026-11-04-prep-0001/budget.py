import json
from pathlib import Path

CONFIG = json.loads(Path(__file__).with_name('assets.json').read_text(encoding='utf-8-sig'))
def allocate(prefill_by_model):
    """Use the largest measured template cost so every arm gets the same cap."""
    model_ids = {m['id'] for m in CONFIG['models']}
    if set(prefill_by_model) != model_ids or any(type(n) is not int or n <= 0 for n in prefill_by_model.values()):
        raise ValueError('Expected positive token counts from all five model templates')
    budget = CONFIG['budget']
    prefill = max(prefill_by_model.values())
    if prefill > budget['max_prefill']:
        raise ValueError('Remove a whole evidence group for every arm and measure again')
    output = budget['context'] - budget['boundary_margin'] - prefill
    return dict(prefill_max=prefill, reasoning_cap=output-budget['final_reserve'], output_cap=output)

if __name__ == '__main__':
    for n in (1200, 1800, 2400):
        result = allocate({m['id']:n for m in CONFIG['models']})
        print(result)
