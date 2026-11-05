"""One integrated question path with explicit abstention states and immutable identities."""
from __future__ import annotations

import time
from dataclasses import asdict

from .config import LOCK, PROFILE, RuntimeContractError
from .evidence import own, export
from .generator_api import GeneratorBackend
from .output import validate_output
from .prompt import prepare
from .retrieval import Query, eligible, retrieve
from .validity import validity_provenance
from .source_metadata import source_metadata
from .source_attribution import source_attribution,source_location
from .generation_policy import BASELINE, QUOTES, quote_units, matches_quote_units
from .output import ValidatedOutput
from .grounded_policy import GROUNDED, grounded_units, is_grounded
from .grounded_validation import validate_grounded
from .admission import AdmissionProfile, DEVELOPMENT_PROFILES, COVERAGE_PROFILES, focused_candidates


class PackRAG:
    def __init__(self, registry, encoder, generator: GeneratorBackend, generation_policy=BASELINE, *, retrieval_policy=None,
                 admission_profile=AdmissionProfile.LEGACY,allow_development_context=False):
        self.registry, self.encoder, self.generator = registry, encoder, generator
        if generation_policy not in (BASELINE, QUOTES) and not is_grounded(generation_policy):
            raise RuntimeContractError('GENERATOR_IDENTITY_CHANGED')
        self.generation_policy = generation_policy
        if retrieval_policy is not None:
            from .retrieval_m5b import RetrievalPolicy
            if type(retrieval_policy) is not RetrievalPolicy:
                raise RuntimeContractError('UNSUPPORTED_RETRIEVAL_PROFILE')
        self.retrieval_policy = retrieval_policy
        if type(admission_profile) is not AdmissionProfile:
            raise RuntimeContractError('UNSUPPORTED_ADMISSION_PROFILE')
        self.admission_profile = admission_profile
        if admission_profile in COVERAGE_PROFILES and retrieval_policy is not None:
            raise RuntimeContractError('UNSUPPORTED_COVERAGE_RETRIEVAL_PROFILE')
        if admission_profile in COVERAGE_PROFILES and type(generation_policy).__module__ == 'product.packrag.structured_policy':
            raise RuntimeContractError('COVERAGE_REQUIRES_SINGLE_CALL_POLICY')
        if type(allow_development_context) is not bool or (admission_profile in DEVELOPMENT_PROFILES)!=allow_development_context:
            raise RuntimeContractError('EXPLICIT_DEVELOPMENT_CONTEXT_OPT_IN_REQUIRED')
        self.allow_development_context=allow_development_context

    def answer(self, query: Query) -> dict:
        started = time.perf_counter()
        query=Query(query.raw,query.as_of,query.jurisdiction,query.current_law)
        packs = self.registry.snapshot()
        identities=tuple(pack.identity for pack in packs)
        manifests=tuple(own(pack.manifest) for pack in packs)
        policy=self.generation_policy
        retrieval_policy=self.retrieval_policy
        admission_profile=self.admission_profile
        development_context_opt_in=self.allow_development_context
        initial_baseline=own(PROFILE)
        initial_profile=own(policy.runtime_profile(PROFILE))
        initial_generator=own(self.generator.metadata)
        result = dict(state="NO_ACTIVE_PACK", answer=None, citations=[], sources=[],
                      query={"raw": query.raw, "as_of": query.as_of, "jurisdiction": query.jurisdiction,
                             "current_law": query.current_law, "normalized": query.normalized}, active_packs=[list(pack.identity) for pack in packs],
                      generator=export(initial_generator), embedding_revision=LOCK["embedder"]["revision"],
                      timings={}, candidates=[], selected=[], warnings=[])
        result['admission_profile'] = admission_profile.value
        for pack in packs:
            if query.as_of >= pack.manifest["freshness"]["update_check_after"]:
                result["warnings"].append({"pack_id": pack.identity[0], "reason": "freshness_advisory"})
        if not packs:
            return result
        try:
            if not is_grounded(policy) and any(pack.manifest['schema_version'] in ('1.1','1.2') for pack in packs):
                raise RuntimeContractError('UNSUPPORTED_GENERATOR_COMPATIBILITY')
            if any(pack.manifest['schema_version']=='1.2' for pack in packs) and retrieval_policy is None:
                raise RuntimeContractError('UNSUPPORTED_RETRIEVAL_COMPATIBILITY')
            if retrieval_policy is not None:
                from .retrieval_m5b import validate_compatibility,dense_text
                validate_compatibility(packs,retrieval_policy)
            phase = time.perf_counter()
            vector = self.encoder.encode(query.normalized if retrieval_policy is None else dense_text(query.raw,retrieval_policy))
            result["timings"]["embedding_ms"] = (time.perf_counter() - phase) * 1000
            phase = time.perf_counter()
            if retrieval_policy is None:
                candidates, ambiguous = retrieve(packs, query, vector, candidate_wise=admission_profile is AdmissionProfile.FOCUSED or admission_profile in DEVELOPMENT_PROFILES)
            else:
                from .retrieval_m5b import retrieve as retrieve_research
                candidates, ambiguous = retrieve_research(packs,query,vector,retrieval_policy)
                result['retrieval_profile']=dict(profile_id='m5b-ar-v1',normalizer_id=retrieval_policy.normalizer_id,
                    method=retrieval_policy.method,calibration_statuses=[p.manifest['calibration']['status'] for p in packs],
                    development_only=True)
            result["timings"]["retrieval_ms"] = (time.perf_counter() - phase) * 1000
            required_by_origin=None
            if admission_profile in DEVELOPMENT_PROFILES:
                if not development_context_opt_in:raise RuntimeContractError('EXPLICIT_DEVELOPMENT_CONTEXT_OPT_IN_REQUIRED')
                if admission_profile in COVERAGE_PROFILES:
                    from .coverage_context import coverage_context
                    phase=time.perf_counter()
                    candidates,required_by_origin,result['development_context']=coverage_context(candidates,query,self.encoder,vector,packs,
                        revision=admission_profile.value.rsplit('-', 1)[-1])
                    result['timings']['coverage_ms']=(time.perf_counter()-phase)*1000
                else:
                    from .admission import development_context
                    candidates,required_by_origin,result['development_context']=development_context(candidates,query,
                        dense_margin=.025 if admission_profile is AdmissionProfile.DEVELOPMENT_FOCUSED else None)
            result["candidates"] = [dict(pack_id=item.pack.identity[0], chunk_id=item.chunk["chunk_id"],
                                          exact=item.exact, sparse_rank=item.sparse_rank, dense_rank=item.dense_rank,
                                          dense_cosine=item.dense_cosine, rrf=item.rrf, relevant=item.relevant,
                                          origins=[list(origin) for origin in item.origins],
                                          fused_rank=item.final_rank,origin_records=[origin.record() for origin in item.origin_records],
                                          conflicts=[asdict(conflict) for conflict in item.conflicts],
                                          validity=validity_provenance(item.chunk),
                                          source_metadata=source_metadata(item.pack,item.chunk),source_attribution=source_attribution(item.chunk)) for item in candidates]
            if ambiguous:
                result["state"] = "IDENTIFIER_AMBIGUOUS" if retrieval_policy is None else 'AMBIGUOUS_REFERENCE'
                return result
            if not candidates or not any(item.relevant for item in candidates):
                result["state"] = "NO_RELEVANT_EVIDENCE"
                return result
            # The new admission profile supplies only positively admitted rows
            # to selection. Historical profiles retain their exact old pool.
            generation_candidates = (candidates if admission_profile in DEVELOPMENT_PROFILES else
                                     focused_candidates(candidates) if admission_profile is AdmissionProfile.FOCUSED
                                     else candidates if retrieval_policy is None else [c for c in candidates if c.relevant])
            result['admission_scope'] = dict(roots=[c.origin_key for c in generation_candidates if c.relevant],
                required_companions=[c.origin_key for c in generation_candidates if not c.relevant] if admission_profile is AdmissionProfile.FOCUSED or admission_profile in DEVELOPMENT_PROFILES else [],
                legacy_unadmitted=[c.origin_key for c in generation_candidates if not c.relevant] if admission_profile is AdmissionProfile.LEGACY else [],
                excluded=(result['development_context']['excluded'] if admission_profile in DEVELOPMENT_PROFILES
                          else [c.origin_key for c in candidates if c not in generation_candidates]))
            if type(policy).__module__ == 'product.packrag.structured_policy':
                if identities!=tuple(p.identity for p in self.registry.snapshot()) or manifests!=tuple(own(p.manifest) for p in packs):
                    raise RuntimeContractError('ACTIVE_PACK_CHANGED')
                if own(self.generator.metadata)!=initial_generator or self.generation_policy!=policy:
                    raise RuntimeContractError('GENERATOR_IDENTITY_CHANGED')
                if self.retrieval_policy!=retrieval_policy or self.admission_profile is not admission_profile or self.allow_development_context is not development_context_opt_in or own(PROFILE)!=initial_baseline:
                    raise RuntimeContractError('RUNTIME_PROFILE_CHANGED')
                from .structured_runtime import answer
                return answer(self,query,packs,[c for c in generation_candidates if c.relevant],result)
            if admission_profile in DEVELOPMENT_PROFILES:
                kwargs={'selection_order':result['development_context']['selection_order']} if admission_profile in COVERAGE_PROFILES else {}
                prompt=prepare(query,identities,generation_candidates,self.generator,policy,required_by_origin=required_by_origin,**kwargs)
            else:
                prompt = (prepare(query, identities, generation_candidates, self.generator) if policy == BASELINE
                          else prepare(query, identities, generation_candidates, self.generator,policy))
            # Final gate operates on selected evidence and frozen pack identity, not
            # discarded candidate relevance. No semantic sufficiency claim is made.
            if identities != tuple(pack.identity for pack in self.registry.snapshot()):
                raise RuntimeContractError("ACTIVE_PACK_CHANGED")
            if manifests!=tuple(own(pack.manifest) for pack in packs):
                raise RuntimeContractError('ACTIVE_PACK_CHANGED')
            if prompt.context.identities!=identities or prompt.context.query!=query:
                raise RuntimeContractError('ADMISSION_CONTEXT_CHANGED')
            if prompt.context.profile!=initial_profile or own(PROFILE)!=initial_baseline or prompt.generation_policy!=policy or self.generation_policy!=policy or self.admission_profile is not admission_profile:
                raise RuntimeContractError('RUNTIME_PROFILE_CHANGED')
            if self.retrieval_policy != retrieval_policy or self.allow_development_context is not development_context_opt_in:
                raise RuntimeContractError('RUNTIME_PROFILE_CHANGED')
            if prompt.context.generator!=initial_generator or own(self.generator.metadata)!=initial_generator:
                raise RuntimeContractError('GENERATOR_IDENTITY_CHANGED')
            if not all(eligible(item.chunk, query) for item in prompt.evidence):
                raise RuntimeContractError("EVIDENCE_NO_LONGER_ELIGIBLE")
            by_identity=dict(zip(identities,packs,strict=True))
            for item in prompt.evidence:
                live=by_identity[item.pack.identity]
                if own(live.by_id.get(item.chunk['chunk_id']))!=item.chunk:
                    raise RuntimeContractError('EVIDENCE_CHANGED')
            result["selected"] = [dict(id=f"S{index}", pack_id=item.pack.identity[0],
                                       version=item.pack.identity[1], manifest_sha256=item.pack.identity[2],
                                       chunk_id=item.chunk["chunk_id"], text_sha256=item.chunk["text_sha256"],
                                          source_id=item.chunk['source_id'],original_sha256=item.chunk['sha256_original'],
                                          fused_rank=item.final_rank,exact=item.exact,sparse_rank=item.sparse_rank,dense_rank=item.dense_rank,
                                          dense_cosine=item.dense_cosine,rrf=item.rrf,origins=[list(v) for v in item.origins],
                                          origin_records=[origin.record() for origin in item.origin_records],
                                          relevant=item.relevant, validity=validity_provenance(item.chunk),
                                          generator_representation=asdict(prompt.representations[index-1]),
                                       conflicts=[asdict(conflict) for conflict in item.conflicts],
                                       source_metadata=source_metadata(item.pack,item.chunk),source_attribution=source_attribution(item.chunk),
                                       source_location=source_location(item.chunk)) for index, item in enumerate(prompt.evidence, 1)]
            result["token_budget"] = dict(prefill=prompt.prefill_tokens, evidence=prompt.evidence_tokens,
                                          max_new=prompt.max_new_tokens)
            result['selection']=asdict(prompt.selection)
            result['evidence_context']=dict(query=result['query'].copy(),active_packs=[list(v) for v in prompt.context.identities],
                profile=export(prompt.context.profile),generator=export(prompt.context.generator),normalized_query=prompt.context.normalized_query)
            if getattr(self.generator,'generation_policy',BASELINE)!=policy:
                raise RuntimeContractError('GENERATOR_IDENTITY_CHANGED')
            generated = self.generator.generate(prompt)
            if is_grounded(policy):
                units=grounded_units(item.text for item in prompt.representations)
                if type(policy).__module__ == 'product.packrag.plain_policy':
                    from .plain_policy import validate_plain
                    output=validate_plain(generated.buffer,prompt.representations,query.raw,truncated=generated.truncated,policy=policy)
                elif policy.profile_id in ('grounded-answer-v2','quotes-research-v2'):
                    from .grounded_v2 import validate
                    output=validate(generated.buffer,units,query.raw,truncated=generated.truncated,policy=policy)
                else:
                    output = validate_grounded(generated.buffer,units,query.raw,truncated=generated.truncated)
                result['grounded'] = dict(explanation_available=output.explanation_available,
                    label='Explanation based on cited sources' if output.explanation_available else
                          'Explanation unavailable' if output.state == 'QUOTES_ONLY' else None,
                    quotes=[asdict(unit) for unit in output.quotes], checks=list(output.checks),
                    semantic_faithfulness='NOT_AUTOMATICALLY_VERIFIED')
                result['grounded']['parent_evidence'] = [asdict(value) for value in prompt.parent_evidence]
                if hasattr(output,'gap'):
                    result['grounded'].update(gap=output.gap,normalizations=list(output.normalizations),quantity_provenance=list(output.quantity_provenance))
            else:
                output = validate_output(generated.buffer, {item["id"] for item in result["selected"]},
                                         truncated=generated.truncated)
            if policy.quoted and output.state == 'ANSWER_ACCEPTED':
                units=quote_units(item.text for item in prompt.representations)
                if not matches_quote_units(output.text,units):
                    output=ValidatedOutput('OUTPUT_REJECTED',None,reason='quote_not_from_selected_evidence')
            result.update(state=output.state, answer=output.text, citations=list(output.citations),
                          rejection_reason=output.reason)
            if output.state=='ANSWER_PARTIAL' and output.gap:
                result['answer']=output.text+'\n\n'+output.gap
            result["timings"]["generation"] = generated.timings
            # Canonical records only for references actually used by the accepted answer.
            if output.state in ("ANSWER_ACCEPTED", "ANSWER_PARTIAL", "QUOTES_ONLY"):
                result["sources"] = [dict(id=f"S{index}", canonical_text=item.chunk["canonical_text"],
                                           title=item.chunk["source_title"], locator=item.chunk["locator"],
                                           publisher=item.chunk["publisher"], canonical_uri=item.chunk["canonical_uri"],
                                           canonical_language=item.chunk['language'],canonical_text_sha256=item.chunk['text_sha256'],
                                           generator_representation=asdict(prompt.representations[index-1]),
                                           pack_id=item.pack.identity[0], version=item.pack.identity[1],
                                           manifest_sha256=item.pack.identity[2],source_id=item.chunk['source_id'],chunk_id=item.chunk['chunk_id'],
                                           original_sha256=item.chunk['sha256_original'],fused_rank=item.final_rank,
                                           origins=[origin.record() for origin in item.origin_records],
                                           validity=validity_provenance(item.chunk),
                                           conflicts=[asdict(conflict) for conflict in item.conflicts],
                                           source_metadata=source_metadata(item.pack,item.chunk),source_attribution=source_attribution(item.chunk),
                                           source_location=source_location(item.chunk))
                                     for index, item in enumerate(prompt.evidence, 1) if f"S{index}" in output.citations]
            return result
        except RuntimeContractError as error:
            result["state"] = str(error)
            if hasattr(error,'selection'):result['selection']=asdict(error.selection)
            return result
        finally:
            result["timings"]["end_to_end_ms"] = (time.perf_counter() - started) * 1000
