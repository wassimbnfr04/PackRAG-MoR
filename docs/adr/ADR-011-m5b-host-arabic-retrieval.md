# ADR-011: opt-in Arabic retrieval and development calibration

Date: 25 October 2026. Status: accepted for experimental host implementation;
each phase's acceptance and later product/Android promotion remain separate.

Evidence: M5a real Labour Code pilot found supported natural questions blocked
before generation, number-word false acceptance and numeric/reference false
rejections. The owner authorized M5b and the review amendments recorded in
docs/m5/M5B_DESIGN_NOTE.md. This does not implement the M5c role/two-call design.

Decision: introduce language-keyed deterministic search/quantity helpers,
versioned explicit host research retrieval/pack compatibility and signed
DEVELOPMENT_CALIBRATED parameters. Old schema/profiles/UNCALIBRATED admission
remain unchanged. Development packs require developer mode, never app defaults.
Instrument aliases scope rather than indiscriminately exact-match all chunks;
typed article IDs require unambiguous instrument scope. Parameters/dataset
hashes and query/index normalization identities are authenticated pack data.

Separate canonical text from search representations and bounded embedding
windows. Preserve source edition/raw page provenance and do not silently clip
long inputs. Measure full-corpus retrieval before claims about generation.
Fit/validation/independent holdout and assistant/human review are distinct.
Independent review cannot be inferred from a file flag or signed assertion.

New output contract versions may deduplicate exact references while retaining
raw emissions, trace quantities to source/user/checked derivations and return
structurally partial answers. Such checks do not prove entailment or correctness.
Unsupported or ambiguous quantity expressions must remain explicit failures.
Old M4 and M5a contracts remain reproducible and are not silently relaxed.

Consequences: host-only compatibility is deliberate; Kotlin port/parity and
physical acceptance remain pending. Corpus completeness, relevance judgements,
current-law status and answer correctness need independent checks. Historical
source capsules preserve prior frozen-source guards as the runtime evolves.

## Concrete host research format

Schema1.2 requires compatible retrieval `m5b-ar-v1`, core API
`1.2-host-research`, Arabic content, and signed retrieval language/normalizer/
instrument-scope fields. Search text is recomputed during validation to reject
mislabelled normalization. An explicit runtime RetrievalPolicy must match the
pack normalizer and fitted method; old default paths refuse these packs.
CALIBRATED release status is intentionally refused by this initial research
schema/tool until an independent owner provenance-review gate exists. Existing
schema1.0/1.1 CALIBRATED handling is unchanged.

DEVELOPMENT_CALIBRATED requires developer mode, disjoint fit/validation dataset
hashes, DEVELOPMENT_NOT_INDEPENDENT judgement status and bounded signed cosine,
coverage, agreement and rank parameters. Fit objective is precision>=0.90 then
maximum recall. Validation results are reported independently and may be poor;
meeting the fit objective never establishes a validated/release operating point.
Instrument aliases are source scopes, structural IDs are exact only within one
resolved original-source instrument. Ambiguous IDs return AMBIGUOUS_REFERENCE.

The existing conflict/cap/dedup logic is shared through merge_candidates, with
the original mark_relevance path as its unchanged default. New signed research
calibration supplies a distinct admission callback; no legacy threshold changes.
Only rows positively admitted by this new profile reach selection/generation.
Keep the complete candidate diagnostics. The historical runtime pool behavior
(at least one relevant row, with other candidates eligible for selection) stays
unchanged under old profiles. Parent expansion cannot recover an unadmitted row.
Whole-article embeddings pool exhaustive disjoint bounded windows by character
weight then L2 normalization; sources/representations.json records all windows.
Every final window is checked against the actual embedder tokenizer limit.
Generation still receives original canonical text and may correctly hit its
independent budget; embedding windows are not evidence-completeness claims.
