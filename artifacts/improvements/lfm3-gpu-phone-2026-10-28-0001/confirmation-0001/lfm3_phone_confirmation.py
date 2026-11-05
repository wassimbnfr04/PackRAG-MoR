"""Two owner-authorized untouched confirmations, new ledger; old runs immutable."""
import argparse
import json
from pathlib import Path
import shutil
import time
from product.packrag.config import file_sha
import scripts.lfm3_phone_perf as perf

OUT=perf.OUT/'confirmation-0001'


def start():
    OUT.mkdir(exist_ok=False)
    for source in (Path(__file__),Path(perf.__file__)):
        shutil.copyfile(source,OUT/source.name)
    now=time.time()
    (OUT/'frozen.json').write_text(json.dumps(dict(started_unix=now,untouched_window_seconds=180,
        deadline_unix=now+180,maximum_completions=2,configs=['cpu4','gpu4'],generated_tokens=256,
        owner_clarification='Only the final long Arabic phone run was in use; earlier short comparisons were untouched',
        owner_authorization='Yes, announce the start: one short CPU/GPU confirmation about3minutes',
        harness_sha256=file_sha(Path(perf.__file__)),wrapper_sha256=file_sha(Path(__file__)),
        profile='same frozen FR12prompt/context6144/model/runtime/sampler; no new source selection',
        warm_condition=True,maximum_start_thermal_status=3,
        thermal_note='Untouched WARM confirmation after long run; not cold-start replication. Keep OS throttling enabled; record actual start/end severity, do not isolate a causal speed claim across different temperatures.',
        phone_data_remains_on=True,product_changed=False),indent=2),encoding='utf8')
    print('Untouched confirmation window started',flush=True)


def run(config):
    frozen=json.loads((OUT/'frozen.json').read_text())
    if file_sha(Path(perf.__file__))!=frozen['harness_sha256'] or file_sha(Path(__file__))!=frozen['wrapper_sha256']:
        raise RuntimeError('Confirmation harness changed')
    if time.time()+65>frozen['deadline_unix']:
        raise RuntimeError('Do not start a native test beyond the owner-approved untouched window')
    ledger=OUT/'native-calls.jsonl'
    prior=[json.loads(s) for s in ledger.read_text().splitlines()] if ledger.exists() else []
    if len(prior)>=2 or any(r['config']==config for r in prior):raise RuntimeError('No duplicate/extra confirmation')
    if config=='gpu4' and not (OUT/'cpu4-micro-0001/record.json').exists():raise RuntimeError('CPU reference first')
    # A fresh process changes only this research module's output root, keeping the
    # exact tested native runner and all previous native ledgers unchanged.
    perf.OUT=OUT
    perf.run(config,max_thermal_start=3)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('start','cpu4','gpu4'));args=parser.parse_args()
    start() if args.phase=='start' else run(args.phase)
