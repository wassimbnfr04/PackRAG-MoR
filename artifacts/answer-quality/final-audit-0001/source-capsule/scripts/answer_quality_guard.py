"""Protect old evidence/config/owner edits and bind the M5b baseline source."""
import argparse
import json
from pathlib import Path
import subprocess
from product.packrag.config import file_sha

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/answer-quality/protection-0001'


def main():
    p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');a=p.parse_args()
    if a.verify:
        d=json.loads((OUT/'manifest.json').read_text(encoding='utf8'))
        bad=[n for n,h in d['files'].items() if file_sha(ROOT/n)!=h]
        if bad:raise ValueError('PROTECTED_FILES_CHANGED:'+repr(bad))
        print('Protected files unchanged',len(d['files']));return
    old=json.loads((ROOT/'artifacts/m5b/small-product-revalidation-0001/summary.json').read_text(encoding='utf8'))
    assert all(file_sha(ROOT/n)==h for n,h in old['current_source_hashes'].items()),'M5B_BASELINE_SOURCE_CHANGED'
    git=['git','-c','safe.directory='+ROOT.as_posix()]
    names=subprocess.check_output(git+['ls-files','-z'],cwd=ROOT).decode().split('\0')
    protected={n:file_sha(ROOT/n) for n in names if n and (n.startswith(('artifacts/','gates/','docs/v1.3/','product/android/')) or
        n.startswith('product/config/') and 'structured' not in n)}
    protected['docs/m5/M5A_RESULTS.md']=file_sha(ROOT/'docs/m5/M5A_RESULTS.md')
    OUT.mkdir(parents=True,exist_ok=False)
    d=dict(base_commit=subprocess.check_output(git+['rev-parse','HEAD'],cwd=ROOT).decode().strip(),files=protected,
           baseline_source_hashes=old['current_source_hashes'],baseline_tests=1343,baseline_test_report='artifacts/m5b/quantity-repair-regression-0001/junit.xml')
    (OUT/'manifest.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
    print('Protected files captured',len(protected),'baseline1343pass still source-identical')


if __name__=='__main__':main()
