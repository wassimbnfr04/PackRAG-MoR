"""One reviewable case per invocation; bounded shared native-request ledger.

Pilot judgments are source-based assistant review, never independent approval.
No automatic answer-string grader or automatic semantic promotion exists here.
"""
import argparse
import json
from pathlib import Path
import time
from product.packrag.config import LOCK,file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import AR_RETRIEVAL
from product.packrag.runtime import PackRAG
from product.packrag.structured_policy import ONE,TWO
from scripts.m5_host_runtime import host_server

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/answer-quality'


def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def sources():
    paths=list((ROOT/'product/packrag').rglob('*.py'))+list((ROOT/'kpack_builder').glob('*.py'))
    paths+=list((ROOT/'product/config').glob('*.json'))
    paths+=[ROOT/'scripts'/n for n in ('answer_quality_eval.py','answer_quality_prepare.py','m5_host_runtime.py')]
    return {p.relative_to(ROOT).as_posix():file_sha(p) for p in sorted(paths)}


def ledger():
    p=BASE/'native-calls.jsonl'
    return [json.loads(line) for line in p.read_text(encoding='utf8').splitlines()] if p.exists() else []


def run(inputs,out,assets,candidate,case_id):
    decision=BASE/'pilot-decision.json'
    if decision.exists() and json.loads(decision.read_text(encoding='utf8')).get('status')=='NEITHER_CANDIDATE_QUALIFIED_STOP_DEPENDENT_EVALUATION':
        raise RuntimeError('PILOT_FAILED_DEPENDENT_EVALUATION_HELD')
    frozen=json.loads((inputs/'manifest.json').read_text(encoding='utf8'))
    for name,digest in frozen['files'].items():
        if file_sha(inputs/name)!=digest:raise RuntimeError('FROZEN_INPUT_CHANGED')
    cases=json.loads((inputs/'pilot.json').read_text(encoding='utf8'))
    case=next(c for c in cases if c['id']==case_id)
    # Before each later pilot case require review of the immediately prior one.
    prior=[r for r in sorted(BASE.glob('pilot-*/record.json')) if json.loads(r.read_text(encoding='utf8'))['candidate']==candidate]
    if prior:
        review=prior[-1].parent/'assistant-review.json'
        if not review.exists() or json.loads(review.read_text(encoding='utf8')).get('continue_pilot') is not True or json.loads(review.read_text(encoding='utf8')).get('materially_wrong_accepted') is True:
            raise RuntimeError('PILOT_REVIEW_HOLD')
    policy=ONE if candidate=='A' else TWO
    if len(ledger())+(1 if candidate=='A' else 2)>38:raise RuntimeError('GLOBAL_CALL_CEILING')
    out.mkdir(parents=True,exist_ok=False)
    bound=sources();write(out/'frozen.json',dict(sources=bound,inputs=frozen,model=LOCK['generator'],
        case=case,candidate=candidate,semantic_judgment='ASSISTANT_SOURCE_REVIEW_REQUIRED'))
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    with host_server(assets,out,policy=policy) as backend,VerifiedPack(inputs/'annotated.kpack',[(inputs/'public-key.raw').read_bytes()],developer_mode=True) as pack:
        original=backend.request
        def request(endpoint,body=None):
            if endpoint=='/completion':
                entries=ledger()
                if len(entries)>=38:raise RuntimeError('GLOBAL_CALL_CEILING')
                row=dict(index=len(entries)+1,case=case_id,candidate=candidate,run=out.relative_to(ROOT).as_posix(),
                    started_unix=time.time(),generated_cap=body['n_predict'],reasoning_cap=body.get('reasoning_budget_tokens'))
                with (BASE/'native-calls.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
            response=original(endpoint,body)
            if endpoint=='/completion':
                content=response.get('content','');tokens=response.get('tokens',[])
                closing=original('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens']
                partition=tokens.index(closing[0])+1 if len(closing)==1 and closing[0] in tokens else None
                audit=dict(emitted_token_count=len(tokens),reasoning_token_count=partition,
                    total_cap=body['n_predict'],reasoning_cap=body.get('reasoning_budget_tokens'),
                    stop_type=response.get('stop_type'),timings=response.get('timings'),
                    final_only=content.split('</think>',1)[1].strip() if content.count('</think>')==1 else None)
                with (out/'native-emissions.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(audit,ensure_ascii=False)+'\n')
            return response
        backend.request=request
        registry=SessionRegistry();registry.activate(pack)
        result=PackRAG(registry,encoder,backend,policy,retrieval_policy=AR_RETRIEVAL).answer(Query(case['question'],'2021-02-09','MA'))
        record=dict(case=case_id,candidate=candidate,question=case['question'],result=result,
            final_only=backend.last_final,semantic_review='PENDING',independent_human_review='PENDING')
        write(out/'record.json',record)
        lines=['# Exact pilot output and selected sources','',case['question'],'',
            'Candidate '+candidate+'; automatic state '+result['state']+'. This is a contract state, not semantic approval.','',
            result.get('answer') or '[No accepted answer]','', '## Exact final-only generation','',
            '```json',backend.last_final or '[No final generated]','```','']
        for source in result.get('selected',[]):lines += ['## '+source['id']+' / '+source['chunk_id'],'',source.get('canonical_text',''),'']
        (out/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    if sources()!=bound:raise RuntimeError('SOURCE_CHANGED_DURING_RUN')
    print(candidate,case_id,result['state'],'native requests so far',len(ledger()),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--candidate',choices=['A','B'],required=True);p.add_argument('--case',required=True)
    a=p.parse_args();run(a.inputs.resolve(),a.out.resolve(),a.assets_root.resolve(),a.candidate,a.case)


if __name__=='__main__':main()
