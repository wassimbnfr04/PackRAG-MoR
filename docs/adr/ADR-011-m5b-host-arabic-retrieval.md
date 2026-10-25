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
