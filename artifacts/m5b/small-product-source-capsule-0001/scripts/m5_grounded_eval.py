"""Frozen synthetic host development evaluation; no human/Android scores inferred."""
import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
import re
import time
from product.packrag.config import PROFILE, LOCK, file_sha, RuntimeContractError
from product.packrag.embedding import GraniteEncoder
from product.packrag.evidence import freeze_context, export
from product.packrag.generation_policy import QUOTES, quote_units, matches_quote_units
from product.packrag.grounded_policy import GROUNDED, GROUNDED_OFF, GROUNDED_CAPPED, grounded_units, system_for_evidence
from product.packrag.grounded_validation import validate_grounded, numeric_tokens
from product.packrag.output import validate_output
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.prompt import SYSTEM, prepare, user_message, evidence_block
from product.packrag.retrieval import Query, retrieve
from product.packrag.runtime import PackRAG
from scripts.m5_host_runtime import host_server
from scripts.m5_synthetic_cases import corpus, cases
from scripts.m5_synthetic_pack import build_pack

ROOT=Path(__file__).resolve().parents[1]
PROFILES={'QUOTES':QUOTES,'GROUNDED':GROUNDED,'GROUNDED_OFF':GROUNDED_OFF,'GROUNDED_256':GROUNDED_CAPPED}
CONTROL_CASES={'EN01','EN07','AR01','AR07'}
INTEGRATED_CASES={'EN01','EN07','EN14','AR01','AR07','AR14'}


def write_json(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def sources():
    paths=list((ROOT/'product/packrag').glob('*.py'))+list((ROOT/'scripts').glob('m5_*.py'))
    paths += [ROOT/'product/config'/name for name in (
        'generation-profile-quotes-v1.json','generation-profile-grounded-answer-v1.json',
        'm5-host-native-runtime.json','toolchain.lock.json','runtime-profile.json')]
    return {p.relative_to(ROOT).as_posix():file_sha(p) for p in sorted(paths)}


def freeze_dataset(directory,assets):
    directory.mkdir(parents=True,exist_ok=False)
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    packs={}
    for language in ('en','ar'):
        rows=corpus(language)
        path,public,ids=build_pack(directory/language,rows,encoder,language=language,
            schema='1.0' if language=='en' else '1.1',name='synthetic-'+language)
        packs[language]=dict(path=path.relative_to(directory).as_posix(),sha256=file_sha(path),
            public_key=(directory/language/'public-key.raw').relative_to(directory).as_posix(),
            public_key_sha256=hashlib.sha256(public).hexdigest(),
            logical_by_chunk=dict(zip(ids,[row['id'] for row in rows],strict=True)),rows=rows)
    data=dict(purpose='SYNTHETIC_DEVELOPMENT_NOT_CALIBRATION_HELD_OUT_OR_HUMAN_REVIEW',
        cases=cases(),packs=packs,generator=LOCK['generator'],embedding=LOCK['embedder']['revision'],
        methods=dict(main='QUOTES and GROUNDED, same actual selected representations and same user-message bytes',
            arabic_quotes='Research decoder comparator only; M4 product cannot load manifest1.1',
            reasoning_controls=sorted(CONTROL_CASES),integrated_cases=sorted(INTEGRATED_CASES),
            human_review='Empty judgement cells; contract checks do not establish semantic support',
            parent_expansion='Only already admitted eligible pool, signed offsets, four-chunk/full-rendered budgets',
            no_alias='Exact aliases usually present; not a large-corpus or no-identifier recall benchmark'))
    write_json(directory/'dataset.json',data)
    write_json(directory/'FROZEN_INPUTS.json',dict(dataset_sha256=file_sha(directory/'dataset.json'),sources=sources()))
    print('Frozen 40 fictional EN/AR development cases and two signed packs before inference',flush=True)


def check_inputs(directory):
    frozen=json.loads((directory/'FROZEN_INPUTS.json').read_text(encoding='utf8'))
    if frozen['dataset_sha256']!=file_sha(directory/'dataset.json') or frozen['sources']!=sources():
        raise RuntimeError('FROZEN_SOURCE_OR_DATASET_CHANGED')
    data=json.loads((directory/'dataset.json').read_text(encoding='utf8'))
    for pack in data['packs'].values():
        if file_sha(directory/pack['path'])!=pack['sha256'] or file_sha(directory/pack['public_key'])!=pack['public_key_sha256']:
            raise RuntimeError('FROZEN_PACK_CHANGED')
    return data


def set_policy(backend,policy):
    backend.generation_policy=policy
    backend.metadata.update(generation_profile_id=policy.profile_id,
        reasoning_budget_tokens=getattr(policy,'reasoning_budget_tokens',None))
    backend.last_final=None;backend.last_prompt=None


def raw_audit(final,texts):
    if final is None:return dict(citations=None,numeric=None)
    prose=final.split('ANSWER:\n',1)[-1].split('\nQUOTES:\n',1)[0]
    supplied={f'S{i}':text for i,text in enumerate(texts,1)}
    ids=re.findall(r'\[(S[^\]\n]*)\]',prose)
    cited=bool(ids) and all(i in supplied for i in ids)
    numeric=None
    if cited:
        numeric=True
        for line in prose.splitlines():
            line_ids=re.findall(r'\[(S[1-9][0-9]*)\]',line)
            plain=re.sub(r'\[S[^\]]*\]','',line)
            # QUOTES numbers like '1.' are formatting, not model factual values.
            plain=re.sub(r'^\d+\.\s*','',plain)
            if not numeric_tokens(plain)<=numeric_tokens('\n'.join(supplied.get(i,'') for i in line_ids)):
                numeric=False
    return dict(citations=cited,numeric=numeric)


def summary(records):
    groups=defaultdict(list)
    for row in records:groups[(row['track'],row['profile'],row['category'])].append(row)
    result=[]
    for (track,profile,category),rows in sorted(groups.items()):
        generated=[r for r in rows if r.get('generated')]
        negative=[r for r in rows if not r['supported']]
        result.append(dict(track=track,profile=profile,category=category,n=len(rows),generated=len(generated),
            states=dict(Counter(r['state'] for r in rows)),
            citation_audit_pass=sum(r.get('audit',{}).get('citations') is True for r in rows),
            numeric_audit_pass=sum(r.get('audit',{}).get('numeric') is True for r in rows),
            numeric_audit_evaluable=sum(r.get('audit',{}).get('numeric') is not None for r in rows),
            negative_n=len(negative),explicit_abstentions_on_negatives=sum(r['state'] in ('INSUFFICIENT_EVIDENCE','NO_RELEVANT_EVIDENCE') for r in negative),
            emitted_tokens=sum(r.get('timings',{}).get('emitted_token_count',0) for r in rows),
            generation_wall_ms=sum(r.get('timings',{}).get('host_generation_wall_ms',0) for r in rows)))
    return result


def run_eval(directory,run,assets):
    data=check_inputs(directory)
    run.mkdir(parents=True,exist_ok=False)
    write_json(run/'frozen-inputs.json',json.loads((directory/'FROZEN_INPUTS.json').read_text(encoding='utf8')))
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    records=[];tokens=[]
    with ExitStack() as stack:
        packs={language:stack.enter_context(VerifiedPack(directory/p['path'],[(directory/p['public_key']).read_bytes()],developer_mode=True)) for language,p in data['packs'].items()}
        backend=stack.enter_context(host_server(assets,run))
        for language,pack in data['packs'].items():
            for row in pack['rows']:
                tokens.append(dict(language=language,id=row['id'],characters=len(row['text']),
                    actual_lfm_tokens=len(backend.tokenize(row['text'],add_special=False))))
        write_json(run/'token-measurements.json',tokens)
        with (run/'records.jsonl').open('x',encoding='utf8') as stream:
            def save(record):
                records.append(record);stream.write(json.dumps(record,ensure_ascii=False)+'\n');stream.flush()
                print(f"{len(records):03} {record['track']} {record['case']} {record['profile']} {record['state']}",flush=True)
            for index,case in enumerate(data['cases']):
                check_inputs(directory)
                pack=packs[case['language']];query=Query(case['question'],'2026-10-24')
                set_policy(backend,GROUNDED)
                vector=encoder.encode(query.normalized);candidates,ambiguous=retrieve((pack,),query,vector)
                logical=data['packs'][case['language']]['logical_by_chunk']
                base=dict(case=case['id'],language=case['language'],category=case['category'],supported=case['supported'],
                    required_units=case['required_units'],question=case['question'],human_faithfulness='UNREVIEWED',
                    retrieved_units=[logical[c.chunk['chunk_id']] for c in candidates])
                try:
                    if ambiguous:raise RuntimeContractError('IDENTIFIER_AMBIGUOUS')
                    prompt=prepare(query,(pack.identity,),candidates,backend,GROUNDED)
                except RuntimeContractError as error:
                    for name in ('QUOTES','GROUNDED'):
                        save(dict(base,track='same_evidence',profile=name,state=str(error),generated=False))
                    continue
                shared_user=user_message(query,(pack.identity,),prompt.evidence,
                    {c.origin_key:r for c,r in zip(prompt.evidence,prompt.representations,strict=True)},grounded=True)
                texts=[r.text for r in prompt.representations]
                common=dict(base,selected_units=[logical[c.chunk['chunk_id']] for c in prompt.evidence],
                    source_texts=texts,parent_decisions=[asdict(v) for v in prompt.parent_evidence],
                    user_message=shared_user,user_message_sha256=hashlib.sha256(shared_user.encode('utf8')).hexdigest())
                order=['QUOTES','GROUNDED'] if index%2==0 else ['GROUNDED','QUOTES']
                if case['id'] in CONTROL_CASES:order+=['GROUNDED_OFF','GROUNDED_256']
                for name in order:
                    policy=PROFILES[name];set_policy(backend,policy)
                    full=backend.render_tokens(system_for_evidence(policy,SYSTEM,prompt.evidence),shared_user)
                    if len(full)>1536:raise RuntimeError('COMPARATOR_PREFILL_OVER_BUDGET')
                    paired=replace(prompt,tokens=tuple(full),prefill_tokens=len(full),generation_policy=policy,
                        max_new_tokens=min(policy.generated,policy.context-len(full)),
                        context=freeze_context(query,(pack.identity,),backend,policy.runtime_profile(PROFILE)))
                    emitted=backend.generate(paired)
                    if name=='QUOTES':
                        output=validate_output(emitted.buffer,{f'S{i}' for i in range(1,len(texts)+1)},truncated=emitted.truncated)
                        if output.state=='ANSWER_ACCEPTED' and not matches_quote_units(output.text,quote_units(texts)):
                            output=replace(output,state='OUTPUT_REJECTED',text=None,citations=(),reason='quote_not_from_selected_evidence')
                    else:output=validate_grounded(emitted.buffer,grounded_units(texts),query.raw,truncated=emitted.truncated)
                    save(dict(common,track='reasoning_control' if name in ('GROUNDED_OFF','GROUNDED_256') else 'same_evidence',
                        profile=name,generated=True,state=output.state,output=asdict(output),final_only=backend.last_final,
                        audit=raw_audit(backend.last_final,texts),timings=emitted.timings,prefill_tokens=len(full),
                        evidence_tokens=prompt.evidence_tokens,max_new_tokens=paired.max_new_tokens,
                        generator=backend.metadata.copy(),runtime_profile=export(paired.context.profile)))
                if case['id'] in INTEGRATED_CASES:
                    set_policy(backend,GROUNDED);registry=SessionRegistry();registry.activate(pack)
                    result=PackRAG(registry,encoder,backend,GROUNDED).answer(query)
                    save(dict(base,track='integrated',profile='GROUNDED',state=result['state'],generated=backend.last_prompt is not None,
                        result=result,final_only=backend.last_final,timings=result['timings'].get('generation',{})))
    check_inputs(directory)
    write_json(run/'summary.json',dict(status='HOST_DEVELOPMENT_COMPLETED_HUMAN_REVIEW_AND_ANDROID_PENDING',
        records=len(records),groups=summary(records),source_guard='UNCHANGED_BEFORE_AND_AFTER',
        limitations=['Synthetic developer-authored known-answer cases, not independent held-out expert gold',
            'Citation/numeric audits and accepted state do not prove semantic support or complete safe guides',
            'Arabic QUOTES uses the old decoder as research comparator, not legacy product compatibility',
            'Only 4 cases compare reasoning modes; no default promoted from that subset',
            'CPU functional request timings, no controlled Android or performance acceptance']))
    with (run/'human-review.csv').open('x',encoding='utf-8-sig',newline='') as target:
        fields=['case','track','profile','question','state','claim','cited_evidence','required_units','faithfulness','completeness','unsupported_instructions','reviewer','notes']
        writer=csv.DictWriter(target,fieldnames=fields);writer.writeheader()
        for row in records:
            final=row.get('final_only') or ''
            prose=final.split('ANSWER:\n',1)[-1].split('\nQUOTES:\n',1)[0]
            for claim in prose.splitlines():
                if not claim or claim=='INSUFFICIENT_EVIDENCE':continue
                texts=row.get('source_texts') or [s['generator_representation']['text'] for s in row.get('result',{}).get('selected',[])]
                ids=re.findall(r'\[S([1-9][0-9]*)\]',claim)
                cited='\n'.join(f'S{i}: '+texts[int(i)-1] for i in dict.fromkeys(ids) if int(i)<=len(texts))
                writer.writerow(dict(case=row['case'],track=row['track'],profile=row['profile'],question=row['question'],
                    state=row['state'],claim=claim,cited_evidence=cited,required_units='|'.join(row['required_units'])))
    print('Host development evaluation complete; human review and all Android acceptance remain pending',flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--assets-root',type=Path,required=True)
    parser.add_argument('--dataset',type=Path,required=True);parser.add_argument('--prepare-only',action='store_true')
    parser.add_argument('--run',type=Path);args=parser.parse_args()
    if args.prepare_only:freeze_dataset(args.dataset.resolve(),args.assets_root.resolve())
    else:
        if args.run is None:parser.error('--run required')
        run_eval(args.dataset.resolve(),args.run.resolve(),args.assets_root.resolve())


if __name__=='__main__':main()
