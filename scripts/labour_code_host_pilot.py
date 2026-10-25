"""Actual Moroccan Labour Code article pilot; existing frozen host profiles only."""
import argparse
from collections import Counter
from dataclasses import asdict,replace
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from product.packrag.config import PROFILE,LOCK,file_sha,RuntimeContractError
from product.packrag.embedding import GraniteEncoder
from product.packrag.evidence import freeze_context
from product.packrag.generation_policy import QUOTES,GenerationPolicy,quote_units,matches_quote_units
from product.packrag.grounded_policy import GROUNDED,grounded_units,system_for_evidence
from product.packrag.grounded_validation import validate_grounded
from product.packrag.output import validate_output
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.prompt import SYSTEM,prepare,user_message
from product.packrag.retrieval import Query,retrieve
from product.packrag.runtime import PackRAG
from scripts.labour_code_fixture import build,question_cases,SOURCE_SHA,SOURCE_URL
from scripts.m5_host_runtime import host_server
from scripts.m5_grounded_eval import set_policy,raw_audit

ROOT=Path(__file__).resolve().parents[1]
MODEL_ONLY=GenerationPolicy('labour-model-only-research-control-v1',3072,1536)
CONTROL_CASES={'LC02','LC05','LC07','LC11'}
INTEGRATED_CASES={'LC03','LC11','LC15'}


def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def source_hashes():
    paths=list((ROOT/'product/packrag').glob('*.py'))+[ROOT/'scripts'/n for n in (
        'labour_code_fixture.py','labour_code_host_pilot.py','m5_host_runtime.py','m5_grounded_eval.py','m5_synthetic_pack.py')]
    paths += list((ROOT/'product/config').glob('*.json'))
    return {p.relative_to(ROOT).as_posix():file_sha(p) for p in sorted(paths)}


def freeze(directory,source,assets):
    directory.mkdir(parents=True,exist_ok=False)
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    fixture=build(directory/'pack',source,encoder)
    data=dict(purpose='ACTUAL_OFFICIAL_LABOUR_ARTICLES_DEVELOPMENT_PILOT_NOT_RELEASE_PACK_OR_LEGAL_APPROVAL',
        edition='Official consolidation dated 2021-02-09',official_source_url=SOURCE_URL,official_source_sha256=SOURCE_SHA,
        pack_path=fixture['path'].relative_to(directory).as_posix(),pack_sha256=file_sha(fixture['path']),
        public_key='pack/public-key.raw',public_key_sha256=hashlib.sha256(fixture['public']).hexdigest(),
        logical_by_chunk=dict(zip(fixture['ids'],[r['id'] for r in fixture['rows']],strict=True)),
        rows=fixture['rows'],locations=fixture['locations'],extracted_snapshot_sha256=fixture['extracted_snapshot_sha256'],
        cases=question_cases(),model_only_controls=sorted(CONTROL_CASES),integrated_cases=sorted(INTEGRATED_CASES),
        source_review='Assistant visually checked operative text against pages13/14/48/50/52/57/58/63/69. No independent legal review.',
        methods=dict(profiles='Current QUOTES/GROUNDED, no two-stage/role fix implemented',
            paired_evidence='Same actual selected source text/user-message bytes for both profiles; AR QUOTES is research decoder comparison, not M4 product compatibility',
            model_only='Genuine same frozen model without retrieved documents; no citation grammar or forced abstention; separate research control, not legacy512-token baseline',
            freshness='Fixed2021source-edition benchmark; not a complete/current2026 legal corpus',
            scoring='Structural decisions separate from assistant source-meaning review; expectations are authored before inference, not answer strings supplied to model',
            sampling='Greedy, seed0, repeat_penalty1, no prompt cache;3072context/1536generation cap',
            budget='Existing1536prefill/1200evidence/four-chunk selection limits unchanged',
            human_review='Pending; no human judgements fabricated'))
    write(directory/'dataset.json',data)
    write(directory/'FROZEN_INPUTS.json',dict(dataset_sha256=file_sha(directory/'dataset.json'),sources=source_hashes(),model=LOCK['generator']))
    print('Frozen9real articles /11chunks /16fresh questions before inference',flush=True)
    print('Granite input tokens:',[(r['id'],r['granite_input_tokens']) for r in data['locations']],flush=True)


def check(directory, *, historical_sources=None):
    frozen=json.loads((directory/'FROZEN_INPUTS.json').read_text(encoding='utf8'))
    # New execution still requires the exact current source set. Archival tests
    # may explicitly verify a byte-exact old source capsule instead; never
    # relabel a changed runtime as the source that produced the historical run.
    sources = source_hashes() if historical_sources is None else {
        name:file_sha(historical_sources/name) for name in frozen['sources']}
    if frozen['sources']!=sources or frozen['dataset_sha256']!=file_sha(directory/'dataset.json'):
        raise RuntimeError('Frozen legal pilot source/data changed')
    d=json.loads((directory/'dataset.json').read_text(encoding='utf8'))
    if file_sha(directory/d['pack_path'])!=d['pack_sha256'] or file_sha(directory/d['public_key'])!=d['public_key_sha256']:
        raise RuntimeError('Frozen legal pilot pack changed')
    return d


def render_review(run,data,rows):
    lines=['# Real Moroccan Labour Code article pilot: exact answers','',
        'Official Arabic consolidation dated9February2021, nine selected articles. Assistant-authored fresh development questions; independent legal/human review pending. This is a source-edition test, not current legal advice or the final owner pack. No target answer text was given to the model.','',
        'Current profiles are tested unchanged; the proposed two-call/role architecture is not implemented by this pilot. QUOTES comparison uses canonical Arabic as a research decoder, not an assertion that the M4 app loads this new pack version. Model-only controls receive no pack or article text.','']
    for case in data['cases']:
        lines += [f'## {case["id"]}: {case["category"]}','',case['question'],'']
        group=[r for r in rows if r['case']==case['id']]
        first=next((r for r in group if r.get('source_texts')),None)
        if first:
            lines += ['### Evidence actually selected','']
            for i,text in enumerate(first['source_texts'],1):lines += [f'**S{i}**',text,'']
        for row in group:
            lines += [f'### {row["profile"]} / {row["track"]}','',
                '```text',row.get('final_only') or '[No completed final recorded; private reasoning not stored.]','```','',
                f'Automatic state: `{row["state"]}`. Reason: `{row.get("reason") or "none"}`.','']
        lines += ['<details><summary>Pre-inference source-based review expectations (not an exact target answer)</summary>','',case['review_expectation'],'','</details>','']
    (run/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')


def run(directory,out,assets):
    data=check(directory);out.mkdir(parents=True,exist_ok=False)
    write(out/'frozen-inputs.json',json.loads((directory/'FROZEN_INPUTS.json').read_text(encoding='utf8')))
    encoder=GraniteEncoder(assets/'models/v1.3/granite');rows=[]
    with host_server(assets,out) as backend,VerifiedPack(directory/data['pack_path'],[(directory/data['public_key']).read_bytes()],developer_mode=True) as pack:
        token_counts=[dict(id=r['id'],lfm_tokens=len(backend.tokenize(r['text'],add_special=False)),characters=len(r['text'])) for r in data['rows']]
        write(out/'token-measurements.json',token_counts)
        with (out/'records.jsonl').open('x',encoding='utf8') as stream:
            def save(record):
                rows.append(record);stream.write(json.dumps(record,ensure_ascii=False)+'\n');stream.flush()
                print(f'{len(rows):02} {record["case"]} {record["track"]} {record["profile"]} {record["state"]}',flush=True)
            for i,case in enumerate(data['cases']):
                check(directory);set_policy(backend,GROUNDED)
                query=Query(case['question'],'2021-02-09','MA',False)
                candidates,ambiguous=retrieve((pack,),query,encoder.encode(query.normalized))
                logical=data['logical_by_chunk']
                base=dict(case=case['id'],question=case['question'],category=case['category'],required_units=case['required_units'],
                    retrieved_units=[logical[c.chunk['chunk_id']] for c in candidates],
                    candidates=[dict(id=logical[c.chunk['chunk_id']],exact=c.exact,relevant=c.relevant,sparse_rank=c.sparse_rank,dense_rank=c.dense_rank,dense_cosine=c.dense_cosine) for c in candidates],
                    source_edition='2021-02-09',human_review='PENDING')
                prompt=None
                try:
                    if ambiguous:raise RuntimeContractError('IDENTIFIER_AMBIGUOUS')
                    prompt=prepare(query,(pack.identity,),candidates,backend,GROUNDED)
                except RuntimeContractError as error:
                    for name in ('QUOTES','GROUNDED'):save(dict(base,track='same_evidence',profile=name,state=str(error),generated=False))
                if prompt is not None:
                    texts=[r.text for r in prompt.representations]
                    message=user_message(query,(pack.identity,),prompt.evidence,
                        {c.origin_key:r for c,r in zip(prompt.evidence,prompt.representations,strict=True)},grounded=True)
                    common=dict(base,source_texts=texts,selected_units=[logical[c.chunk['chunk_id']] for c in prompt.evidence],
                        user_message=message,user_message_sha256=hashlib.sha256(message.encode()).hexdigest(),
                        parent_evidence=[asdict(p) for p in prompt.parent_evidence])
                    for name,policy in ([('QUOTES',QUOTES),('GROUNDED',GROUNDED)] if i%2==0 else [('GROUNDED',GROUNDED),('QUOTES',QUOTES)]):
                        set_policy(backend,policy)
                        tokens=backend.render_tokens(system_for_evidence(policy,SYSTEM,prompt.evidence),message)
                        if len(tokens)>1536:raise RuntimeError('Legal comparator prefill budget exceeded')
                        paired=replace(prompt,tokens=tuple(tokens),prefill_tokens=len(tokens),generation_policy=policy,
                            max_new_tokens=min(policy.generated,policy.context-len(tokens)),
                            context=freeze_context(query,(pack.identity,),backend,policy.runtime_profile(PROFILE)))
                        emission=backend.generate(paired)
                        if name=='QUOTES':
                            output=validate_output(emission.buffer,{f'S{n}' for n in range(1,len(texts)+1)},truncated=emission.truncated)
                            if output.state=='ANSWER_ACCEPTED' and not matches_quote_units(output.text,quote_units(texts)):
                                output=replace(output,state='OUTPUT_REJECTED',text=None,citations=(),reason='quote_not_from_selected_evidence')
                        else:output=validate_grounded(emission.buffer,grounded_units(texts),query.raw,truncated=emission.truncated)
                        save(dict(common,track='same_evidence',profile=name,generated=True,state=output.state,reason=output.reason,
                            output=asdict(output),final_only=backend.last_final,audit=raw_audit(backend.last_final,texts),
                            timings=emission.timings,prefill_tokens=len(tokens),evidence_tokens=prompt.evidence_tokens,max_new_tokens=paired.max_new_tokens,generator=backend.metadata.copy()))
                if case['id'] in CONTROL_CASES:
                    set_policy(backend,MODEL_ONLY)
                    system='You are a reference assistant. Answer the user in Arabic from your existing knowledge of Moroccan Labour Code provisions. No retrieved documents or knowledge pack are supplied. Do not pretend to quote supplied sources or fabricate citations. If uncertain, say so. This is a reference aid, not legal advice. Keep reasoning brief and answer concisely.'
                    tokens=backend.render_tokens(system,case['question'])
                    emission=backend.generate(SimpleNamespace(tokens=tuple(tokens),max_new_tokens=min(1536,3072-len(tokens)),generation_policy=MODEL_ONLY))
                    final=backend.last_final
                    state='MODEL_ONLY_COMPLETED_UNVERIFIED' if final is not None and not emission.truncated else 'GENERATION_UNUSABLE'
                    save(dict(base,track='model_only',profile='MODEL_ONLY_RESEARCH',generated=True,state=state,final_only=final,timings=emission.timings,
                        source_texts=[],no_evidence_or_grammar=True,system=system,prefill_tokens=len(tokens),generator=backend.metadata.copy()))
                if case['id'] in INTEGRATED_CASES:
                    set_policy(backend,GROUNDED);registry=SessionRegistry();registry.activate(pack)
                    result=PackRAG(registry,encoder,backend,GROUNDED).answer(query)
                    save(dict(base,track='integrated',profile='GROUNDED',generated=backend.last_prompt is not None,state=result['state'],
                        reason=result.get('rejection_reason'),result=result,final_only=backend.last_final,
                        source_texts=[v['generator_representation']['text'] for v in result.get('selected',[])],timings=result['timings'].get('generation',{})))
    check(directory)
    summary=dict(status='SOURCE_EDITION_HOST_PILOT_COMPLETE_HUMAN_LEGAL_REVIEW_PENDING',records=len(rows),
        states={name:dict(Counter(r['state'] for r in rows if r['track']=='same_evidence' and r['profile']==name)) for name in ('QUOTES','GROUNDED')},
        model_only=dict(Counter(r['state'] for r in rows if r['track']=='model_only')),
        integrated=dict(Counter(r['state'] for r in rows if r['track']=='integrated')),
        frozen_source_guard='UNCHANGED_BEFORE_AND_AFTER',current_law_or_human_approval=False,
        note='No new two-stage/role implementation; unchanged current profiles; no target answer string matching; model-only completion is not semantic correctness')
    write(out/'summary.json',summary);render_review(out,data,rows)
    print(json.dumps(summary,ensure_ascii=False),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--dataset',type=Path,required=True)
    p.add_argument('--source',type=Path);p.add_argument('--prepare-only',action='store_true');p.add_argument('--run',type=Path)
    a=p.parse_args()
    if a.prepare_only:
        if a.source is None:p.error('--source required to prepare')
        freeze(a.dataset.resolve(),a.source.resolve(),a.assets_root.resolve())
    else:
        if a.run is None:p.error('--run required')
        run(a.dataset.resolve(),a.run.resolve(),a.assets_root.resolve())


if __name__=='__main__':main()
