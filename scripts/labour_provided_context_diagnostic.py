"""Source-provided diagnostic ONLY; does not pass/bypass production admission.

No PackRAG.answer call, no fake calibrated metadata and no relevance flag override.
All main-pilot NO_RELEVANT_EVIDENCE cases get their pre-frozen required sources.
This distinguishes failed admission from model behavior given actual article text.
"""
import argparse
from dataclasses import asdict,replace
import hashlib,json
from pathlib import Path
from types import SimpleNamespace
from product.packrag.config import file_sha
from product.packrag.evidence import freeze_candidate
from product.packrag.generation_policy import QUOTES,quote_units,matches_quote_units
from product.packrag.grounded_policy import GROUNDED,grounded_units,system_for_evidence
from product.packrag.grounded_validation import validate_grounded
from product.packrag.output import validate_output
from product.packrag.packs import VerifiedPack
from product.packrag.prompt import SYSTEM,user_message,evidence_block
from product.packrag.retrieval import Candidate,Query
from scripts.labour_code_host_pilot import check
from scripts.m5_host_runtime import host_server
from scripts.m5_grounded_eval import set_policy


def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def run(dataset,main_run,plan,out,assets):
    d=check(dataset);plan_data=json.loads(plan.read_text(encoding='utf8'))
    if plan_data['source_dataset_sha256']!=file_sha(dataset/'dataset.json'):raise RuntimeError('Diagnostic dataset mismatch')
    original=main_run/'records.jsonl';original_sha=file_sha(original)
    records=[json.loads(l) for l in original.read_text(encoding='utf8').splitlines()]
    blocked={r['case'] for r in records if r['track']=='same_evidence' and r['profile']=='GROUNDED' and r['state']=='NO_RELEVANT_EVIDENCE'}
    cases={case['id'] for case in d['cases'] if case['id'] in blocked and case['required_units']}
    unsupported=blocked-cases
    out.mkdir(parents=True,exist_ok=False)
    write(out/'frozen-inputs.json',dict(main_records_sha256=original_sha,plan_sha256=file_sha(plan),
        dataset_sha256=file_sha(dataset/'dataset.json'),script_sha256=file_sha(Path(__file__)),case_ids=sorted(cases),
        unsupported_no_source_cases_not_diagnosed=sorted(unsupported),
        purpose='PROVIDED_REFERENCE_CONTEXT_DIAGNOSTIC_NOT_PRODUCTION_ADMISSION_OR_END_TO_END_RETRIEVAL'))
    rows=[]
    with host_server(assets,out) as backend,VerifiedPack(dataset/d['pack_path'],[(dataset/d['public_key']).read_bytes()],developer_mode=True) as pack:
        by_logical={name:pack.by_id[identifier] for identifier,name in d['logical_by_chunk'].items()}
        with (out/'records.jsonl').open('x',encoding='utf8') as stream:
            for case in d['cases']:
                if case['id'] not in cases:continue
                if not case['required_units']:raise RuntimeError('No independently frozen supplied article')
                evidence=tuple(freeze_candidate(Candidate(pack,by_logical[name],False,None,None,0.0,0.0),preferred_language='ar') for name in case['required_units'])
                assert all(not c.relevant for c in evidence)  # No invented production relevance approval.
                texts=[c.rendering.text for c in evidence]
                q=Query(case['question'],'2021-02-09','MA',False)
                message=user_message(q,(pack.identity,),evidence,grounded=True)
                for name,policy in [('QUOTES',QUOTES),('GROUNDED',GROUNDED)]:
                    set_policy(backend,policy)
                    tokens=backend.render_tokens(system_for_evidence(policy,SYSTEM,evidence),message)
                    evidence_tokens=len(backend.tokenize(evidence_block(evidence,grounded=True),add_special=False))
                    if len(tokens)>1536 or evidence_tokens>1200:raise RuntimeError('Provided-context diagnostic over existing caps')
                    prompt=SimpleNamespace(tokens=tuple(tokens),max_new_tokens=min(1536,3072-len(tokens)),
                        generation_policy=policy,representations=tuple(c.rendering for c in evidence))
                    emitted=backend.generate(prompt)
                    if name=='QUOTES':
                        output=validate_output(emitted.buffer,{f'S{i}' for i in range(1,len(texts)+1)},truncated=emitted.truncated)
                        if output.state=='ANSWER_ACCEPTED' and not matches_quote_units(output.text,quote_units(texts)):
                            output=replace(output,state='OUTPUT_REJECTED',text=None,citations=(),reason='quote_not_from_selected_evidence')
                    else:output=validate_grounded(emitted.buffer,grounded_units(texts),q.raw,truncated=emitted.truncated)
                    record=dict(case=case['id'],question=q.raw,profile=name,track='provided_reference_context',
                        production_admission_passed=False,manually_supplied_units=case['required_units'],
                        state=output.state,reason=output.reason,output=asdict(output),source_texts=texts,
                        user_message_sha256=hashlib.sha256(message.encode()).hexdigest(),final_only=backend.last_final,
                        timings=emitted.timings,prefill_tokens=len(tokens),evidence_tokens=evidence_tokens,
                        generator=backend.metadata.copy(),human_legal_review='PENDING')
                    rows.append(record);stream.write(json.dumps(record,ensure_ascii=False)+'\n');stream.flush()
                    print(case['id'],name,output.state,flush=True)
    check(dataset)
    if file_sha(original)!=original_sha:raise RuntimeError('Original pilot changed')
    write(out/'summary.json',dict(purpose='SUPPLIED_ARTICLE_DIAGNOSTIC_ONLY',cases=sorted(cases),generations=len(rows),
        production_gate_pass_claimed=False,unsupported_no_source_cases_not_diagnosed=sorted(unsupported),
        original_main_unchanged=True,independent_review='PENDING'))


def main():
    p=argparse.ArgumentParser()
    for key in ('dataset','main-run','plan','out','assets-root'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();run(a.dataset.resolve(),a.main_run.resolve(),a.plan.resolve(),a.out.resolve(),a.assets_root.resolve())


if __name__=='__main__':main()
