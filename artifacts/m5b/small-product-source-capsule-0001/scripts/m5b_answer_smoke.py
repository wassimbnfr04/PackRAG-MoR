"""One actual v2 product gate on the existing small signed article fixture."""
import argparse
import json
from pathlib import Path
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_v2 import GROUNDED_V2
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import AR_RETRIEVAL
from product.packrag.runtime import PackRAG
from scripts.m5_host_runtime import host_server

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'artifacts/m5b/admission-walk-0003/development-calibrated-pack'


def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def sources():
    paths=list((ROOT/'product/packrag').rglob('*.py'))+list((ROOT/'product/config').glob('*.json'))+[Path(__file__)]
    return {p.relative_to(ROOT).as_posix():file_sha(p) for p in sorted(paths)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.assets_root=a.assets_root.resolve();a.out.mkdir(parents=True,exist_ok=False)
    old=json.loads((ROOT/'artifacts/m5/labour-code-articles-0001/dataset.json').read_text(encoding='utf8'))
    case=next(c for c in old['cases'] if c['id']=='LC03')
    frozen=dict(sources=sources(),pack_sha256=file_sha(FIXTURE/'development.kpack'),case=case,track='SEEN_REGRESSION_NOT_FRESH_OR_HELDOUT')
    write(a.out/'frozen-before-generation.json',frozen)
    encoder=GraniteEncoder(a.assets_root/'models/v1.3/granite')
    with host_server(a.assets_root,a.out,policy=GROUNDED_V2) as backend,VerifiedPack(FIXTURE/'development.kpack',[(FIXTURE/'public-key.raw').read_bytes()],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack)
        result=PackRAG(registry,encoder,backend,GROUNDED_V2,retrieval_policy=AR_RETRIEVAL).answer(Query(case['question'],'2021-02-09','MA'))
        write(a.out/'result.json',result)
        (a.out/'final-only.txt').write_text(backend.last_final or '[No completed final]',encoding='utf8')
        if backend.last_prompt:
            write(a.out/'selected-evidence.json',[dict(source=f'S{i}',text=r.text) for i,r in enumerate(backend.last_prompt.representations,1)])
        if not result.get('timings',{}).get('generation'):
            raise RuntimeError('ACTUAL_GENERATION_NOT_REACHED:'+result['state'])
        if result['state'] not in ('ANSWER_ACCEPTED','ANSWER_PARTIAL','QUOTES_ONLY'):
            raise RuntimeError('UNUSABLE_INTEGRATED_OUTPUT:'+result['state'])
    assert frozen['sources']==sources(),'SOURCE_CHANGED_DURING_RUN'
    write(a.out/'summary.json',dict(status='ACTUAL_OUTPUT_RECORDED_SEMANTIC_REVIEW_REQUIRED',state=result['state'],question=case['id'],
        generation_calls=1,article_scope=9,new_corpus_used=False,heldout=False,android=False))
    print(result['state'],result['answer'],flush=True)


if __name__=='__main__':main()
