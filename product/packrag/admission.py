"""Versioned candidate admission; companions retain their own relevance flags."""
from enum import Enum
from .config import RuntimeContractError


class AdmissionProfile(Enum):
    LEGACY = 'candidate-admission-v1'
    FOCUSED = 'candidate-admission-v2'
    DEVELOPMENT_RANKED = 'development-ranked-context-v1'
    DEVELOPMENT_FOCUSED = 'development-focused-context-v2'
    DEVELOPMENT_COVERAGE = 'development-coverage-context-v1'
    DEVELOPMENT_COVERAGE_V3 = 'development-coverage-context-v3'
    DEVELOPMENT_COVERAGE_V2 = 'development-coverage-context-v2'


COVERAGE_PROFILES=(AdmissionProfile.DEVELOPMENT_COVERAGE,AdmissionProfile.DEVELOPMENT_COVERAGE_V2,
                   AdmissionProfile.DEVELOPMENT_COVERAGE_V3)
DEVELOPMENT_PROFILES=(AdmissionProfile.DEVELOPMENT_RANKED,AdmissionProfile.DEVELOPMENT_FOCUSED)+COVERAGE_PROFILES


def focused_keys(items):
    """Items are (key, canonical-pair, relevant, required-pairs), in pool order.

    Only declared relationships extend positively admitted roots. This cannot
    invent evidence or infer semantic qualifications. Input is already bounded
    by the retrieval pool; cycles terminate and missing companions reject.
    """
    by_key = {key: (pair, relevant, required) for key, pair, relevant, required in items}
    if len(by_key) != len(items):
        raise RuntimeContractError('INVALID_ADMISSION_POOL')
    canonical = {}
    for key, pair, _, _ in items:
        canonical.setdefault(pair, key)
    pending = [key for key, _, relevant, _ in items if relevant]
    admitted = set()
    while pending:
        key = pending.pop()
        if key in admitted:
            continue
        admitted.add(key)
        for pair in by_key[key][2]:
            companion = canonical.get(pair)
            if companion is None:
                raise RuntimeContractError('INCOMPLETE_LEGAL_CONFLICT_EVIDENCE')
            pending.append(companion)
    return tuple(key for key, *_ in items if key in admitted)


def focused_candidates(candidates):
    rows = [(item.origin_key, (item.chunk['sha256_original'], item.chunk['text_sha256']),
             item.relevant, tuple(dict.fromkeys(pair for decision in item.conflicts for pair in decision.required)))
            for item in candidates]
    keys = set(focused_keys(rows))
    return [item for item in candidates if item.origin_key in keys]


def development_context(candidates,query,*,root_cap=3,dense_margin=None):
    """Actual retrieval order, explicit uncalibrated opt-in, complete requirements.

    Relevance here denotes permission to supply retrieval context, not answerability.
    Required evidence must already be in the real retrieved pool; never inject gold
    or synthesize an absent passage/rank. Missing companions stop this request.
    """
    from dataclasses import replace
    import math
    from .retrieval import eligible
    from .parent_evidence import group_key
    from .evidence_structure import load,closure,PATH
    if type(root_cap) is not int or not 1<=root_cap<=4:raise RuntimeContractError('INVALID_CONTEXT_ROOT_CAP')
    if dense_margin is not None and (type(dense_margin) not in (float,int) or not math.isfinite(dense_margin) or not 0<=dense_margin<=1):
        raise RuntimeContractError('INVALID_CONTEXT_SCORE_MARGIN')
    by_key={c.origin_key:c for c in candidates}
    if len(by_key)!=len(candidates):raise RuntimeContractError('INVALID_ADMISSION_POOL')
    canonical={(c.chunk['sha256_original'],c.chunk['text_sha256']):c.origin_key for c in candidates}
    uncalibrated=[c for c in candidates if c.pack.manifest['calibration'].get('status')=='UNCALIBRATED']
    if any(not math.isfinite(c.dense_cosine) for c in uncalibrated):raise RuntimeContractError('INVALID_CONTEXT_SCORE')
    best=max((c.dense_cosine for c in uncalibrated),default=None)
    roots=[c.origin_key for c in candidates if c.relevant or
        c.pack.manifest['calibration'].get('status')=='UNCALIBRATED' and
        (dense_margin is None or c.dense_cosine>=best-dense_margin)][:root_cap]
    annotations={};required={};included=set()
    def target(pack,key):
        if key not in pack.by_id:raise RuntimeContractError('UNKNOWN_REQUIRED_EVIDENCE')
        row=pack.by_id[key];found=canonical.get((row['sha256_original'],row['text_sha256']))
        if found is None or not eligible(by_key[found].chunk,query):raise RuntimeContractError('REQUIRED_EVIDENCE_NOT_RETRIEVED')
        return found
    def direct(item):
        result=set()
        for decision in item.conflicts:
            for pair in decision.required:
                if pair not in canonical:raise RuntimeContractError('INCOMPLETE_LEGAL_CONFLICT_EVIDENCE')
                result.add(canonical[pair])
        parent=group_key(item.pack.identity,item.chunk)
        if parent is not None:
            result.update(target(item.pack,r['chunk_id']) for r in item.pack.chunks if group_key(item.pack.identity,r)==parent)
        result.update(target(item.pack,r['to_chunk_id']) for r in item.pack.relations if r['from_chunk_id']==item.chunk['chunk_id'] and r['relation_type']=='requires')
        identity=item.pack.identity
        if identity not in annotations:
            annotations[identity]=load(item.pack) if any(f['path']==PATH for f in item.pack.manifest['files']) else None
        units=annotations[identity]
        if units:
            result.update(target(item.pack,u.chunk_id) for root in units.values() if root.chunk_id==item.chunk['chunk_id'] for u in closure(root.id,units))
        return result
    for root in roots:
        pending=[root];seen=set()
        while pending:
            key=pending.pop()
            if key in seen:continue
            seen.add(key);pending.extend(direct(by_key[key])-seen)
        included.update(seen)
        required[root]=tuple((by_key[k].chunk['sha256_original'],by_key[k].chunk['text_sha256']) for k in by_key if k in seen and k!=root)
    selected=[replace(c,relevant=c.origin_key in roots) for c in candidates if c.origin_key in included]
    diagnostic=dict(profile=(AdmissionProfile.DEVELOPMENT_RANKED if dense_margin is None else AdmissionProfile.DEVELOPMENT_FOCUSED).value,
        root_cap=root_cap,dense_score_margin=dense_margin,best_uncalibrated_dense_cosine=best,
        roots=roots,required_companions=[c.origin_key for c in selected if c.origin_key not in roots],
        original_gate_flags={c.origin_key:c.relevant for c in candidates},
        uncalibrated_roots=[k for k in roots if by_key[k].pack.manifest['calibration'].get('status')=='UNCALIBRATED'],
        warning='DEVELOPMENT_UNCALIBRATED_RANKED_CONTEXT_NOT_ANSWERABILITY',
        retrieval_pool=[dict(origin=c.origin_key,chunk_id=c.chunk['chunk_id'],text_sha256=c.chunk['text_sha256'],
            fused_rank=c.final_rank,sparse_rank=c.sparse_rank,dense_rank=c.dense_rank,dense_cosine=c.dense_cosine,
            rrf=c.rrf,original_gate_passed=c.relevant) for c in candidates],
        excluded=[c.origin_key for c in candidates if c.origin_key not in included])
    return selected,required,diagnostic
