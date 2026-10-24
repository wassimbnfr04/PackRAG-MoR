# M5a host-first design and implementation log

24 October 2026. Branch: `m5a-grounded-answer`. Owner explicitly requested host
implementation and tests before Android. No Android source/build/device change is
part of this stage. M4 tags, model, template, encoder and historical evidence stay
unchanged. This is experimental, not a new product default.

## Existing integrated path

Python `runtime.PackRAG.answer` snapshots active verified packs, embeds with
Granite, calls `retrieval.retrieve`, applies exact/sparse/dense relevance and
conflict admission, then `prompt.prepare`. `evidence.freeze_candidate` owns source,
manifest, origins and representation. `selection.select` budgets complete rendered
trials and mandatory conflict companions. The runtime rechecks identities,
eligibility and live chunk bytes before calling `LlamaBackend.generate`.
`output.validate_output` removes the one completed thinking section and rejects
truncation, malformed finals and missing/unknown citations. QUOTES adds an exact
literal-unit check. Sources are exported only for accepted citations.

Kotlin equivalents: `kpack-registry` PackVerifier/ManifestSchema/PackRegistry;
`retrieval.Retrieval`; core-model FrozenEvidence/representations/selection;
grounded-runtime Prompt/PackRag/OutputValidator; generator-api GenerationPolicy
and QuoteProtocol; generator-llama LlamaGenerator and JNI. ProductSession and the
app factory select QUOTES explicitly. JNI owns actual emitted IDs and cancellation;
the runtime clears the private reasoning buffer after use. Android is read for
design context only in this stage.

English is enforced in Python manifest.py, representations.py and freezing in
evidence.py. Kotlin ManifestSchema and PackVerifier independently require English,
and its representation selector does too. Quote-only assumptions occur in the
SHA-pinned profile, GenerationPolicy, prompt instruction, grammar/backend dispatch,
runtime exact-unit gate and corresponding Kotlin code. The original Python typed
default remains mobile-v1, while the app explicitly uses QUOTES.

## Agreed refinements to the proposal

Use `ANSWER:` with one cited claim/sentence per physical line, followed by
`QUOTES:` containing frozen unit references such as `U1 [S1]`. The host renders
the authenticated complete original quote; it never regenerates or repairs a
claim/citation. This reduces duplicated model output. Unknown citations, malformed
reasoning, truncation and control tokens fail closed. A structurally valid quote
reference section may provide a distinctly labelled quotes-only fallback for
ordinary explanation validation failures. It is never an accepted explanation.

Contract checks do not prove semantic support. Reversed conditions, inappropriate
instructions, missing steps and changed units can survive simple numeric checks;
human review is separate and its judgement cells remain empty.

Manifest 1.1/core API 1.1 is explicit host-only compatibility for canonical content
language rendering under the new profile; v1.0 remains unchanged. No SQLite or
archive layout change. Old profiles must not silently consume new compatibility.
Pack text cannot add system instructions or domain policy. Legal advice wording,
if needed, is application-owned conditional policy, not executable pack content.

Parent expansion must retain pack/version/hash/source identity, eligibility,
conflict companions and verified document order. Missing parent IDs never group
an entire source. Unavailable/oversized companions are partial evidence, not a
complete procedure. No inference from dense-row order. New selection and unchanged
selection are evaluated separately.

## Validation order

1. Profile/validator/shared vectors and adjacent runtime checks; old regression.
2. Real pinned-model English walking smoke before expanding other subsystems.
3. Signed Arabic compatibility and bounded evidence enrichment, relevant tests
   and a real Arabic smoke.
4. Freeze synthetic development cases and input identities before generation;
   same-evidence QUOTES versus grounded comparison, separate integrated checks,
   tokenizer counts, timing/caps, empty human-review CSV. Preserve failed pilots.
5. Full Python regression, reproducible results and pending Android runbook.

Reasoning controls are investigated against the pinned source. The official
template always opens thinking. Removing its text afterward does not save tokens;
unsupported off controls will be recorded as unsupported, not emulated by editing
the template. Host results cannot establish Android speed, parity or physical
acceptance. ADR-009's general-chat/routing revision remains separate pending work.

## Log

- Phase 0: traced Python/Kotlin boundaries; no baseline changes. Plan records
  host-first acceptance and deferred Android gates.
- H1 adjacent gate: 65 tests passed. Initial sandbox attempt had 13 Windows
  temp-directory fixture setup errors, then passed unchanged under normal user
  access. English walking-0001 produced a QUOTES_ONLY fallback, not an accepted
  explanation: the lenient grammar allowed repeated `QUOTES:` headings inside
  free claim text. Preserved full final-only output/timing. Colon is now excluded
  from claim prose so section headings cannot be smuggled into claim lines;
  ordinary explanations still use free wording. Dependent work waits for retry.
- H3 fixture failures retained: language-parent-contract-0001 used the legacy
  v1.0-only writer, which correctly rejected schema1.1. Added an explicit v1.1
  fixture writer reusing canonical signatures/KDX and unchanged ZIP layout,
  followed by full product verification; legacy builder remains unchanged.
  0002 exposed missing metadata on a test double, repaired only the fixture.
  0003 passed73 tests, including Arabic canonical rendering and eligibility/caps.
- Arabic walking-0001 returned QUOTES_ONLY because the model repeated S1 four
  times. Independent validation rejected that explanation. Grammar now enumerates
  unique supplied citation combinations rather than permitting duplicate IDs.
  Its repetitive explanation and generic safety assurance also illustrate why
  structural acceptance is not semantic approval. Original final is preserved.

- H1/H2: English walking-0002 passed actual pinned LFM2.5 via verified signed pack, real Granite retrieval, admission, selection, official-template token parity, grounded generation and independent validation. It emitted1169 tokens (1138 reasoning), finished eos, accepted one explanation with original quote reference. First full host regression:1102 passed/0failed. These are synthetic functional results, not expertise accuracy. Source grammar changed during that first broad run; final frozen-source regression will run after remaining host work.

- H3 actual Arabic walking-0002 passed structural acceptance with signed schema1.1 canonical Arabic, real Granite and pinned LFM. Repetition/safety assurance remain unreviewed; this is not semantic approval.
- Reasoning experiment: off-walking-0001 did not cap thinking because the raw API only initializes forced end-tag tokens when reasoning_budget_message is explicitly provided. Added the supported empty-message field; off-walking-0002 emitted exactly one closing reasoning token and accepted the explanation. Actual template/prompt bytes are unchanged. Runtime now rejects a completed capped generation if emitted IDs show that the requested control was not applied. Cap256 pilot pending; default remains uncapped.
- Final host-profile adjacent gate passed57 tests (new profile/language/parent/evaluation-integrity/generator API subset). The 40-case dataset is fictional development material, with separately frozen required-unit rubrics and blank human review fields. Paired QUOTES/GROUNDED receives byte-identical user evidence, with separate complete runtime checks and four-case reasoning-mode controls.

- Cap256 walking pilot accepted and naturally closed reasoning at195 tokens (below cap; this alone does not demonstrate forced256 termination). The zero-budget run demonstrates the actual forcing mechanism. New profile's application-owned legal reference notice is conditional on authenticated domain metadata; repair prompts and old profiles remain unchanged.

- H4 completed all94 model generations on fixed40-case EN/AR data:40QUOTES+40GROUNDED+8reasoning controls+6integrated runs. Frozen source/data guards passed before/after; the221-row human review CSV leaves judgements blank. GROUNDED main18accepted/9quotes-only/10abstained/1rejected/2unusable; QUOTES26accepted/11abstained/3rejected. Known semantic sequence error blocks promotion.
- Closure audit retained three synthetic false-acceptance counterexamples (sign/percentage/unit semantics). Signs/percentage/currency tokens and blank parent IDs were repaired; arbitrary-unit/condition/sequence entailment remains outside deterministic checks. Displayed quote references now export the union of their already-emitted source IDs and answer citations, without modifying model prose. First targeted repair failed1/62 because a currency marker was assigned to the previous number; fixed ownership and62/62passed. Shared vector set expanded to20cases.
- H5 final full Python regression1133passed,0failures/errors/skips.54grounded finals revalidated with0state changes and4source-binding extensions. One actual post-audit runtime smoke accepted, used byte-identical original evidence and bound all displayed quotes. No94-case generation repeat. Model/template/encoder/profile/Android/historical-byte protections passed. Host execution complete; candidate remains experimental, human semantic review/Android/fullM5–M8pending.
