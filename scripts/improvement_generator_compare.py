"""Four seen MSA generator controls. Freeze before inference; inspect every final."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import time
from product.packrag.config import file_sha
from product.packrag.output import validate_output
from scripts.comparison_host import comparison_server

CASE_IDS=('F02','F04','F06','F08')


def body(tokens,sampling='vendor'):
    if not 0<len(tokens)<=1536:raise ValueError('Comparison prefill exceeds bound')
    if sampling not in ('vendor','greedy','thinking512','layout'):raise ValueError('Unknown comparison sampling')
    # Official Qwen3.5 non-thinking text recipe. Different from LFM's vendor recipe;
    # this compares declared product candidates, not a model-only causal effect.
    request=dict(prompt=list(tokens),n_predict=1024,stream=False,
        samplers=['penalties','top_k','top_p','temperature'],temperature=1.0,top_p=1.0,top_k=20,
        min_p=0.0,presence_penalty=2.0,frequency_penalty=0.0,repeat_penalty=1.0,
        repeat_last_n=64,seed=0,cache_prompt=False,return_tokens=True)
    if sampling in ('greedy','thinking512','layout'):
        request.update(samplers=['temperature'],temperature=0.0,top_k=0,presence_penalty=0.0)
    if sampling=='thinking512':
        request.update(n_predict=1536,reasoning_budget_tokens=512,reasoning_budget_start_tag='<think>',
            reasoning_budget_end_tags=['</think>'],reasoning_budget_message='',generation_prompt='<think>\n')
    return request


def layout_cases(cases,pack):
    """Only source whitespace changes; complete verified spans remain supplied."""
    from product.packrag.evidence_layout import render_unit_layout,letters
    from product.packrag.evidence_structure import load
    from scripts.answer_quality_msa import messages
    units=load(pack)
    if units is None:raise RuntimeError('Layout contrast requires verified annotations')
    result=[]
    for case in cases:
        sources=[];views=[]
        for source in case['sources']:
            canonical=pack.by_id[source['chunk_id']]
            if canonical['canonical_text']!=source['text'] or canonical['text_sha256']!=source['text_sha256']:
                raise RuntimeError('Layout source differs from frozen canonical input')
            view=render_unit_layout(source['text'],[u for u in units.values() if u.chunk_id==source['chunk_id']])
            sources.append(dict(source,text=view.text))
            views.append(dict(source=source['id'],chunk_id=source['chunk_id'],canonical_sha256=view.canonical_sha256,
                rendered_sha256=view.rendered_sha256,spans=view.spans,applied=view.applied))
        user,evidence=messages(case['question'],sources)
        if letters(user)!=letters(case['user_message']):raise RuntimeError('Layout altered non-whitespace input')
        result.append(dict(case,user_message=user,evidence_text=evidence,generator_sources=sources,source_views=views))
    return result


def final_record(response,thinking=False,closing_token=None):
    text=response.get('content','');tokens=response.get('tokens',[])
    truncated=bool(response.get('truncated')) or response.get('stop_type')=='limit'
    if not isinstance(text,str) or not isinstance(tokens,list) or len(tokens)>(1536 if thinking else 1024):
        raise RuntimeError('Invalid comparison emission')
    if response.get('stop_type') not in ('eos','limit'):raise RuntimeError('Unknown native stop')
    partition=0
    if thinking:
        partition=tokens.index(closing_token)+1 if closing_token in tokens else None
        if partition is not None and partition>516:raise RuntimeError('Native thinking budget not applied')
        final=text.split('</think>',1)[1].strip() if text.count('</think>')==1 else None
    else:final=text.strip()
    malformed=final is None or any(tag in final for tag in ('<think>','</think>','<|'))
    return dict(final_only=None if malformed else final,truncated=truncated,reasoning_partition=partition,
        control_markers_in_output=malformed,raw_output_sha256=hashlib.sha256(text.encode('utf8')).hexdigest(),
        emitted_tokens=len(tokens),stop_type=response['stop_type'],native_timings=response.get('timings',{}))


def run(assets,output,sampling='vendor'):
    root=Path(__file__).resolve().parents[1]
    base=root/'artifacts/improvements/generator-comparison-2026-10-27-0001'
    source=base/'model-source.json'
    ledger=base/'native-calls.jsonl'
    prior_count=len(ledger.read_text(encoding='utf8').splitlines()) if ledger.exists() else 0
    expected_prior={'vendor':0,'greedy':4,'thinking512':8,'layout':10}[sampling]
    allocation=2 if sampling in ('thinking512','layout') else 4
    if prior_count!=expected_prior:raise RuntimeError('Unexpected prior comparison calls; no automatic retry')
    if not (base/'download-result.json').exists():raise RuntimeError('Verified model download is not complete')
    prior=root/'artifacts/answer-quality/msa-budget-0002'
    freeze=json.loads((prior/'frozen.json').read_text(encoding='utf8'))
    if file_sha(prior/'cases.json')!=freeze['cases_sha256']:raise RuntimeError('Baseline inputs changed')
    cases=json.loads((prior/'cases.json').read_text(encoding='utf8'))
    case_ids=('F02','F08') if sampling in ('thinking512','layout') else CASE_IDS
    cases=[next(c for c in cases if c['id']==name) for name in case_ids]
    layout_inputs=root/'artifacts/answer-quality/inputs-0003'
    if sampling=='layout':
        from product.packrag.packs import VerifiedPack
        with VerifiedPack(layout_inputs/'annotated.kpack',[(layout_inputs/'public-key.raw').read_bytes()],developer_mode=True) as pack:
            cases=layout_cases(cases,pack)
    baseline=[json.loads(line) for line in (prior/'records.jsonl').read_text(encoding='utf8').splitlines()]
    baseline=[next(c for c in baseline if c['case']==name and c['reasoning_cap']==1024) for name in case_ids]
    output.mkdir(parents=True,exist_ok=False)
    protected={}
    paths=[root/'scripts/comparison_host.py',Path(__file__),source,prior/'cases.json',prior/'records.jsonl',
        base/'official-base-source.json',root/'product/config/m5-host-native-runtime.json',
        root/'product/tests/fixtures/generator-fresh-msa-2026-10-27.json']
    paths+=list((base/'official-base-files').glob('*'))+list((root/'product/packrag').rglob('*.py'))
    if sampling=='layout':paths+=[layout_inputs/'annotated.kpack',layout_inputs/'public-key.raw',root/'scripts/answer_quality_msa.py']
    for p in paths:
        relative=p.relative_to(root);target=output/'source-capsule'/relative
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);protected[relative.as_posix()]=file_sha(p)
    records=[]
    with comparison_server(root,assets,output,source,thinking=sampling=='thinking512') as (backend,identity):
        closing=None
        if sampling=='thinking512':
            ids=backend.request('/tokenize',dict(content='</think>',add_special=False,parse_special=True))['tokens']
            if len(ids)!=1:raise RuntimeError('Thinking delimiter tokenization changed')
            closing=ids[0]
        prepared=[]
        for case in cases:
            prompt,tokens=backend.render(freeze['system'],case['user_message'])
            request=body(tokens,sampling)
            if sampling=='greedy':
                previous=json.loads((base/'pilot-0001/frozen.json').read_text(encoding='utf8'))
                original=next(p for p in previous['prepared'] if p['case']['id']==case['id'])
                if tokens!=original['tokens']:raise RuntimeError('Sampler contrast changed prompt token IDs')
            if sampling=='thinking512':
                previous=json.loads((base/'pilot-greedy-0001/frozen.json').read_text(encoding='utf8'))
                original=next(p for p in previous['prepared'] if p['case']['id']==case['id'])
                split='<|im_start|>assistant\n'
                if prompt.rsplit(split,1)[0]!=original['prompt'].rsplit(split,1)[0]:
                    raise RuntimeError('Thinking contrast changed question/source messages')
            if sampling=='layout':
                from product.packrag.evidence_layout import letters
                previous=json.loads((base/'pilot-greedy-0001/frozen.json').read_text(encoding='utf8'))
                original=next(p for p in previous['prepared'] if p['case']['id']==case['id'])
                if letters(prompt)!=letters(original['prompt']):raise RuntimeError('Layout contrast changed prompt words')
                if request!={**original['request_settings'],'prompt':tokens}:
                    raise RuntimeError('Layout contrast changed generation settings')
            prepared.append(dict(case=case,prompt=prompt,tokens=tokens,request_settings={k:v for k,v in request.items() if k!='prompt'}))
        (output/'frozen.json').write_text(json.dumps(dict(model=identity,prepared=prepared,protected=protected,
            thinking=sampling=='thinking512',total_generated_cap=1536 if sampling=='thinking512' else 1024,
            reasoning_budget=512 if sampling=='thinking512' else 0,context=3072,maximum_pilot_calls=allocation,sampling_mode=sampling,
            comparison_scope='Seen generator-only development cases, exact supplied evidence. No retrieval or product promotion.',
            baseline='Same LFM frozen questions/evidence; differences in model/template/sampling/thinking are explicitly recorded'),
            ensure_ascii=False,indent=2),encoding='utf8')
        for prepared_case in prepared:
            if any(file_sha(root/name)!=digest for name,digest in protected.items()):raise RuntimeError('Frozen source changed')
            case=prepared_case['case']
            prior_calls=len(ledger.read_text(encoding='utf8').splitlines()) if ledger.exists() else 0
            if prior_calls>=expected_prior+allocation:raise RuntimeError('Comparison allocation reached')
            request=body(prepared_case['tokens'],sampling)
            with ledger.open('a',encoding='utf8') as stream:
                stream.write(json.dumps(dict(index=prior_calls+1,case=case['id'],sampling_mode=sampling,run=output.relative_to(root).as_posix(),started_unix=time.time()))+'\n')
            started=time.perf_counter();response=backend.request('/completion',request);parsed=final_record(response,sampling=='thinking512',closing)
            settings=response.get('generation_settings',{})
            actual={k:settings.get(k) for k in ('samplers','temperature','top_p','top_k','presence_penalty','repeat_penalty','seed')}
            for key in actual:
                if isinstance(request[key],(float,int)):
                    if not isinstance(actual[key],(float,int)) or abs(actual[key]-request[key])>1e-5:raise RuntimeError('Native sampling mismatch: '+key)
                elif actual[key]!=request[key]:raise RuntimeError('Native sampling mismatch: '+key)
            check=validate_output('</think>'+(parsed['final_only'] or ''),{s['id'] for s in case['sources']},truncated=parsed['truncated'])
            row=dict(case=case['id'],question=case['question'],sources=case['sources'],**parsed,
                prefill_tokens=len(prepared_case['tokens']),host_wall_ms=(time.perf_counter()-started)*1000,
                actual_sampling=actual,projected_structural_state=check.state,projected_rejection=check.reason,
                automatic_semantic_acceptance=False,reasoning_tokens=parsed['reasoning_partition'])
            if sampling=='layout':row.update(generator_sources=case['generator_sources'],source_views=case['source_views'])
            records.append(row)
            with (output/'records.jsonl').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(case['id'],row['stop_type'],row['emitted_tokens'],'tokens',check.state,flush=True)
    lines=['# Qwen3.5-2B comparison: exact answers','',
        f'Seen MSA cases. Same complete sources as LFM; sampling={sampling}. No semantic promotion.','']
    for case,new,old in zip(cases,records,baseline,strict=True):
        lines+=['## '+case['id'],'',case['question'],'','### LFM saved greedy baseline','',old['final_only'] or '[No final]',
            '','### Qwen3.5-2B final','',new['final_only'] or '[No usable final]',
            '',f'Native stop: {new["stop_type"]}; output tokens: {new["emitted_tokens"]}; structural check: {new["projected_structural_state"]}.',
            '','### Exact supplied evidence','']
        for s in case.get('generator_sources',case['sources']):lines+=['['+s['id']+'] article '+str(s['article']),'',s['text'],'']
    (output/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    (output/'summary.json').write_text(json.dumps(dict(native_calls=len(records),semantic_review='PENDING',
        product_model_unchanged=True,phone_performance_measured=False,thinking=sampling=='thinking512',
        all_eos=all(r['stop_type']=='eos' for r in records)),indent=2),encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--sampling',choices=['vendor','greedy','thinking512','layout'],default='vendor')
    a=p.parse_args();run(a.assets_root.resolve(),a.out.resolve(),a.sampling)
