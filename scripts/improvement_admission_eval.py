"""Two-call native isolation check; actual embedding retrieval and no semantic oracle."""
import argparse
import json
from pathlib import Path
from contextlib import ExitStack
import zipfile
from nacl.signing import SigningKey
from kpack_builder.core import key_id, write_archive
from product.packrag.config import LOCK, file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.admission import AdmissionProfile, focused_candidates
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.runtime import PackRAG
from product.packrag.retrieval import Query, retrieve
from product.packrag.generation_policy import QUOTES
from scripts.m5_host_runtime import host_server
from scripts.m5_synthetic_pack import build_pack


def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')


def run(assets,output):
    output.mkdir(parents=True,exist_ok=False)
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    en,key,ids=build_pack(output/'english',[
        dict(id='pump',title='Cobalt-Q inspection',text='Disconnect Cobalt-Q power before inspection.',aliases=['Cobalt-Q']),
        dict(id='garden',title='Garden seedlings',text='Garden seedlings need moist soil.',aliases=[]),
    ],encoder,schema='1.0',name='i2-english')
    ar,_,_=build_pack(output/'arabic',[dict(id='garden-ar',title='حديقة',text='تحتاج الشتلات إلى تربة رطبة.',aliases=[])],
        encoder,language='ar',schema='1.1',name='i2-arabic')
    with zipfile.ZipFile(ar) as z:
        manifest=json.loads(z.read('manifest.json'));payload={f['path']:z.read(f['path']) for f in manifest['files']}
    signer=SigningKey.generate();manifest['schema_version']='1.0'
    manifest['generator_compatibility'].update(core_api='1.x',preferred_generator_language='en')
    manifest['publisher']['key_id']=key_id(bytes(signer.verify_key))
    ar=output/'arabic-without-english.kpack';write_archive(ar,manifest,payload,signer)
    (output/'arabic-public-key.raw').write_bytes(bytes(signer.verify_key))
    question='How do I inspect Cobalt-Q?';query=Query(question,'2026-10-27');vector=encoder.encode(query.normalized)
    # Definitions and reference identities are frozen before model generation.
    reference=dict(question=question,as_of=query.as_of,query_vector=vector.tolist(),
        expected_selected_chunk_ids=[ids[0]],expected_legacy_mixed_state='NO_ELIGIBLE_GENERATOR_REPRESENTATION',
        expected_focused_state='ANSWER_ACCEPTED',packs=[
            dict(file='english/synthetic.kpack',key='english/public-key.raw',sha256=file_sha(en)),
            dict(file='arabic-without-english.kpack',key='arabic-public-key.raw',sha256=file_sha(ar))],
        script_sha256=file_sha(Path(__file__)),model=LOCK['generator'],development_only=True,
        purpose='Synthetic pack-isolation integration, not broad quality/calibration/phone-speed measurement')
    write(output/'frozen.json',reference)
    cases=[('legacy-english',[0],AdmissionProfile.LEGACY),('legacy-mixed',[0,1],AdmissionProfile.LEGACY),
           ('focused-mixed',[0,1],AdmissionProfile.FOCUSED)]
    calls=0;results=[]
    with host_server(assets,output,policy=QUOTES) as backend,ExitStack() as stack:
        packs=[stack.enter_context(VerifiedPack(en,[key],developer_mode=True)),
               stack.enter_context(VerifiedPack(ar,[bytes(signer.verify_key)],developer_mode=True))]
        request=backend.request
        def bounded(endpoint,body=None):
            nonlocal calls
            if endpoint=='/completion':
                if calls>=2:raise RuntimeError('Two-call isolation check budget exceeded')
                calls+=1
                with (output/'native-calls.jsonl').open('a',encoding='utf8') as f:
                    f.write(json.dumps(dict(call=calls,prefill_tokens=len(body['prompt']),cap=body['n_predict']))+'\n')
            return request(endpoint,body)
        backend.request=bounded
        for name,indices,admission in cases:
            registry=SessionRegistry()
            for index in indices:registry.activate(packs[index])
            before=calls
            result=PackRAG(registry,encoder,backend,QUOTES,admission_profile=admission).answer(query)
            result.update(case=name,native_calls=calls-before,publisher_authenticated=True)
            write(output/f'{name}.json',result)
            results.append(dict(case=name,state=result['state'],answer=result['answer'],native_calls=calls-before,
                selected_chunks=[c['chunk_id'] for c in result['selected']],prefill_tokens=result.get('token_budget',{}).get('prefill'),
                timings=result['timings']))
            expected='NO_ELIGIBLE_GENERATOR_REPRESENTATION' if name=='legacy-mixed' else 'ANSWER_ACCEPTED'
            if result['state']!=expected:raise RuntimeError(f'{name}: observed {result["state"]}; inspect before changing the test')
        probes=[]
        for raw,expected in [(question,ids[0]),('What should be disconnected before an inspection?',ids[0]),
                ('How should I keep soil around young plants?',ids[1]),('What is the weather tomorrow?',None)]:
            q=Query(raw,query.as_of);rows,_=retrieve(tuple(packs),q,encoder.encode(q.normalized),candidate_wise=True)
            probes.append(dict(question=raw,expected=expected,ordered=[c.chunk['chunk_id'] for c in rows],
                raw_rank=next((i for i,c in enumerate(rows,1) if c.chunk['chunk_id']==expected),None),
                admitted=[c.chunk['chunk_id'] for c in focused_candidates(rows)],
                calibration='UNCALIBRATED',scope='Tiny diagnostic; Recall@K over three chunks is not a useful scale benchmark'))
        write(output/'retrieval-probes.json',probes)
    write(output/'summary.json',dict(status='INTEGRATION_CASES_PASS_NOT_QUALITY_PROMOTION',native_calls=calls,cases=results,
        limitations=['Only one synthetic question generated','No calibration precision estimate','No phone inference','Model and output profile unchanged']))
    print(json.dumps(dict(native_calls=calls,cases=[{'case':c['case'],'state':c['state'],'answer':c['answer']} for c in results]),ensure_ascii=False),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();run(a.assets_root.resolve(),a.out.resolve())
