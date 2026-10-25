"""Opt-in research Arabic lookup and signed development relevance, schema1.2."""
from dataclasses import dataclass
import re
import numpy as np

from .calibration import admits
from .config import PROFILE,ROOT,RuntimeContractError,verify_file
from .lang import ar
from .query_unicode import contains_alias
from .retrieval import Candidate,eligible,merge_candidates

CONFIG_SHA='7de6d04f35af7e3203700df5bfd812e4835a8c486016f1376bae91b0a3369198'
verify_file(ROOT/'config/retrieval-profile-m5b-ar-v1.json',CONFIG_SHA)


@dataclass(frozen=True)
class RetrievalPolicy:
    normalizer_id: str = 'ar-norm-v1'
    method: str = 'hybrid'

    def __post_init__(self):
        if self.normalizer_id not in ('ar-norm-v1','ar-ortho-v1') or self.method not in ('sparse','dense','hybrid'):
            raise RuntimeContractError('UNSUPPORTED_RETRIEVAL_PROFILE')

    @property
    def morphology(self):
        return self.normalizer_id=='ar-norm-v1'


AR_RETRIEVAL=RetrievalPolicy()


def dense_text(text, policy=AR_RETRIEVAL):
    value=ar.orthographic(text)
    if not policy.morphology:
        return value
    return re.sub(r'[\w]+',lambda m:ar.light_form(m[0]),value)


def validate_compatibility(packs,policy):
    for pack in packs:
        m=pack.manifest
        if m['schema_version']!='1.2' or m['compatible_retrieval_profile']!='m5b-ar-v1':
            raise RuntimeContractError('UNSUPPORTED_RETRIEVAL_COMPATIBILITY')
        if m['retrieval']['normalizer_id']!=policy.normalizer_id:
            raise RuntimeContractError('NORMALIZER_PROFILE_MISMATCH')
        c=m['calibration']
        if c['status']!='UNCALIBRATED' and c['parameters']['method']!=policy.method:
            raise RuntimeContractError('CALIBRATION_PROFILE_MISMATCH')


def scope_sources(packs,question):
    refs=ar.parse_references(question)
    query=ar.orthographic(question)
    instruments={r.identifier for r in refs if r.kind=='instrument'}
    articles={r.identifier for r in refs if r.kind=='article'}
    all_sources={row['sha256_original'] for pack in packs for row in pack.source_records}
    scoped=set()
    for pack in packs:
        by_id={r['source_id']:r['sha256_original'] for r in pack.source_records}
        for alias in pack.aliases:
            if alias['target_type']!='source' or alias['alias_type']!='instrument':
                continue
            value=ar.orthographic(alias['alias'])
            alias_refs={r.identifier for r in ar.parse_references(alias['alias']) if r.kind=='instrument'}
            if contains_alias(query,value) or alias_refs & instruments:
                scoped.add(by_id[alias['target_id']])
    if instruments and not scoped:
        return set(),articles,False
    scope=scoped or all_sources
    return scope,articles,bool(articles and len(scope)!=1)


def features(candidate,question,policy):
    terms=set(ar.search_terms(question,morphology=policy.morphology))
    words=set(ar.search_terms(candidate.chunk['canonical_text'],morphology=policy.morphology))
    return dict(exact=candidate.exact,sparse_rank=candidate.sparse_rank,dense_rank=candidate.dense_rank,
                dense_cosine=candidate.dense_cosine,coverage=len(terms & words)/len(terms) if terms else 0.)


def retrieve(packs,query,vector,policy=AR_RETRIEVAL):
    validate_compatibility(packs,policy)
    if vector.shape!=(384,) or not np.isfinite(vector).all() or abs(float(np.linalg.norm(vector))-1)>.01:
        raise RuntimeContractError('Invalid query embedding')
    try:
        scope,articles,ambiguous=scope_sources(packs,query.raw)
    except ValueError as error:
        raise RuntimeContractError(str(error)) from error
    if ambiguous:
        return [],True
    candidates=[]
    for pack in packs:
        rows=[r for r in pack.chunks if eligible(r,query) and r['sha256_original'] in scope]
        allowed={r['chunk_id'] for r in rows}
        terms=ar.search_terms(query.raw,morphology=policy.morphology)
        sparse=[]
        if terms and policy.method in ('sparse','hybrid'):
            expression=' OR '.join('"'+word+'"' for word in terms)
            hits=pack.db.execute('SELECT c.chunk_id,bm25(chunks_fts) AS score FROM chunks_fts JOIN chunks c ON c.rowid=chunks_fts.rowid WHERE chunks_fts MATCH ? ORDER BY score ASC,c.chunk_id ASC',(expression,)).fetchall()
            sparse=[r['chunk_id'] for r in hits if r['chunk_id'] in allowed][:PROFILE['sparse_candidate_k']]
        scores={r['chunk_id']:float(np.dot(pack.vectors[r['dense_row']],vector)) for r in rows}
        dense=sorted(scores,key=lambda k:(-scores[k],k))[:PROFILE['dense_candidate_k']] if policy.method in ('dense','hybrid') else []
        sr={k:i for i,k in enumerate(sparse,1)};dr={k:i for i,k in enumerate(dense,1)}
        exact={r['chunk_id'] for r in rows if r['article'] in articles}
        for key in set(sparse)|set(dense)|exact:
            rrf=sum(1/(PROFILE['rrf_k']+rank) for rank in (sr.get(key),dr.get(key)) if rank is not None)
            candidates.append(Candidate(pack,pack.by_id[key],key in exact,sr.get(key),dr.get(key),scores[key],rrf,origins=(pack.identity,)))
    candidates.sort(key=lambda c:c.key)
    def mark(merged):
        flags=[]
        for item in merged:
            c=item.pack.manifest['calibration']
            flags.append(item.exact or c['status']=='DEVELOPMENT_CALIBRATED' and admits(features(item,query.raw,policy),c['parameters']))
        return flags
    return merge_candidates(packs,candidates,{},relevance=mark)
