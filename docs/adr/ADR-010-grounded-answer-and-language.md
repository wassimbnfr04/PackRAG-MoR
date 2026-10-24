# ADR-010: Grounded explanations and language-compatible evidence

Date: 24 October 2026. Status: owner-authorized experimental host implementation;
promotion pending comparative validation and later Android acceptance.

The M4 quote grammar cannot explain or synthesize. Add a distinct SHA-pinned
`grounded-answer-v1` profile, preserving literal BASELINE and QUOTES configuration,
their defaults, retrieval policy, frozen assets and historical results. Use a
3072 context, 1536 generation ceiling, 1536 prefill ceiling and 1200 evidence cap
initially, measured with the actual tokenizer and clipped to remaining context.

The generated contract is `ANSWER:` (1–8 separately cited sentence lines) then
`QUOTES:` (1–4 immutable complete-unit references `U1 [S1]`), or exact
`INSUFFICIENT_EVIDENCE`. A lenient bounded grammar constrains structure and known
IDs, not answer wording. Host rendering resolves quote references to immutable
evidence; it does not invent citations or edit explanations. Unknown identities,
controls, unfinished reasoning or truncation cannot fall back. Ordinary invalid
explanations can yield `QUOTES_ONLY` labelled explanation unavailable when their
quote section independently validates. Otherwise reject/abstain with reason codes.

Deterministic checks cover section order, physical sentence/line caps, known
citations, exact unit/reference bindings, normalized numeric/identifier tokens,
script compatibility and leaked controls. They do NOT establish entailment,
complete/safe procedures, expertise, relevance or truth. Independent human
faithfulness/completeness review remains required; automated contract success
is reported separately. Script compatibility is an AR/Latin heuristic, not full
language identification or evidence of Darija competence.

Add manifest schema 1.1 with core API 1.1 and a declared content-language generator
preference; existing schema 1.0/core 1.x keeps its English-only semantics. Canonical
content can render in the declared matching language under GROUNDED. Reviewed
translations remain eligible when necessary. The archive and DB layouts remain
unchanged. Until ported, new compatibility is host-only; Android remains M4.

Enrichment is profile-specific and bounded by actual rendered token costs. Only
eligible, admitted evidence with preserved full identities and explicit document
ordering can accompany a selected parent. Required conflict companions cannot be
lost. Mark incomplete evidence and reject unsupported completeness rather than
quietly treating a selected paragraph as a whole manual.

Evaluate the same rendered source units under old/new generation profiles to
isolate generation, then separately assess integrated selection. Use synthetic
EN/AR cases including direct/application/synthesis/exception/partial/unsupported/
injection; Darija is exploratory. Export actual outputs, caps/stop reasons,
citation/numeric/fallback diagnostics, input hashes and blank human-review fields.
No claim of held-out accuracy, human approval or Android results follows.

Risks: hallucination despite citations, omission or reversed prerequisites,
language heuristic false rejections, higher Arabic token cost, thinking/output
budget contention and CPU latency. Preserve raw failures, never store private
reasoning text, and do not loosen baseline checks to improve the experimental score.
Only supported pinned-runtime controls may cap reasoning; no template/model edit.

Host-first is explicitly authorized. Android port/shared-vector/prompt/grammar
parity, RTL/UI, native and physical gates are deferred. QUOTES remains product
default until separately validated and approved. General conversation without
packs remains a separate ADR-009 requirement, not implemented by this profile.

## Host validation outcome
Host execution completed24October2026:1133Python regressions,94fixed model generations and one post-audit actual smoke. MainGROUNDED18/40structural accepts,9quote fallbacks; known accepted procedural-sequence error and poor partial-answer usefulness block promotion.54finals revalidated after numeric-marker/source-binding/blank-parent repairs;0state changes. These implementation repairs strengthen the stated contract and add shared regression vectors; they do not rewrite claims or infer semantic entailment. Human review/Android gates and product-default approval remain pending. See docs/m5/M5A_RESULTS.md.
