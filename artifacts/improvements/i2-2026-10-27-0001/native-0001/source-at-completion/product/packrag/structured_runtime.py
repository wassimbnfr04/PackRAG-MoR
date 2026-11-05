"""Experimental host orchestration: one answer or selection then explanation.

Structural validity is not semantic correctness. No generated claim is repaired.
"""
from dataclasses import asdict,dataclass
import json
import time

from .config import PROFILE,RuntimeContractError
from .evidence import own,freeze_context
from .evidence_structure import compile_bundles,load
from .prompt import PreparedPrompt,prepare,check_text,SYSTEM
from .retrieval import eligible
from .structured_policy import ONE,TWO,SELECT,EXPLAIN
from .structured_output import question_parts,decode,validate_selection,validate_answer


@dataclass(frozen=True)
class StructuredPrompt(PreparedPrompt):
    parts: tuple=()
    bundles: tuple=()


def compact(value):return json.dumps(value,ensure_ascii=False,separators=(',',':'))


def annotation_snapshot(pack):
    units=load(pack)
    return None if units is None else own({key:asdict(value) for key,value in units.items()})


def evidence_text(bundles,catalog):
    if not catalog:
        return compact([dict(id=b.id,text=b.text) for b in bundles])
    used={key for b in bundles for key in b.unit_ids}
    rows=[u for u in catalog if u['id'] in used]
    names={u['id']:'U'+str(i) for i,u in enumerate(rows,1)}
    # Exact spans appear once. Short display IDs only address these exact rows.
    return compact(dict(units=[dict(id=names[u['id']],text=u['text'],role=u['role'],scope=u['scope']) for u in rows],
        bundles=[dict(id=b.id,units=[names[k] for k in b.unit_ids]) for b in bundles]))


def phase_prompt(base,query,parts,bundles,catalog,backend,policy,selection=None):
    data=evidence_text(bundles,catalog);check_text(data)
    user=compact(dict(question_parts=[asdict(p) for p in parts],
        context=dict(as_of=query.as_of,jurisdiction=query.jurisdiction),verified_evidence=json.loads(data),
        selection=selection))
    tokens=tuple(backend.render_tokens(policy.system(SYSTEM),user))
    count=len(backend.tokenize(data,add_special=False))
    if count>1200 or len(tokens)>1536 or len(tokens)+policy.generated>3072:
        raise RuntimeContractError('INPUT_TOO_LONG')
    return StructuredPrompt(tokens,base.evidence,len(tokens),count,policy.generated,base.representations,
        base.selection,freeze_context(query,base.context.identities,backend,policy.runtime_profile(PROFILE)),
        policy,base.parent_evidence,parts,bundles)


def answer(runtime,query,packs,candidates,result):
    root=runtime.generation_policy;backend=runtime.generator
    if root not in (ONE,TWO):raise RuntimeContractError('UNSUPPORTED_STRUCTURED_ROOT')
    identities=tuple(p.identity for p in packs)
    manifests=tuple(own(p.manifest) for p in packs)
    chunks=tuple(own(p.by_id) for p in packs)
    annotations=tuple(annotation_snapshot(p) for p in packs)
    baseline=own(PROFILE);metadata=own(backend.metadata);retrieval=runtime.retrieval_policy
    def guard():
        current=runtime.registry.snapshot()
        if identities!=tuple(p.identity for p in current) or manifests!=tuple(own(p.manifest) for p in current):
            raise RuntimeContractError('ACTIVE_PACK_CHANGED')
        if tuple(own(p.by_id) for p in packs)!=chunks or tuple(annotation_snapshot(p) for p in packs)!=annotations:
            raise RuntimeContractError('EVIDENCE_CHANGED')
        if runtime.generation_policy!=root or getattr(backend,'generation_policy',None)!=root or runtime.retrieval_policy!=retrieval or own(PROFILE)!=baseline:
            raise RuntimeContractError('RUNTIME_PROFILE_CHANGED')
        if own(backend.metadata)!=metadata:raise RuntimeContractError('GENERATOR_IDENTITY_CHANGED')
    guard()
    base=prepare(query,identities,candidates,backend,root)
    if not all(eligible(e.chunk,query) for e in base.evidence):raise RuntimeContractError('EVIDENCE_NO_LONGER_ELIGIBLE')
    parts=question_parts(query.raw)
    bundles,catalog=compile_bundles(packs,base.evidence)
    phase=ONE if root==ONE else SELECT
    fallback=None
    try:prompt=phase_prompt(base,query,parts,bundles,catalog,backend,phase)
    except RuntimeContractError as error:
        if str(error)!='INPUT_TOO_LONG':raise
        bundles,catalog=compile_bundles(packs,base.evidence,whole=True)
        fallback='ANNOTATION_RENDERING_OVER_BUDGET_COMPLETE_GROUPS'
        prompt=phase_prompt(base,query,parts,bundles,catalog,backend,phase)
    result['selected']=[dict(id='S'+str(i),pack_id=e.pack.identity[0],version=e.pack.identity[1],
        manifest_sha256=e.pack.identity[2],chunk_id=e.chunk['chunk_id'],text_sha256=e.chunk['text_sha256'],
        canonical_text=e.chunk['canonical_text'],article=e.chunk.get('article')) for i,e in enumerate(base.evidence,1)]
    result['selection']=asdict(base.selection)
    diagnostics=dict(profile=root.profile_id,parts=[asdict(p) for p in parts],bundles=[asdict(b) for b in bundles],
        annotation_fallback=fallback,selection_fallback=None,phases=[],semantic_faithfulness='NOT_AUTOMATICALLY_VERIFIED')
    result['structured']=diagnostics
    def generate(prompt):
        guard()
        before=(prompt.tokens,prompt.parts,prompt.bundles,prompt.context)
        start=time.perf_counter();emission=backend.generate(prompt)
        guard()
        if before!=(prompt.tokens,prompt.parts,prompt.bundles,prompt.context):raise RuntimeContractError('ADMISSION_CONTEXT_CHANGED')
        count=len(emission.emitted_tokens)
        if not count or count>prompt.max_new_tokens or emission.timings.get('emitted_token_count')!=count:
            raise RuntimeContractError('EMITTED_TOKEN_COUNT_INVALID')
        reasoning=emission.timings.get('reasoning_token_count')
        if not emission.truncated and (type(reasoning) is not int or not 1<=reasoning<=prompt.generation_policy.reasoning_budget_tokens+4):
            raise RuntimeContractError('REASONING_CONTROL_NOT_APPLIED')
        final=emission.buffer.split('</think>',1)[1].strip() if emission.buffer.count('</think>')==1 else None
        diagnostics['phases'].append(dict(profile=prompt.generation_policy.profile_id,prefill=prompt.prefill_tokens,
            evidence=prompt.evidence_tokens,generated_cap=prompt.max_new_tokens,reasoning_cap=prompt.generation_policy.reasoning_budget_tokens,
            final_only=final,timings=emission.timings,host_wall_ms=(time.perf_counter()-start)*1000,truncated=emission.truncated))
        if sum(p['timings']['emitted_token_count'] for p in diagnostics['phases'])>1536:
            raise RuntimeContractError('COMBINED_GENERATED_CAP_EXCEEDED')
        return emission
    emitted=generate(prompt);plan=None;missing=None
    if root==TWO:
        try:
            obj,_=decode(emitted.buffer,emitted.truncated)
            plan,missing=validate_selection(obj,parts,bundles)
            if not plan:raise RuntimeContractError('EMPTY_SELECTION')
        except RuntimeContractError as error:
            diagnostics['selection_fallback']=str(error);plan=None;missing=None
        selected=bundles if plan is None else tuple(b for b in bundles if b.id in {k for v in plan.values() for k in v})
        prompt=phase_prompt(base,query,parts,selected,catalog,backend,EXPLAIN,
            None if plan is None else dict(selections=plan,missing=missing))
        emitted=generate(prompt)
    obj,_=decode(emitted.buffer,emitted.truncated)
    output=validate_answer(obj,query.raw,parts,prompt.bundles,plan)
    guard()
    result.update(state=output.state,answer=output.text,citations=list(output.citations),rejection_reason=output.reason)
    diagnostics.update(claims=list(output.claims),missing=list(output.missing),quantity_provenance=list(output.provenance))
    result['sources']=[dict(id='S'+str(i),canonical_text=e.chunk['canonical_text'],title=e.chunk['source_title'],
        locator=e.chunk['locator'],canonical_text_sha256=e.chunk['text_sha256'],pack_id=e.pack.identity[0],
        version=e.pack.identity[1],manifest_sha256=e.pack.identity[2],source_id=e.chunk['source_id'],chunk_id=e.chunk['chunk_id'])
        for i,e in enumerate(base.evidence,1) if 'S'+str(i) in output.citations]
    result['timings']['generation']=dict(calls=len(diagnostics['phases']),
        emitted_token_count=sum(p['timings']['emitted_token_count'] for p in diagnostics['phases']),
        reasoning_token_count=sum(p['timings']['reasoning_token_count'] or 0 for p in diagnostics['phases']))
    return result
