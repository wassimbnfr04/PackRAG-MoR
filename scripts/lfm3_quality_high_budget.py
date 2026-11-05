"""Owner-requested quality batch: actual retrieval reverified,10new/2reused calls."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import time
from product.packrag.admission import development_context
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.output import validate_final
from product.packrag.packs import VerifiedPack
from product.packrag.plain_policy import PLAIN_FR_V2,nonclaim_label
from product.packrag.prompt import prepare,user_message
from product.packrag.retrieval import Query,retrieve
from product.packrag.retrieval_m5b import AR_RETRIEVAL,dense_text,retrieve as ar_retrieve
from product.packrag.quantity_provenance import validate_quantities
from scripts.lfm3_prepare import ROOT,OUT as ORIGINAL
from scripts.lfm3_eval import SelectionTokenizer,safe_capture
from scripts.lfm3_budget_eval import host_server,body,emission,OUT as HIGHER

OUT=ROOT/'artifacts/improvements/lfm3-quality-4096-2026-10-28-0001'
REUSED={'FR12':HIGHER/'host-FR12-4096-0001','NR14':HIGHER/'host-NR14-4096-0001'}


def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def verify_sources(client,cases):
    encoder=GraniteEncoder(ROOT.parent/'models/v1.3/granite');verified=[]
    for lang in ('fr','ar'):
        if lang=='fr':
            fixture=ROOT/'artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack'
            pack_path,key_path=fixture/'development-only.kpack',fixture/'public-key.raw'
        else:
            fixture=ROOT/'artifacts/answer-quality/inputs-0003'
            pack_path,key_path=fixture/'annotated.kpack',fixture/'public-key.raw'
        with VerifiedPack(pack_path,[key_path.read_bytes()],developer_mode=True) as pack:
            for case in (c for c in cases if c['language']==lang):
                query=Query(case['question'],case['as_of'],'MA')
                vector=encoder.encode(query.normalized if lang=='fr' else dense_text(query.raw,AR_RETRIEVAL))
                candidates,ambiguous=retrieve((pack,),query,vector,candidate_wise=True) if lang=='fr' else ar_retrieve((pack,),query,vector,AR_RETRIEVAL)
                if ambiguous:raise RuntimeError('Unexpected retrieval ambiguity')
                admitted,required,admission=development_context(candidates,query,dense_margin=.025)
                tokenizer=SelectionTokenizer(client,lang)
                selected=prepare(query,(pack.identity,),admitted,tokenizer,PLAIN_FR_V2,required_by_origin=required)
                rendering={e.origin_key:r for e,r in zip(selected.evidence,selected.representations,strict=True)}
                message=user_message(query,(pack.identity,),selected.evidence,rendering,grounded=True)
                identities=[(e.chunk['chunk_id'],e.chunk['text_sha256'],r.text_sha256) for e,r in zip(selected.evidence,selected.representations,strict=True)]
                expected=[(s['chunk_id'],s['canonical_sha256'],s['generator_sha256']) for s in case['sources']]
                if message!=case['user'] or tokenizer.system!=case['system'] or identities!=expected or list(pack.identity)!=case['pack_identity']:
                    raise RuntimeError('Actual retrieval/context changed: '+case['id'])
                verified.append(dict(case=case['id'],selected_identities=identities,
                    user_sha256=hashlib.sha256(message.encode('utf8')).hexdigest(),
                    original_and_current_exact_match=True,admission=admission,
                    candidates=[dict(chunk_id=c.chunk['chunk_id'],article=c.chunk['article'],dense_cosine=c.dense_cosine,
                        dense_rank=c.dense_rank,sparse_rank=c.sparse_rank,fused_rank=c.final_rank,relevant=c.relevant) for c in candidates]))
                print('RETRIEVAL_VERIFIED',case['id'],[e.chunk['article'] for e in selected.evidence],flush=True)
    return verified


def quantity_replay(row,case):
    checks=[]
    if row['complete']:
        for paragraph in re.split(r'\n\s*\n',row['final_only']):
            if nonclaim_label(paragraph) or paragraph=='INSUFFICIENT_EVIDENCE':continue
            cited=set(re.findall(r'\[(S[1-9][0-9]*)\]',paragraph))
            text='\n'.join(s['generator_text'] for s in case['sources'] if s['id'] in cited)
            reason,items=validate_quantities(paragraph,text,case['question'],language='fr' if case['language']=='fr' else None)
            checks.append(dict(reason=reason,entries=items))
    return checks


def require_reused_compatible(row,identity,case,prefill):
    if (row['case'],row['question'],row['target'],row['context'],row['total_emitted_cap'],row['prefill_tokens'])!=(
        case['id'],case['question'],'host',6144,4096,prefill):
        raise RuntimeError('Reused setting/input mismatch')
    if identity.get('official_template_parity') is not True or identity.get('prefill')!=prefill:
        raise RuntimeError('Reused template/input contract differs')
    for key,text in (('system_sha256',case['system']),('user_sha256',case['user'])):
        if identity.get(key)!=hashlib.sha256(text.encode('utf8')).hexdigest():
            raise RuntimeError('Reused actual prompt differs')
    echo=row['generation_settings']
    for key,value in dict(n_predict=4096,temperature=.1,top_k=50,repeat_penalty=1.1,repeat_last_n=64,
        top_p=1.0,min_p=0.0,presence_penalty=0.0,frequency_penalty=0.0,seed=0).items():
        if key not in echo or abs(echo[key]-value)>1e-6:raise RuntimeError('Reused sampler mismatch')
    if echo.get('samplers')!=['penalties','top_k','temperature']:
        raise RuntimeError('Reused sampler chain differs')


def run():
    OUT.mkdir(exist_ok=False)
    parent=ORIGINAL/'freeze-0003/cases.json';cases=json.loads(parent.read_text(encoding='utf8'))
    if len(cases)!=12:raise RuntimeError('Original case scope changed')
    protected={}
    paths=[Path(__file__),ROOT/'scripts/lfm3_budget_eval.py',ROOT/'scripts/lfm3_eval.py',
        ROOT/'scripts/comparison_host.py',ROOT/'docs/adr/ADR-027-lfm3-larger-budget-quality-reaudit.md',parent,
        ORIGINAL/'assets-verified.json',ROOT/'product/tests/test_lfm3_quality_reuse.py']
    paths+=list((ROOT/'product/packrag').rglob('*.py'))+list((ROOT/'product/config').glob('*.json'))
    for source in paths:
        name=source.relative_to(ROOT);target=OUT/'source-capsule'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target);protected[name.as_posix()]=file_sha(source)
    write(OUT/'cases.json',cases)
    write(OUT/'frozen-before-inference.json',dict(protected=protected,cases_sha256=file_sha(OUT/'cases.json'),
        cases=[c['id'] for c in cases],new_completions=10,reused_cases=list(REUSED),total_evaluated=12,
        generated_cap=4096,context=6144,prefill_cap=1024,thinking=True,separate_reasoning_cap=None,
        sampler=dict(temperature=.1,top_k=50,repeat_penalty=1.1,seed=0),
        purpose='SEEN_SOURCE_BASED_QUALITY_DIAGNOSIS_NOT_PROMOTION',phone_test=False,model_changed=False,
        exact_retrieval_reverification_required=True,independent_review=False))
    records=[];ledger=OUT/'native-calls.jsonl'
    with host_server(OUT,6144) as (client,_):
        verification=verify_sources(client,cases)
        write(OUT/'actual-retrieval-reverification.json',verification)
        closing=client.request('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens']
        if len(closing)!=1:raise RuntimeError('Unexpected actual closer')
        for case in cases:
            if any(file_sha(ROOT/n)!=h for n,h in protected.items()):raise RuntimeError('Frozen quality code/data changed')
            _,tokens=client.render(case['system'],case['user'])
            request=body(tokens,4096,6144)
            if case['id'] in REUSED:
                prior=REUSED[case['id']];row=json.loads((prior/'record.json').read_text(encoding='utf8'))
                capture=json.loads((prior/'native-final-capture.json').read_text(encoding='utf8'))
                identity=json.loads((prior/'prompt-identity.json').read_text(encoding='utf8'))
                require_reused_compatible(row,identity,case,len(tokens))
                provenance=dict(reused=True,path=prior.relative_to(ROOT).as_posix(),record_sha256=file_sha(prior/'record.json'),
                    capture_sha256=file_sha(prior/'native-final-capture.json'),new_generation_calls=0)
            else:
                count=len(ledger.read_text().splitlines()) if ledger.exists() else 0
                if count>=10:raise RuntimeError('New quality allocation exhausted')
                with ledger.open('a',encoding='utf8') as stream:stream.write(json.dumps(dict(index=count+1,case=case['id'],
                    started_unix=time.time(),request={k:v for k,v in request.items() if k!='prompt'},prefill=len(tokens)))+'\n')
                start=time.perf_counter();response=client.request('/completion',request)
                capture=safe_capture(response,closing[0]);write(OUT/('native-final-capture-'+case['id']+'.json'),capture)
                row=emission(response,closing[0],4096)
                row.update(context=6144,prefill_tokens=len(tokens),target='host',host_observed_wall_ms=(time.perf_counter()-start)*1000)
                provenance=dict(reused=False,new_generation_calls=1)
            row.update(case=case['id'],question=case['question'],language=case['language'],supported=case['supported'],
                provenance=provenance,actual_selected_evidence=case['sources'],retrieval_reverified_exact=True,
                semantic_review='PENDING_SOURCE_REVIEW')
            result=validate_final(row['final_only'] or '',{s['id'] for s in case['sources']},truncated=not row['complete'],nonclaim_paragraph=nonclaim_label)
            row['structural']=asdict(result);row['quantity_checks']=quantity_replay(row,case)
            write(OUT/(case['id']+'.json'),row);records.append(row)
            with (OUT/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            print('QUALITY',case['id'],'complete',row['complete'],'tokens',row['emitted_token_count'],
                'reasoning',row['reasoning_partition'],'reused',provenance['reused'],flush=True)
    write(OUT/'finished.json',dict(cases=len(records),new_completion_requests=10,reused_records=2,
        semantic_review='PENDING',product_promotion=False,all_native_jobs_closed=True))


if __name__=='__main__':run()
