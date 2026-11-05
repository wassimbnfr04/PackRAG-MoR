"""Questions-only evaluation through PackRAG.answer; no evaluator evidence override."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil
from product.packrag.admission import AdmissionProfile
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.plain_policy import PLAIN_FR
from product.packrag.retrieval import Query
from product.packrag.runtime import PackRAG
from scripts.m5_host_runtime import host_server


def run(assets,fixture,output,phase,case_id=None):
    root=Path(__file__).resolve().parents[1];base=root/'artifacts/improvements/french-integrated-2026-10-27-0001'
    ledger=base/'native-calls.jsonl';count=len(ledger.read_text(encoding='utf8').splitlines()) if ledger.exists() else 0
    ids=('FR02',) if phase.startswith('smoke') else ('FR01','FR12','FR14')
    expected={'smoke':0,'pilot':1,'smoke-focused':1,'pilot-focused':2}[phase]
    if phase=='pilot-focused':
        if case_id not in ('FR01','FR12','FR14'):raise ValueError('Focused pilot requires one case at a time for source review')
        ids=(case_id,);expected={'FR01':2,'FR12':3,'FR14':4}[case_id]
    if count!=expected:raise RuntimeError('Unexpected prior native calls; no automatic retry')
    focused=phase.endswith('focused')
    admission=AdmissionProfile.DEVELOPMENT_FOCUSED if focused else AdmissionProfile.DEVELOPMENT_RANKED
    if phase.startswith('pilot'):
        review='smoke-focused-review-0001.json' if focused else 'smoke-review-0001.json'
        smoke='smoke-focused-0001' if focused else 'smoke-0001'
        if phase=='pilot-focused' and case_id in ('FR12','FR14'):
            previous={'FR12':'FR01','FR14':'FR12'}[case_id]
            review=f'pilot-focused-{previous}-review-0001.json';smoke=f'pilot-focused-{previous}-0001'
        approval=json.loads((base/review).read_text(encoding='utf8'))
        continuing=approval['decision']=='CONTINUE_DEVELOPMENT_NONMATERIAL_ISSUE' and approval.get('materially_wrong_accepted_answer') is False
        if (approval['decision']!='PASS_DEVELOPMENT_SOURCE_REVIEW' and not continuing) or approval['record_sha256']!=file_sha(base/smoke/'records.jsonl'):
            raise RuntimeError('Source-based smoke review has not passed')
    case_file=root/'product/tests/fixtures/french-natural-development-2026-10-27.json'
    cases=json.loads(case_file.read_text(encoding='utf8'))['cases']
    cases=[next(c for c in cases if c['id']==key) for key in ids]
    output.mkdir(parents=True,exist_ok=False)
    paths=list((root/'product/packrag').rglob('*.py'))+list((root/'product/config').glob('*.json'))
    paths+=[Path(__file__),root/'scripts/m5_host_runtime.py',case_file,fixture/'source-manifest.json',
        fixture/'pack/development-only.kpack',fixture/'pack/public-key.raw']
    protected={}
    for path in paths:
        name=path.relative_to(root);target=output/'source-capsule'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target);protected[name.as_posix()]=file_sha(path)
    def write(name,value):(output/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    write('frozen-before-inference.json',dict(protected=protected,cases=cases,maximum_native_calls=len(ids),
        pipeline='question -> PackRAG.answer -> actual Granite -> actual retrieve -> development admission -> atomic selection -> LFM -> reasoning removal -> output/quantity checks',
        evaluator_context_override=False,expected_articles_not_passed_to_runtime=True,
        admission_profile=admission.value,generation_profile=PLAIN_FR.profile_id,
        context=3072,prefill_cap=1024,generated_cap=2048,reasoning_cap=1024,
        status='EXPERIMENTAL_HOST_NOT_ANDROID_OR_INDEPENDENT_LEGAL_ACCEPTANCE'))
    encoder=GraniteEncoder(assets/'models/v1.3/granite');records=[];attempted=[]
    with host_server(assets,output,policy=PLAIN_FR) as backend,VerifiedPack(fixture/'pack/development-only.kpack',
            [(fixture/'pack/public-key.raw').read_bytes()],developer_mode=True) as pack:
        registry=SessionRegistry();registry.activate(pack)
        pipeline=PackRAG(registry,encoder,backend,PLAIN_FR,admission_profile=admission,allow_development_context=True)
        original_generate=backend.generate;active_case=None
        def recorded_generate(prompt):
            prior=len(ledger.read_text(encoding='utf8').splitlines()) if ledger.exists() else 0
            if prior>=count+len(ids):raise RuntimeError('Native allocation exhausted')
            attempted.append(active_case)
            with ledger.open('a',encoding='utf8') as stream:stream.write(json.dumps(dict(index=prior+1,case=active_case,
                run=output.relative_to(root).as_posix(),started_utc=datetime.now(timezone.utc).isoformat(),
                source='PackRAG-selected prompt, unchanged'))+'\n')
            return original_generate(prompt)
        backend.generate=recorded_generate
        for case in cases:
            if any(file_sha(root/name)!=digest for name,digest in protected.items()):raise RuntimeError('Frozen code/input changed')
            active_case=case['id'];backend.last_prompt=None;backend.last_final=None
            # The evaluator supplies only the question and fixed document-test
            # scope. It cannot give the retriever article IDs, vectors or text.
            result=pipeline.answer(Query(case['question'],'2011-10-26','MA'))
            generation=result.get('timings',{}).get('generation',{})
            final=backend.last_final
            malformed=final is not None and any(tag in final for tag in ('<think>','</think>','<|'))
            incomplete=bool(generation.get('output_truncated'))
            final_only=None if malformed or incomplete else final
            selected=[]
            if backend.last_prompt:
                selected=[dict(id=f'S{i}',chunk_id=e.chunk['chunk_id'],article=e.chunk['article'],canonical_text=e.chunk['canonical_text'],
                    canonical_sha256=e.chunk['text_sha256'],generator_text=r.text,generator_sha256=r.text_sha256,
                    parent_scope=e.parent_scope) for i,(e,r) in enumerate(zip(backend.last_prompt.evidence,backend.last_prompt.representations,strict=True),1)]
            row=dict(case=case['id'],question=case['question'],runtime_result=result,actual_selected_evidence=selected,
                final_only=final_only,unusable_final_sha256=hashlib.sha256((final or '').encode('utf8')).hexdigest() if malformed or incomplete else None,
                evaluator_context_override=False,semantic_review='PENDING_SOURCE_REVIEW',
                actual_generation_calls=attempted.count(case['id']))
            records.append(row)
            with (output/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(case['id'],result['state'],'calls',row['actual_generation_calls'],'tokens',generation.get('emitted_token_count'),flush=True)
            if not row['actual_generation_calls']:break
    lines=['# Integrated French answers: actual retrieved evidence','',
        'Questions entered PackRAG.answer. No evaluator-supplied passages, vectors or source IDs. Contract acceptance is not semantic approval.','']
    for row in records:
        lines+=['## '+row['case'],'',row['question'],'','### Actual completed final','',row['final_only'] or '[No usable completed final]',
            '',f'Runtime state: {row["runtime_result"]["state"]}; semantic review pending.','',
            '### Actual sources selected by PackRAG','']
        for source in row['actual_selected_evidence']:lines+=['['+source['id']+'] article '+source['article'],'',source['canonical_text'],'']
    (output/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    write('summary.json',dict(native_calls=len(attempted),cases=len(records),evaluator_context_override=False,
        semantic_review='PENDING_SOURCE_REVIEW',app_model_unchanged=True,phone_performance_measured=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--fixture',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--phase',choices=('smoke','pilot','smoke-focused','pilot-focused'),required=True)
    p.add_argument('--case',choices=('FR01','FR12','FR14'))
    a=p.parse_args();run(a.assets_root.resolve(),a.fixture.resolve(),a.out.resolve(),a.phase,a.case)
