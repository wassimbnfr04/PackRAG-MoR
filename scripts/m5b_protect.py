"""Capture/verify immutable pre-M5b evidence and the old pilot source capsule."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/m5b/protection-0001'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify:
        data = json.loads((OUT/'protected.json').read_text(encoding='utf8'))
        bad = [n for n, h in data['files'].items() if digest(ROOT/n) != h]
        bad += [n for n, h in data['owner_edit'].items() if digest(ROOT/n) != h]
        bad += ['capsule:'+n for n, h in data['pilot_capsule_sources'].items()
                if digest(OUT/'pilot-source-capsule'/n) != h]
        if bad:
            raise ValueError('Protected files changed: '+repr(bad))
        print('PASS: protected evidence/default/Android/owner and pilot capsule', len(data['files']))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    if any(OUT.iterdir()):
        raise ValueError('Refusing to overwrite a protection capture')
    git = ['git', '-c', 'safe.directory='+ROOT.as_posix()]
    tracked = subprocess.check_output(git+['ls-files', '-z'], cwd=ROOT).decode().split('\0')
    files = {n: digest(ROOT/n) for n in tracked if n and
             (n.startswith(('artifacts/', 'gates/', 'docs/v1.3/', 'product/android/')) or n in (
                 'product/config/toolchain.lock.json', 'product/config/generation-profile-quotes-v1.json',
                 'product/config/generation-profile-grounded-answer-v1.json', 'product/packrag/generation_policy.py'))}
    frozen = json.loads((ROOT/'artifacts/m5/labour-code-articles-0001/FROZEN_INPUTS.json').read_text(encoding='utf8'))
    for name, expected in frozen['sources'].items():
        assert digest(ROOT/name) == expected, name
        dst = OUT/'pilot-source-capsule'/name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/name, dst)
    data = dict(base_commit=subprocess.check_output(git+['rev-parse', 'HEAD'], cwd=ROOT).decode().strip(),
                files=files, pilot_capsule_sources=frozen['sources'],
                owner_edit={'docs/m5/M5A_RESULTS.md': digest(ROOT/'docs/m5/M5A_RESULTS.md')})
    (OUT/'protected.json').write_text(json.dumps(data, indent=2)+'\n', encoding='utf8')
    print('Protected', len(files), 'files; source capsule', len(frozen['sources']))


if __name__ == '__main__':
    main()
