"""Actual host retrieval + pinned native tokenizer. Native completions forbidden."""
import json
from pathlib import Path
import shutil
import tempfile

from product.packrag.admission import AdmissionProfile
from product.packrag.config import RuntimeContractError,file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.plain_policy import PLAIN_FR_V2
from product.packrag.retrieval import Query
from product.packrag.runtime import PackRAG
from scripts.coverage_metrics import measure,aggregate
from scripts.m5_host_runtime import host_server

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/improvements/coverage-context-2026-10-29-0001'
BASE=ROOT/'artifacts/improvements/retrieval-scope-2026-10-28-0002'


def write(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def source_id(row,dataset):
    return row['article'] if dataset=='fr' else row['source_id']


class CountEncoder:
    def __init__(self,encoder):self.encoder=encoder;self.calls=0
    def encode(self,text):
        self.calls+=1
        return self.encoder.encode(text)


def main():
    OUT.mkdir(parents=True,exist_ok=False)
    (OUT/'runtime-temp').mkdir();tempfile.tempdir=str(OUT/'runtime-temp')
    cases=json.loads((BASE/'records.json').read_text(encoding='utf8'))
    scope=[c for c in cases if c['dataset'] in ('fr','repair')]
    protected={}
    files=[Path(__file__),ROOT/'scripts/coverage_metrics.py',BASE/'records.json',ROOT/'docs/adr/ADR-028-bounded-host-evidence-coverage.md']
    for base,filename in [('artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack','development-only.kpack'),
                          ('artifacts/v1.3/m4/repair-skills-prepared-0001','repair-skills.kpack')]:
        files.extend([ROOT/base/filename,ROOT/base/'public-key.raw'])
    files+=list((ROOT/'product/packrag').rglob('*.py'))+list((ROOT/'product/config').glob('*.json'))
    for path in files:
        relative=path.relative_to(ROOT);dest=OUT/'source-capsule'/relative
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest);protected[relative.as_posix()]=file_sha(path)
    write('frozen-before-measurement.json',dict(protected=protected,cases=[{k:c[k] for k in ('id','dataset','question','required','context','as_of','cohort')} for c in scope],
        native_completion_allocation=0,question_count=len(scope),historical_metric_question_count=len(cases),
        profiles=['development-focused-context-v2','development-ranked-context-v1','development-coverage-context-v1'],
        policy=PLAIN_FR_V2.profile_id,prefill_cap=1024,context=3072,generated_cap=2048,reasoning_cap=1024,
        manual_source_review='NO_NEW_GENERATED_ANSWERS',label_provenance='SEEN_DEVELOPMENT_NOT_INDEPENDENT_GOLD',
        gate='Every supported development compound must retain all labeled required evidence after actual token selection. No inference on failure.'))
    baseline=[dict(id=c['id'],dataset=c['dataset'],cohort=c['cohort'],metrics=measure([v['id'] for v in c['candidates']],c['required'],context=c['context'])) for c in cases]
    write('historical-recall4.json',baseline)
    encoder=CountEncoder(GraniteEncoder(ROOT.parent/'models/v1.3/granite'))
    records=[];request_counts={};context_ready_calls=0
    with host_server(ROOT.parent,OUT,policy=PLAIN_FR_V2) as backend:
        original_request=backend.request
        def tokenizer_only(endpoint,body=None):
            if endpoint not in ('/health','/props','/tokenize','/apply-template'):
                raise RuntimeError('NATIVE_COMPLETION_FORBIDDEN')
            request_counts[endpoint]=request_counts.get(endpoint,0)+1
            return original_request(endpoint,body)
        backend.request=tokenizer_only
        def inspect_prompt(prompt):
            nonlocal context_ready_calls
            backend.last_prompt=prompt;context_ready_calls+=1
            raise RuntimeContractError('RETRIEVAL_ONLY_CONTEXT_READY')
        backend.generate=inspect_prompt
        for dataset in ('fr','repair'):
            if dataset=='fr':
                base=ROOT/'artifacts/improvements/french-source-2026-10-27-0001/local-0002/pack'
                pack_file,key_file=base/'development-only.kpack',base/'public-key.raw'
            else:
                base=ROOT/'artifacts/v1.3/m4/repair-skills-prepared-0001'
                pack_file,key_file=base/'repair-skills.kpack',base/'public-key.raw'
            with VerifiedPack(pack_file,[key_file.read_bytes()],developer_mode=True) as pack:
                registry=SessionRegistry();registry.activate(pack)
                for case in [c for c in scope if c['dataset']==dataset]:
                    for profile in (AdmissionProfile.DEVELOPMENT_FOCUSED,AdmissionProfile.DEVELOPMENT_RANKED,AdmissionProfile.DEVELOPMENT_COVERAGE):
                        backend.last_prompt=None;before_calls=encoder.calls
                        runtime=PackRAG(registry,encoder,backend,PLAIN_FR_V2,admission_profile=profile,allow_development_context=True)
                        result=runtime.answer(Query(case['question'],case['as_of'],'MA' if dataset=='fr' else None))
                        diag=result.get('development_context',{})
                        ranked=[source_id(pack.by_id[r['chunk_id']],dataset) for r in diag.get('retrieval_pool',[])]
                        context_keys=diag.get('selection_order') or []
                        if profile is not AdmissionProfile.DEVELOPMENT_COVERAGE:
                            selected_keys=set(diag.get('roots',[])+diag.get('required_companions',[]))
                            context_keys=[r['origin'] for r in diag.get('retrieval_pool',[]) if r['origin'] in selected_keys]
                        pre=[source_id(pack.by_id[key.rsplit('#',1)[1]],dataset) for key in context_keys]
                        final=[source_id(pack.by_id[r['chunk_id']],dataset) for r in result.get('selected',[])]
                        selected_sources=[]
                        if backend.last_prompt:
                            selected_sources=[dict(id=f'S{i}',chunk_id=e.chunk['chunk_id'],text_sha256=e.chunk['text_sha256'],canonical_text=e.chunk['canonical_text'],generator_text=r.text)
                                for i,(e,r) in enumerate(zip(backend.last_prompt.evidence,backend.last_prompt.representations,strict=True),1)]
                        row=dict(case=case['id'],dataset=dataset,cohort=case['cohort'],question=case['question'],required=case['required'],
                            profile=profile.value,encoder_calls=encoder.calls-before_calls,native_completions=0,
                            state=result['state'],metrics_before_budget=measure(ranked,case['required'],context=case['context'],selected=pre),
                            metrics_after_budget=measure(ranked,case['required'],context=case['context'],selected=final),
                            context_before_budget=pre,context_after_budget=final,actual_prompt_sources=selected_sources,runtime_result=result)
                        records.append(row)
                        with (OUT/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                        print(case['id'],profile.value,result['state'],'coverage',row['metrics_after_budget']['selected_all_required'],flush=True)
    if len(records)!=117:raise RuntimeError('MEASUREMENT_SCOPE_CHANGED')
    if any(file_sha(ROOT/name)!=sha for name,sha in protected.items()):raise RuntimeError('FROZEN_SOURCE_CHANGED')
    groups={}
    for dataset in ('fr','repair'):
        for profile in (AdmissionProfile.DEVELOPMENT_FOCUSED,AdmissionProfile.DEVELOPMENT_RANKED,AdmissionProfile.DEVELOPMENT_COVERAGE):
            subset=[r for r in records if r['dataset']==dataset and r['profile']==profile.value]
            groups[dataset+'/'+profile.value]=dict(before_budget=aggregate([r['metrics_before_budget'] for r in subset]),
                after_budget=aggregate([r['metrics_after_budget'] for r in subset]))
    candidate=[r for r in records if r['profile']==AdmissionProfile.DEVELOPMENT_COVERAGE.value]
    omissions=[r['case'] for r in candidate if r['required'] and r['metrics_after_budget']['selected_all_required'] is not True]
    write('summary.json',dict(status='CONTEXT_GATE_FAILED' if omissions else 'CONTEXT_GATE_PASSED_DEVELOPMENT_ONLY',
        actual_native_completions=0,profiles_times_questions=len(records),questions=39,
        ready_for_completion_but_not_generated=context_ready_calls,requests=request_counts,
        source_hashes_unchanged=True,groups=groups,candidate_supported_omissions=omissions,
        next='STOP_DEPENDENT_GENERATION_AND_DISCUSS_DIAGNOSIS_BEFORE_FIX' if omissions else 'FREEZE_SMALL_GENERATION_STAGE_WITH_MANUAL_REVIEW',
        limits=['Seen development sources/questions, not independent benchmark.','No answers generated; no semantic judgments or phone performance.',
            'Required-source precision differs from topical relevance and answer sufficiency.','MSA is historical Recall@4 only; new profile is French/English mobile retrieval only.']))
    print('COMPLETE; native completions0; candidate omissions',omissions,flush=True)


if __name__=='__main__':main()
