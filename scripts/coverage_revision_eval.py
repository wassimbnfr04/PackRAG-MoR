"""Approved v2 contrast: actual retrieval/tokenizer, no native completions."""
import json
from pathlib import Path
import shutil
import tempfile

from product.packrag.admission import AdmissionProfile,COVERAGE_PROFILES
from product.packrag.config import RuntimeContractError,file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.plain_policy import PLAIN_FR_V2
from product.packrag.retrieval import Query
from product.packrag.runtime import PackRAG
from scripts.coverage_metrics import measure,aggregate
from scripts.coverage_context_eval import CountEncoder,source_id
from scripts.m5_host_runtime import host_server

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/improvements/coverage-context-v2-2026-10-29-0001'
BASE=ROOT/'artifacts/improvements/retrieval-scope-2026-10-28-0002'
PRIOR=ROOT/'artifacts/improvements/coverage-context-2026-10-29-0001'
PROFILES=(AdmissionProfile.DEVELOPMENT_FOCUSED,AdmissionProfile.DEVELOPMENT_COVERAGE,AdmissionProfile.DEVELOPMENT_COVERAGE_V2)
PACKS={
    'fr':ROOT/'artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack/development-only.kpack',
    'repair':ROOT/'artifacts/v1.3/m4/repair-skills-prepared-0001/repair-skills.kpack',
}


def read(path):return json.loads(path.read_text(encoding='utf8'))


def write(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def context_identity(record):
    return dict(sources=[(s['chunk_id'],s['text_sha256'],s['generator_text']) for s in record['actual_prompt_sources']],
        budget=record['runtime_result'].get('token_budget'),selected=record['context_after_budget'],state=record['state'])


def main():
    OUT.mkdir(parents=True,exist_ok=False)
    (OUT/'runtime-temp').mkdir();tempfile.tempdir=str(OUT/'runtime-temp')
    fixture=ROOT/'product/tests/fixtures/coverage-revision-development-2026-10-29.json'
    old=[c for c in read(BASE/'records.json') if c['dataset'] in PACKS]
    fresh=read(fixture)['cases'];cases=old+fresh
    if len(old)!=39 or len(fresh)!=8 or len({c['id'] for c in cases})!=47:raise RuntimeError('SCOPE_CHANGED')
    prior={(r['case'],r['profile']):r for line in (PRIOR/'records.jsonl').read_text(encoding='utf8').splitlines() if (r:=json.loads(line))}
    paths=[Path(__file__),fixture,BASE/'records.json',PRIOR/'records.jsonl',ROOT/'scripts/coverage_metrics.py',
        ROOT/'scripts/coverage_context_eval.py',ROOT/'scripts/m5_host_runtime.py',ROOT/'docs/adr/ADR-029-context-preserving-coverage-revision.md']
    paths+=list((ROOT/'product/packrag').rglob('*.py'))+list((ROOT/'product/config').glob('*.json'))
    paths+=list((ROOT/'product/tests').glob('test_coverage*.py'))
    for path in PACKS.values():paths.extend([path,path.parent/'public-key.raw'])
    protected={}
    for path in paths:
        relative=path.relative_to(ROOT);dest=OUT/'source-capsule'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest);protected[relative.as_posix()]=file_sha(path)
    write('frozen-before-measurement.json',dict(protected=protected,
        cases=[{k:c[k] for k in ('id','dataset','question','required','context','as_of','cohort')} for c in cases],
        profiles=[p.value for p in PROFILES],native_completion_allocation=0,seen_questions=39,new_development_questions=8,
        policy=PLAIN_FR_V2.profile_id,context=3072,prefill_cap=1024,generated_cap=2048,reasoning_cap=1024,
        labels='ASSISTANT_DEVELOPMENT_NOT_INDEPENDENT_OR_HELD_OUT',
        source_review='NO_GENERATED_ANSWERS;MANUAL_CONTEXT_REVIEW_REQUIRED',
        gate='All supported requirements survive final token selection; report negatives/contamination separately. No native completion or further automatic policy repair.'))
    encoder=CountEncoder(GraniteEncoder(ROOT.parent/'models/v1.3/granite'))
    records=[];request_counts={};matched=0
    with host_server(ROOT.parent,OUT,policy=PLAIN_FR_V2) as backend:
        original_request=backend.request
        def tokenizer_only(endpoint,body=None):
            if endpoint not in ('/health','/props','/tokenize','/apply-template'):raise RuntimeError('NATIVE_COMPLETION_FORBIDDEN')
            request_counts[endpoint]=request_counts.get(endpoint,0)+1
            return original_request(endpoint,body)
        backend.request=tokenizer_only
        def inspect_prompt(prompt):
            backend.last_prompt=prompt
            raise RuntimeContractError('RETRIEVAL_ONLY_CONTEXT_READY')
        backend.generate=inspect_prompt
        for dataset,pack_file in PACKS.items():
            key=pack_file.parent/'public-key.raw'
            with VerifiedPack(pack_file,[key.read_bytes()],developer_mode=True) as pack:
                registry=SessionRegistry();registry.activate(pack)
                for case in [c for c in cases if c['dataset']==dataset]:
                    for profile in PROFILES:
                        backend.last_prompt=None;calls=encoder.calls
                        runtime=PackRAG(registry,encoder,backend,PLAIN_FR_V2,admission_profile=profile,allow_development_context=True)
                        result=runtime.answer(Query(case['question'],case['as_of'],'MA' if dataset=='fr' else None))
                        diag=result.get('development_context',{})
                        ranked=[source_id(pack.by_id[r['chunk_id']],dataset) for r in diag.get('retrieval_pool',[])]
                        context_keys=diag.get('selection_order',[])
                        if profile not in COVERAGE_PROFILES:
                            keys=set(diag.get('roots',[])+diag.get('required_companions',[]))
                            context_keys=[r['origin'] for r in diag.get('retrieval_pool',[]) if r['origin'] in keys]
                        before=[source_id(pack.by_id[k.rsplit('#',1)[1]],dataset) for k in context_keys]
                        after=[source_id(pack.by_id[r['chunk_id']],dataset) for r in result.get('selected',[])]
                        sources=[]
                        if backend.last_prompt:
                            sources=[dict(id=f'S{i}',chunk_id=e.chunk['chunk_id'],text_sha256=e.chunk['text_sha256'],
                                canonical_text=e.chunk['canonical_text'],generator_text=r.text)
                                for i,(e,r) in enumerate(zip(backend.last_prompt.evidence,backend.last_prompt.representations,strict=True),1)]
                        row=dict(case=case['id'],dataset=dataset,cohort=case['cohort'],question=case['question'],required=case['required'],
                            context_labels=case['context'],profile=profile.value,state=result['state'],encoder_calls=encoder.calls-calls,
                            native_completions=0,actual_prompt_sources=sources,runtime_result=result,
                            context_before_budget=before,context_after_budget=after,
                            metrics_before_budget=measure(ranked,case['required'],context=case['context'],selected=before),
                            metrics_after_budget=measure(ranked,case['required'],context=case['context'],selected=after))
                        previous=prior.get((case['id'],profile.value))
                        if previous:
                            if context_identity(row)!=context_identity(previous):raise RuntimeError('HISTORICAL_CONTEXT_OR_BUDGET_CHANGED:'+case['id']+':'+profile.value)
                            matched+=1;row['historical_context_and_budget_match']=True
                        records.append(row)
                        with (OUT/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                        print(case['id'],profile.value,result['state'],'complete',row['metrics_after_budget']['selected_all_required'],flush=True)
    if len(records)!=141 or matched!=78:raise RuntimeError('MEASUREMENT_OR_REPRODUCTION_COUNT_CHANGED')
    if any(file_sha(ROOT/name)!=sha for name,sha in protected.items()):raise RuntimeError('FROZEN_INPUT_CHANGED')
    groups={}
    for dataset in PACKS:
        for cohort in ('seen-regression','new-revision-development'):
            for profile in PROFILES:
                subset=[r for r in records if r['dataset']==dataset and r['profile']==profile.value and
                    (r['cohort']=='new-revision-development')==(cohort=='new-revision-development')]
                groups[dataset+'/'+cohort+'/'+profile.value]=dict(before_budget=aggregate([r['metrics_before_budget'] for r in subset]),
                    after_budget=aggregate([r['metrics_after_budget'] for r in subset]))
    candidate=[r for r in records if r['profile']==AdmissionProfile.DEVELOPMENT_COVERAGE_V2.value]
    omissions=[r['case'] for r in candidate if r['required'] and r['metrics_after_budget']['selected_all_required'] is not True]
    write('summary.json',dict(status='CONTEXT_GATE_FAILED' if omissions else 'CONTEXT_GATE_PASSED_DEVELOPMENT_ONLY',
        actual_native_completions=0,questions=47,actual_context_runs=141,historical_context_and_budget_matches=matched,
        groups=groups,candidate_supported_omissions=omissions,requests=request_counts,
        candidate_encoder_calls=sum(r['encoder_calls'] for r in candidate),max_encoder_calls_per_question=max(r['encoder_calls'] for r in candidate),
        source_hashes_unchanged=True,answer_generation_still_disabled=True,android_changed=False,
        next='REPORT_AND_CONSULT_BEFORE_ANY_FURTHER_POLICY_CHANGE',
        limits=['Small assistant-labeled development cases; not independent general accuracy.',
            'No generated answers, hallucination judgments or phone performance.','Positive source coverage does not qualify admission or generator correctness.']))
    print('COMPLETE; native completions0; v2 omissions',omissions,'; historical contexts matched',matched,flush=True)


if __name__=='__main__':main()
