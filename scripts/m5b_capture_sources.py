"""Capture exact completed-experiment sources before a bounded repair."""
import argparse
import json
from pathlib import Path
import shutil
from product.packrag.config import file_sha


def main():
    p=argparse.ArgumentParser();p.add_argument('--frozen',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();root=Path(__file__).resolve().parents[1]
    data=json.loads(a.frozen.read_text(encoding='utf8'))
    changed=[name for name,h in data['sources'].items() if file_sha(root/name)!=h]
    if changed:raise ValueError('SOURCE_ALREADY_CHANGED:'+repr(changed))
    a.out.mkdir(parents=True,exist_ok=False)
    for name in data['sources']:
        dst=a.out/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/name,dst)
    (a.out/'capsule.json').write_text(json.dumps(dict(frozen_file=str(a.frozen),frozen_sha256=file_sha(a.frozen),sources=data['sources']),indent=2)+'\n',encoding='utf8')
    print('Captured',len(data['sources']),'exact completed-run source files')


if __name__=='__main__':main()
