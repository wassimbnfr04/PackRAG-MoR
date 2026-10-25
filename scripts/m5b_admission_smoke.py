"""Small real signed/Granite/LFM walking path before full-corpus expansion."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from kpack_builder.core import canonical,sha
from kpack_builder.research import build_pack
from product.packrag.calibration import fit
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_policy import GROUNDED
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import retrieve,dense_text,features,AR_RETRIEVAL
from product.packrag.runtime import PackRAG
from scripts.m5_host_runtime import host_server
from scripts.labour_code_fixture import chunks

ROOT=Path(__file__).resolve().parents[1]
QUESTIONS=[
 ('fit-age','شنو هو السن الأدنى لتشغيل الأحداث؟',{'143'}),
 ('fit-nursing','وضح استراحة الرضاعة المؤدى عنها بعد الرجوع للشغل',{'161'}),
 ('fit-maternity','ما مدة إجازة الولادة للحامل بشهادة طبية؟',{'152'}),
 ('fit-rest','ما مدة الراحة الأسبوعية الإلزامية؟',{'205'}),
 ('valid-leave','ما شروط العطلة السنوية المؤدى عنها ومدتها؟',{'231'}),
 ('valid-hours','ما هي ساعات الشغل في النشاطات الفلاحية وغير الفلاحية؟',{'184'}),
]
SMOKE_QUESTION='ماهو السن الأدنى لقبول الأحداث في الشغل؟'


def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def main():
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.assets_root=a.assets_root.resolve();a.out.mkdir(parents=True,exist_ok=False)
    encoder=GraniteEncoder(a.assets_root/'models/v1.3/granite')
    old=ROOT/'artifacts/m5/labour-code-articles-0001'
    data=json.loads((old/'dataset.json').read_text(encoding='utf8'))
    with VerifiedPack(old/data['pack_path'],[(old/data['public_key']).read_bytes()],developer_mode=True) as pack:
        sources=[dict(s) for s in pack.source_records]
        mapping=data['logical_by_chunk']
        rows=[dict(id=mapping[r['chunk_id']],source_id=r['source_id'],article=r['article'],text=r['canonical_text'],
                   title=r['title'],section=r['section'],parent=r['parent_section_id'],locator=r['locator'],
                   page_start=r['page_start'],page_end=r['page_end'],start=r['character_start'],end=r['character_end'],
                   instrument_aliases=['مدونة الشغل','القانون 65.99']) for r in pack.chunks]
    # Freeze questions and developer article judgements before retrieval/model.
    authored=dict(judgements='DEVELOPMENT_ASSISTANT_NOT_INDEPENDENT',questions=[dict(id=i,question=q,gold_articles=sorted(g)) for i,q,g in QUESTIONS],smoke_question=SMOKE_QUESTION)
    write(a.out/'authored-before-retrieval.json',authored)
    raw_path,key,_=build_pack(a.out/'uncalibrated-pack',rows,sources,encoder,pack_id='org.packrag.m5b.small-walk')
    cases=[]
    with VerifiedPack(raw_path,[key],developer_mode=True) as pack:
        for identifier,text,gold in QUESTIONS:
            q=Query(text,'2021-02-09','MA',False)
            candidates,ambiguous=retrieve((pack,),q,encoder.encode(dense_text(text)))
            assert not ambiguous
            cases.append(dict(id=identifier,group=identifier,question=text,candidates=[dict(features(c,text,AR_RETRIEVAL),gold=c.chunk['article'] in gold,article=c.chunk['article']) for c in candidates]))
        no_admission,_=retrieve((pack,),Query(SMOKE_QUESTION,'2021-02-09','MA'),encoder.encode(dense_text(SMOKE_QUESTION)))
        assert no_admission and not any(c.relevant for c in no_admission)
    fitting=dict(role='DEVELOPMENT_FIT',author='PackRAG assistant development fixture',cases=cases[:4])
    validation=dict(role='DEVELOPMENT_VALIDATION',author='PackRAG assistant development fixture',cases=cases[4:])
    write(a.out/'fit.json',fitting);write(a.out/'validation.json',validation)
    report=fit(fitting,validation);write(a.out/'calibration.json',report)
    if report['status']!='DEVELOPMENT_CALIBRATED':
        raise RuntimeError('Small calibration objective unmet; do not invent a threshold')
    path,key,_=build_pack(a.out/'development-calibrated-pack',rows,sources,encoder,pack_id='org.packrag.m5b.small-walk',calibration=report)
    paths=list((ROOT/'product/packrag').rglob('*.py'))+[ROOT/'kpack_builder/research.py',Path(__file__)]
    frozen={str(p.relative_to(ROOT)).replace('\\','/'):file_sha(p) for p in paths}
    write(a.out/'frozen-before-generation.json',dict(sources=frozen,pack_sha256=file_sha(path),question_sha256=sha(SMOKE_QUESTION.encode('utf8'))))
    with host_server(a.assets_root,a.out,policy=GROUNDED) as backend,VerifiedPack(path,[key],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack)
        result=PackRAG(registry,encoder,backend,GROUNDED,retrieval_policy=AR_RETRIEVAL).answer(Query(SMOKE_QUESTION,'2021-02-09','MA'))
        write(a.out/'result.json',result)
        (a.out/'final-only.txt').write_text(backend.last_final or '[No completed final]',encoding='utf8')
        if backend.last_prompt is not None:
            write(a.out/'selected-evidence.json',[dict(source=f'S{i}',text=r.text) for i,r in enumerate(backend.last_prompt.representations,1)])
        if not result.get('timings',{}).get('generation'):
            raise RuntimeError('Natural question did not reach actual generation: '+result['state'])
        if result['state'] not in ('ANSWER_ACCEPTED','QUOTES_ONLY') or not result['sources']:
            raise RuntimeError('Integrated usable-output smoke failed: '+result['state'])
    assert frozen=={str(p.relative_to(ROOT)).replace('\\','/'):file_sha(p) for p in paths}
    write(a.out/'summary.json',dict(status='INTEGRATED_HOST_WALK_PASS_NOT_SEMANTIC_APPROVAL',state=result['state'],
        natural_query=True,uncalibrated_block_preserved=True,calibration='DEVELOPMENT_CALIBRATED',development_cases=6,
        generation_calls=1,independent_legal_review=False,android=False))
    print(result['state'],result['answer'],flush=True)


if __name__=='__main__':
    main()
