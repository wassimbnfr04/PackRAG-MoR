"""Fit development admission with explicit split provenance and no fake promotion."""
import argparse
import json
from pathlib import Path
from product.packrag.calibration import fit
from product.packrag.config import file_sha


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--fit',type=Path,required=True)
    p.add_argument('--validation',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--method',choices=['sparse','dense','hybrid'],default='hybrid')
    p.add_argument('--status',choices=['DEVELOPMENT_CALIBRATED','CALIBRATED'],default='DEVELOPMENT_CALIBRATED')
    a=p.parse_args()
    fitting=json.loads(a.fit.read_text(encoding='utf8'))
    validation=json.loads(a.validation.read_text(encoding='utf8'))
    if a.status=='CALIBRATED':
        # A boolean/role string cannot prove independence. Promotion additionally
        # needs a separate owner-reviewed provenance acceptance, not implemented
        # or fabricated by this development fitter.
        raise ValueError('INDEPENDENT_OWNER_REVIEW_GATE_REQUIRED: this fitter emits development status only')
    result=fit(fitting,validation,method=a.method)
    result['input_file_sha256']={str(a.fit):file_sha(a.fit),str(a.validation):file_sha(a.validation)}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x',encoding='utf8') as f:
        f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(result['status'])


if __name__=='__main__':
    main()
