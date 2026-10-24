"""Recheck immutable model finals after bounded audit fixes; never rewrite a run."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from product.packrag.config import file_sha
from product.packrag.grounded_policy import GROUNDED,grounded_units
from product.packrag.grounded_validation import validate_grounded
from scripts.m5_grounded_eval import sources


def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def revalidate(run,out,dataset,assets=None):
    out.mkdir(parents=True,exist_ok=False)
    path=run/'records.jsonl';original_sha=file_sha(path)
    rows=[json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]
    frozen=json.loads((run/'frozen-inputs.json').read_text(encoding='utf8'))
    now=sources();changed=[p for p,h in frozen['sources'].items() if now.get(p)!=h]
    allowed={'product/packrag/grounded_validation.py','product/packrag/parent_evidence.py'}
    if not set(changed)<=allowed:raise RuntimeError('Unexpected generation input source change')
    records=[]
    for row in rows:
        if row['profile']=='QUOTES' or not row.get('generated'):continue
        texts=row.get('source_texts') or [v['generator_representation']['text'] for v in row['result']['selected']]
        final=row.get('final_only')
        buffer='</think>'+final if final is not None else ''
        output=validate_grounded(buffer,grounded_units(texts),row['question'],
            truncated=row.get('timings',{}).get('output_truncated',False))
        previous=row.get('output') or row.get('result',{})
        old_citations=previous.get('citations',[])
        records.append(dict(case=row['case'],track=row['track'],profile=row['profile'],
            original_state=row['state'],new_output=asdict(output),state_changed=output.state!=row['state'],
            original_citations=old_citations,source_bindings_extended=list(output.citations)!=old_citations))
    write(out/'revalidation.json',dict(purpose='POST_AUDIT_REVALIDATION_NOT_NEW_MODEL_GENERATION',
        original_records_sha256=original_sha,original_records=len(rows),revalidated=len(records),
        state_changes=sum(r['state_changed'] for r in records),
        source_binding_extensions=sum(r['source_bindings_extended'] for r in records),
        model_generations_repeated_for_revalidation=0,changed_generation_sources=changed,
        current_sources=now,script_sha256=file_sha(Path(__file__)),records=records,
        human_semantic_judgement='PENDING_NOT_AUTOMATED'))
    if assets is not None:
        from product.packrag.embedding import GraniteEncoder
        from product.packrag.packs import VerifiedPack,SessionRegistry
        from product.packrag.retrieval import Query
        from product.packrag.runtime import PackRAG
        from product.packrag.prompt import user_message
        from scripts.m5_host_runtime import host_server
        data=json.loads((dataset/'dataset.json').read_text(encoding='utf8'))
        if file_sha(dataset/'dataset.json')!=frozen['dataset_sha256']:raise RuntimeError('Dataset changed')
        spec=data['packs']['en'];pack_path=dataset/spec['path'];key=(dataset/spec['public_key']).read_bytes()
        if file_sha(pack_path)!=spec['sha256'] or hashlib.sha256(key).hexdigest()!=spec['public_key_sha256']:
            raise RuntimeError('Pack changed')
        case=next(c for c in data['cases'] if c['id']=='EN01')
        encoder=GraniteEncoder(assets/'models/v1.3/granite');native=out/'native-walk';native.mkdir()
        with host_server(assets,native) as backend,VerifiedPack(pack_path,[key],developer_mode=True) as pack:
            registry=SessionRegistry();registry.activate(pack)
            query=Query(case['question'],'2026-10-24')
            result=PackRAG(registry,encoder,backend,GROUNDED).answer(query)
            prompt=backend.last_prompt
            if prompt is None:raise RuntimeError('Actual post-audit runtime never generated')
            message=user_message(query,(pack.identity,),prompt.evidence,
                {c.origin_key:r for c,r in zip(prompt.evidence,prompt.representations,strict=True)},grounded=True)
            digest=hashlib.sha256(message.encode('utf8')).hexdigest()
            old=next(r for r in rows if r['case']=='EN01' and r['track']=='same_evidence' and r['profile']=='GROUNDED')
            quotes={q['source'] for q in result.get('grounded',{}).get('quotes',[])}
            bindings={s['id'] for s in result['sources']}
            record=dict(purpose='ONE_ACTUAL_POST_AUDIT_RUNTIME_AND_SOURCE_BINDING_SMOKE_NOT_SEMANTIC_APPROVAL',
                result=result,final_only=backend.last_final,user_message_sha256=digest,
                same_original_evidence_message=digest==old['user_message_sha256'],all_quotes_bound=quotes<=bindings)
            write(native/'result.json',record)
            if result['state']!='ANSWER_ACCEPTED' or not quotes<=bindings or digest!=old['user_message_sha256']:
                raise RuntimeError('Post-audit actual runtime smoke failed')
    if file_sha(path)!=original_sha:raise RuntimeError('Original records changed')
    print(f'Revalidated {len(records)} existing finals; state changes={sum(r["state_changed"] for r in records)}; original evidence unchanged',flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--dataset',required=True,type=Path)
    p.add_argument('--assets-root',type=Path);a=p.parse_args()
    revalidate(a.run.resolve(),a.out.resolve(),a.dataset.resolve(),a.assets_root.resolve() if a.assets_root else None)


if __name__=='__main__':main()
