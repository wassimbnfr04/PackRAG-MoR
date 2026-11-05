"""Bounded experimental context allocation; scores never certify sufficiency."""
from dataclasses import dataclass, replace
import re
import numpy as np

from .config import RuntimeContractError
from .retrieval import Candidate, eligible
from .parent_evidence import group_key
from .normalization import normalize
from .evidence import capture_origin
from .evidence_structure import load, closure, PATH
from .conflicts import ConflictNode, ConflictEdge, resolve_conflicts


@dataclass(frozen=True)
class RequestSpan:
    start: int
    end: int
    text: str


def request_spans(question):
    """Two verbatim spans at explicit new requests; ordinary conjunctions stay.

    This is a bounded allocation heuristic, not a semantic parser. The second
    span can contain further requests. No pronoun resolution or inferred scope.
    """
    if type(question) is not str or not question.strip():
        raise RuntimeContractError('INVALID_QUERY_TEXT')
    boundary = re.search(
        r'(?i)(?:[?;]\s+|,?\s+(?:et|and|puis|then|ainsi que)\s+)'
        r'(?=(?:quelle?s?\b|quels?\b|comment\b|combien\b|indiquez\b|'
        r'what\b|how\b|which\b|give\b|replace\b|clean\b|explain\b))', question)
    ranges = [(0, len(question))] if boundary is None else [(0, boundary.start()), (boundary.end(), len(question))]
    parts = []
    for start, end in ranges:
        while start < end and question[start].isspace(): start += 1
        while end > start and question[end-1].isspace(): end -= 1
        parts.append(RequestSpan(start, end, question[start:end]))
    if any(len(p.text.split()) < 4 for p in parts):
        return (RequestSpan(0, len(question), question),)
    return tuple(parts)


def _vector(value):
    value = np.asarray(value, dtype=np.float32)
    if value.shape != (384,) or not np.isfinite(value).all() or abs(float(np.linalg.norm(value))-1) > .01:
        raise RuntimeContractError('INVALID_COVERAGE_VECTOR')
    return value.copy()


def request_spans_v2(question):
    """Only explicit new questions/requests split; shared action verbs stay.

    Verbatim spans are diagnostics, not claimed self-contained interpretations.
    The scorer keeps the whole original question alongside each focus span.
    """
    if type(question) is not str or not question.strip():
        raise RuntimeContractError('INVALID_QUERY_TEXT')
    boundary=re.search(
        r'(?i)(?:[?;]\s+|,?\s+(?:et|and|puis|then|ainsi que)\s+)'
        r'(?=(?:quelle?s?\b|quels?\b|comment\b|combien\b|indiquez\b|what\b|how\b|which\b))',question)
    if boundary is None:return (RequestSpan(0,len(question),question),)
    parts=[]
    for start,end in ((0,boundary.start()),(boundary.end(),len(question))):
        while start<end and question[start].isspace():start+=1
        while end>start and question[end-1].isspace():end-=1
        parts.append(RequestSpan(start,end,question[start:end]))
    return tuple(parts) if all(len(p.text.split())>=4 for p in parts) else (RequestSpan(0,len(question),question),)


def coordinated_focus(question):
    """Find two separately introduced requested topics in a French question."""
    match = re.search(
        r"(?i)\bquel(?:le)?s?\s+sont?\s+((?:le|la|les)\s+.+?)"
        r"\s+(?:et|puis)\s+((?:le|la|les)\s+[^?;]+)", question)
    if match is None:
        return ()
    return tuple(RequestSpan(*match.span(i), match.group(i)) for i in (1, 2))


def explicit_multiple_groups(question):
    """Limited explicit plurality cues, not a semantic multiplicity detector."""
    return bool(re.search(r'(?i)\b(?:and|et)\b',question) and re.search(
        r'(?i)\b(?:keep\s+(?:the\s+)?two\s+(?:sets|topics|procedures)\s+separate\b|'
        r'for\s+both\b|two\s+(?:separate|distinct)\s+(?:\w+[\s-]+){0,3}(?:guides|procedures|topics|subjects|sets)\b|'
        r'(?:ces|les)\s+deux\s+sujets\b)',question))


def coverage_context(candidates, query, encoder, vector, packs, *, revision='v1'):
    """One root per request; bounded identity fetch, complete mandatory union.

    Original calibrated admission still applies. UNCALI context is a warned
    developer permission, not a measured relevance/answerability decision.
    """
    if revision not in ('v1','v2','v3'):raise RuntimeContractError('UNSUPPORTED_COVERAGE_REVISION')
    vector = _vector(vector)
    original = list(candidates)
    spans = request_spans(query.raw) if revision=='v1' else request_spans_v2(query.raw)
    topics = coordinated_focus(query.raw) if revision == 'v3' and len(spans) == 1 else ()
    if topics:
        spans = topics
    inputs=[normalize(p.text if revision=='v1' else query.raw+'\n'+p.text) for p in spans]
    part_vectors = [vector] if len(spans) == 1 else []
    if topics:
        # Keep the full question as a ranking signal while giving each topic its
        # own search signal. Only rank candidates returned by the retriever.
        inputs = [normalize(part.text) for part in topics]
        part_vectors = [.75 * _vector(encoder.encode(value)) + .25 * vector for value in inputs]
    elif len(spans) > 1:
        part_vectors = [_vector(encoder.encode(value)) for value in inputs]
    permitted = [c for c in original if c.relevant or c.pack.manifest['calibration'].get('status') == 'UNCALIBRATED']
    roots = []
    part_records = []
    for part, part_vector in zip(spans, part_vectors, strict=True):
        ranked = sorted(permitted, key=lambda c: (-float(np.dot(c.pack.vectors[c.chunk['dense_row']], part_vector)),
            c.final_rank if c.final_rank is not None else len(original), c.origin_key))
        if ranked and ranked[0].origin_key not in roots: roots.append(ranked[0].origin_key)
        part_records.append(dict(start=part.start, end=part.end, text=part.text,
            allocated_root=ranked[0].origin_key if ranked else None,
            scores=[dict(origin=c.origin_key, cosine=float(np.dot(c.pack.vectors[c.chunk['dense_row']], part_vector))) for c in ranked]))
        if revision!='v1':part_records[-1]['embedding_input']=normalize(query.raw) if len(spans)==1 else inputs[len(part_records)-1]
    fallback=revision!='v1' and len(spans)==1 and explicit_multiple_groups(query.raw)
    if fallback:
        roots=[];groups=set()
        for candidate in permitted:
            group=group_key(candidate.pack.identity,candidate.chunk) or (candidate.pack.identity,candidate.chunk['source_id'],candidate.chunk['chunk_id'])
            if group in groups:continue
            groups.add(group);roots.append(candidate.origin_key)
            if len(roots)==2:break
        part_records[0]['allocated_root']=None
        part_records[0]['fallback_allocated_roots']=list(roots)
    roots.extend(c.origin_key for c in original if c.relevant and c.origin_key not in roots)
    if len(roots) > 3:
        raise RuntimeContractError('COVERAGE_ROOT_CAP')
    by_key = {c.origin_key:c for c in original}
    if len(by_key) != len(original): raise RuntimeContractError('INVALID_ADMISSION_POOL')
    fetched = []
    annotations = {}

    def obtain(pack, chunk_id):
        row = pack.by_id.get(chunk_id)
        if row is None: raise RuntimeContractError('UNKNOWN_REQUIRED_EVIDENCE')
        if not eligible(row, query): raise RuntimeContractError('REQUIRED_EVIDENCE_INELIGIBLE')
        key = f'{pack.identity[0]}@{pack.identity[1]}:{pack.identity[2]}#{chunk_id}'
        if key not in by_key:
            if len(fetched) >= 32: raise RuntimeContractError('DEPENDENCY_FETCH_CAP')
            # Direct fetch has an actual cosine but NO invented retrieval ranks.
            item = Candidate(pack, row, False, None, None,
                float(np.dot(pack.vectors[row['dense_row']], vector)), 0., origins=(pack.identity,))
            item = replace(item, origin_records=(capture_origin(item),))
            by_key[key] = item
            fetched.append(key)
        return key

    def companions(item):
        pack = item.pack
        required = []
        parent = group_key(pack.identity, item.chunk)
        if parent is not None:
            required.extend(obtain(pack, row['chunk_id']) for row in pack.chunks if group_key(pack.identity, row) == parent)
        for edge in pack.relations:
            if edge['relation_type'] == 'requires' and edge['from_chunk_id'] == item.chunk['chunk_id']:
                required.append(obtain(pack, edge['to_chunk_id']))
            elif edge['relation_type'] in ('amends', 'supersedes', 'exception_to') and item.chunk['chunk_id'] in (edge['from_chunk_id'], edge['to_chunk_id']):
                other = edge['to_chunk_id'] if edge['from_chunk_id'] == item.chunk['chunk_id'] else edge['from_chunk_id']
                required.append(obtain(pack, other))
        if pack.identity not in annotations:
            annotations[pack.identity] = load(pack) if any(f['path'] == PATH for f in pack.manifest['files']) else None
        units = annotations[pack.identity]
        if units:
            required.extend(obtain(pack, member.chunk_id) for unit in units.values()
                if unit.chunk_id == item.chunk['chunk_id'] for member in closure(unit.id, units))
        for conflict in item.conflicts:
            if not conflict.resolved: raise RuntimeContractError('LEGAL_CONFLICT_UNRESOLVED')
            for pair in conflict.required:
                found = next(((p, r['chunk_id']) for p in packs for r in p.chunks
                    if (r['sha256_original'], r['text_sha256']) == pair and eligible(r, query)), None)
                if found is None: raise RuntimeContractError('UNKNOWN_REQUIRED_EVIDENCE')
                required.append(obtain(*found))
        return tuple(dict.fromkeys(required))

    included = set()
    pending = [(key, 0) for key in roots]
    while pending:
        key, depth = pending.pop(0)
        if key in included: continue
        if depth > 4: raise RuntimeContractError('DEPENDENCY_DEPTH_CAP')
        included.add(key)
        if len(included) > 32: raise RuntimeContractError('DEPENDENCY_VISIT_CAP')
        pending.extend((other, depth+1) for other in companions(by_key[key]) if other not in included)

    selected = [c for c in by_key.values() if c.origin_key in included]
    # Re-evaluate interpretation after direct fetch; never let a new member
    # silently replace the requested root or weaken an unresolved conflict.
    nodes = [ConflictNode(c.origin_key, c.chunk['sha256_original'], c.chunk['text_sha256'],
        c.pack.manifest['domain'], c.pack.manifest['publisher']['key_id'], c.chunk['jurisdiction'],
        c.chunk['canonical_uri'], c.chunk['article'], c.chunk['authority_rank'], i) for i,c in enumerate(selected)]
    edges = []
    for pack in packs:
        prefix = f'{pack.identity[0]}@{pack.identity[1]}:{pack.identity[2]}#'
        edges.extend(ConflictEdge(prefix+e['from_chunk_id'], prefix+e['to_chunk_id'], e['relation_type'], e['provenance'], e['confidence']) for e in pack.relations)
    decisions = resolve_conflicts(nodes, edges)
    for decision in decisions:
        if not decision.resolved: raise RuntimeContractError('LEGAL_CONFLICT_UNRESOLVED')
        if set(decision.members)-set(decision.retained):
            raise RuntimeContractError('DEPENDENCY_CONFLICT_CHANGES_MEMBERS')
    selected = [replace(c, relevant=c.origin_key in roots,
        conflicts=tuple(dict.fromkeys(c.conflicts+tuple(d for d in decisions if c.origin_key in d.members)))) for c in selected]
    # Mandatory union also protects independent question parts against budget
    # selection silently dropping one root. Self membership protects lone roots.
    union = tuple(dict.fromkeys((c.chunk['sha256_original'], c.chunk['text_sha256']) for c in selected))
    required = {key:union for key in roots}
    diagnostic = dict(profile='development-coverage-context-'+revision, roots=roots,
        request_spans=part_records, extra_encoder_calls=0 if len(spans)==1 else 2,
        decomposition='explicit-request-spans' if len(spans)>1 else 'whole-question-fallback',
        semantic_coverage='NOT_VERIFIED', warning='DEVELOPMENT_CONTEXT_NOT_ANSWERABILITY',
        required_companions=[c.origin_key for c in selected if c.origin_key not in roots],
        fetched_by_identity=fetched, selection_order=[c.origin_key for c in selected],
        original_gate_flags={c.origin_key:c.relevant for c in original},
        excluded=[c.origin_key for c in original if c.origin_key not in included],
        retrieval_pool=[dict(origin=c.origin_key,chunk_id=c.chunk['chunk_id'],fused_rank=c.final_rank,
            dense_cosine=c.dense_cosine,sparse_rank=c.sparse_rank,dense_rank=c.dense_rank) for c in original])
    if revision!='v1':diagnostic.update(context_preserving_part_inputs=True,
        allocation_mode='coordinated-topics' if topics else 'explicit-two-group-fallback' if fallback else 'scoped-request-spans' if len(spans)>1 else 'whole-question',
        fallback_group_limit=2 if fallback else 0)
    return selected, required, diagnostic
