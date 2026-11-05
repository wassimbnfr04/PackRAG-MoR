# PackRAG architecture review — 27 October 2026

## Scope and conclusion

Reviewed the v1.3 specification, durable status/decisions, relevant ADRs, host and
Android import/registry/retrieval/generation/UI paths, and recorded M4/M5 experiments.
This is a critical-path architecture review, not a claim that every repository line
has been formally verified. Original review base: commit
`7b3431c48fda6e88d8f2063d799c8203efe8b494` plus the preserved user documentation edits.
Counterexamples were run before the improvement fork; historical outputs remain
unchanged. Six synthetic checks used **zero native model calls and zero phone calls**.

The largest problem is product-contract mismatch: the current Android path is a
single-turn evidence-only quotation tool, whereas the owner wants a small general
assistant with optional external expertise. Signed transport is not the cause of
the demonstrated generator's semantic errors. Removing publisher signatures can
improve developer workflow but cannot repair incorrect application of source rules.

The signed-pack/immutable-evidence foundations are useful. A full rewrite is not
justified by this review. Priority should go to contract alignment, candidate
admission and isolation, evidence completeness, source-faithful generation and
mobile usability. Domain-specific law metadata should become optional pack data.

## Confirmed counterexamples

Exact inputs, fixtures, code hashes and results:
[probe code](../artifacts/architecture-review/2026-10-27-0001/probes.py),
[results](../artifacts/architecture-review/2026-10-27-0001/results.json).
Embeddings, tokenization and generation in these probes are deliberately synthetic.
The actual archive/signature/SQLite/retrieval/selection/output code was used where
stated. These checks establish reachable software behavior, not model failure rates.

| Check | Actual observation | Interpretation |
|---|---|---|
| Weak first non-exact candidate, stronger qualifying second candidate | Both marked irrelevant; strong candidate alone is relevant | Legacy admission is order-sensitive and only examines one non-exact candidate |
| No active pack | `NO_ACTIVE_PACK`, no generator call | General conversation is blocked by application policy |
| Relevant inspection instruction plus irrelevant gardening passage | Both selected; deliberately supplied literal gardening answer becomes `ANSWER_ACCEPTED` | Copy/citation correctness does not enforce question relevance |
| Valid English pack plus unrelated valid Arabic pack without eligible English rendering | `NO_ELIGIBLE_GENERATOR_REPRESENTATION`, no generator call | Unused candidate representation can abort the whole question |
| Arabic research policy with a verified legacy pack | `UNSUPPORTED_RETRIEVAL_COMPATIBILITY` | Current policy is globally homogeneous rather than composable across active pack profiles |
| Useful selection fills chunk cap; later unresolved conflict in candidate pool | `LEGAL_CONFLICT_UNRESOLVED` | Conflict bundle processing precedes checking whether the extra candidate is needed; applicability is not represented in this interface |

The gardening answer was supplied by a test double; it was **not emitted by LFM**.
The conflict probe does not establish that an actual applicable conflict should be
ignored. Its implication is to distinguish necessary conflicting evidence from
unneeded candidate-pool entries before deciding the answer must be blocked.

## Prioritized findings and improvements

### P1 — No optional-pack assistant mode

`product/packrag/runtime.py:53` and Android `ProductSession.kt:90` return before
generation if no pack is active. Generator startup also requires the embedding
assets. Simply deleting the return would leave incompatible prompts, mandatory
citations and provenance rules. This is a revised-requirements gap already accepted
in ADR-009, not proof that the model cannot greet or converse.

Implement separate explicit general-model and pack-grounded answer contracts.
Normal chat should require only generator assets. A query specifically asking what
a manual says must disclose missing evidence rather than silently substitute a
model guess. Test no pack, relevant pack, irrelevant pack and explicit-source
requests. A routing decision need not itself require another model call.

### P1 — Chat presentation has no conversational memory

`ChatPresentation.kt` keeps twelve completed display turns in memory.
`PackRagViewModel.ask`, host `generator.py` and Android `LlamaGenerator.renderTokens`
still construct independent requests with one system/user message. The native
runtime clears query memory. Previous displayed answers do not become model context.
ADR-003 explicitly chose this earlier scope; it does not meet the revised expectation.

Add bounded history, durable conversation state if required, and follow-up query
resolution. Preserve per-turn source identities. Do not treat an earlier model
answer as authoritative pack evidence. Test pronouns, corrections, pack changes and
source ownership across turns, not only whether bubbles remain visible.

### P1 — Production output is constrained to quotation, not explanation

The Android session explicitly selects `QUOTES`. `generation_policy.py` derives
literal units from physical source lines and constrains numbered output to those
units. This gives exact copying, but cannot reliably deliver the requested reasoning,
case application and novel explanation. Host grounded/structured experiments are
separate and have not passed their quality gate.

Keep quotation as an explicit fallback or extract mode. Promote an explanation
profile only after source-based evaluation of correctness, completeness and citation
support. Grammar validity is not semantic validity. Existing UI guidance already
states that output acceptance does not prove truth; retain that honesty.

### P1 — Relevance admission and selection disagree

`relevance.py:20` and `RelevanceGate.kt:8` examine only the first non-exact candidate.
Meanwhile legacy `runtime.py:92` and Android `PackRag.kt:55` pass the whole candidate
pool to prompt selection when any candidate is relevant. A later qualifying source
can be rejected while an irrelevant source is included. The two probes above
demonstrate both behaviors.

Version a candidate-wise gate and pass admitted candidates plus explicitly necessary
companions to selection. Never equate a global RRF position with calibrated
answerability. Preserve conflict/qualification closure. The newer Arabic host path
already addresses portions of this; it is not yet the Android product behavior.

### P1 — An unrelated pack can break a valid request

`prompt.py` freezes representations for the whole candidate pool before selection;
`representations.py:27` can fail for missing eligible translation. The reproduced
English question is blocked after activating an unrelated Arabic pack. The Arabic
research policy also rejects a mixed legacy/new active pack set globally.

Determine relevant/applicable pack evidence before imposing generator rendering
requirements. Make compatibility decisions explicit per pack and report exclusions.
Do not hide a missing qualification or incompatible pack that the user explicitly
requested. A regression must demonstrate that adding an unrelated pack does not
change a previously valid answer into a global failure.

### P1 — Mandatory qualifications are recovered too late

`parent_evidence.py` can expand only from admitted candidates. Missing members and
over-budget parent groups remain partial. `evidence_structure.py` validates signed
annotations and companion closure, but required companions absent from selected
chunks cause rejection; it cannot recover them from the full pack at that point.
Four chunks and a fixed evidence budget can exclude a needed exception or condition.

Plan complete evidence bundles before final budget allocation, with explicit bounds
on companion retrieval. Keep canonical spans, source hashes and ordering. Role tags
are data, not an entailment proof or permission to suppress warnings automatically.
Test inclusion of a rule with its exceptions rather than only Recall@K of its article.

### P1 — Budgets are rigid and duplicated across layers

The original profile is 2,048 context / 512 generated tokens. The product quotation
profile is 3,072 / 1,536 with 1,536 prefill and 1,200 evidence tokens. Python, Kotlin
and JNI hard-code matching limits. Separately, the embedding profile permits only
512 input tokens. Longer chat input can fail retrieval independently of LLM capacity.

The installed GGUF declares 128,000 context tokens; the current upstream model card
describes approximately 128K. That does not mean a phone should allocate its maximum.
Define one validated, versioned budget contract for system prompt, question, history,
evidence, reasoning and answer. Separate retrieval-query input from chat context.
Measure a larger profile before promotion. The recorded reasoning-budget experiment
already shows that more thinking tokens alone did not fix MSA faithfulness.

### P2 — Legal concepts are global product controls

Date, jurisdiction and current-law fields are present in the generic query/UI path.
They have legitimate uses for some packs, but should not define the core repair or
general-assistant workflow. This reflects the original v1.3 specification and is
now superseded by the owner's domain-neutral vision and ADR-009.

Use optional pack-declared applicability facets. Preserve source versions and
conditions where meaningful; do not discard all temporal metadata merely because
the user does not want a legal search interface.

### P1/P2 — Functional Android acceptance is not usable response latency

The recorded M4 native repair guide took 559,302.6 ms (about 9.3 minutes). That was
a functional run, not a controlled throughput or thermal benchmark. The JNI returns
the full emission at the end; the UI waits. A new host measurement cannot establish
phone speed. CPU thread/backend choices are software configuration, not permissions
that allow an app to take unrestricted hardware resources.

Measure prefill, reasoning, final generation, warm/cold loading and memory separately.
Provide progress/cancellation and a deliberate foreground/background lifecycle.
Do not stream unvalidated text as an accepted grounded answer. Session-only state
and ViewModel jobs do not guarantee recovery after process death. Android documents
that ordinary asynchronous work has lifecycle limits; choose an appropriate task
mechanism rather than blindly putting interactive inference in WorkManager.

### P2 — UI refresh revalidates all installed packs

`PackRagViewModel.state():74` calls `registry.overview` for every installed version.
`PackRegistry.overview:154` calls `withVerifiedInstalled:232`, which stages the archive
again and hashes installed payloads. This also includes inactive versions. The
behavior is confirmed from code; its time/memory contribution has not been measured.
It is not established as the cause of the nine-minute guide.

Separate cheap display-state refresh from authenticated inspection. Cache only
immutable, identity-bound metadata under a defined custody/invalidation policy.
Retain validation at install, activation and relevant integrity boundaries; do not
replace it with an unauthenticated database label.

### P1 — Evidence does not yet establish the desired MSA expertise gain

Latest MSA development comparison: 4/8 adequate supported answers with a 256-token
reasoning cap; 3/8 with 1,024. Higher-cap reasoning ended naturally, but qualification
errors remained. In matched translated generator diagnostics, English achieved 5/8
fully adequate and French 6/8; French's main requested facts were 8/8, with citation
defects preventing a full pass. These were assistant-reviewed development cases,
not independent expert approval or complete English/French retrieval measurements.

Existing controls and pilot measurements are useful, but the final profile still
needs a matched comparison: model-only, complete supplied evidence, actual retrieval.
Keep question/language/country/date and budgets comparable. Separate article/unit
recall, admission, condition completeness, answer correctness and citation support.
Include unrelated-pack and unsupported cases, then fresh independent review. MSA
remains required; Darija is outside the agreed acceptance scope. Thousands of
software assertions cannot substitute for this quality gate.

### P2 — Authoring and configuration need a clearer supported path

The simple legacy `kpack_builder` build command emits a synthetic fixture; richer
development packs depend on research helpers. Owner-provided final content still
needs a generic, documented build/validate/import workflow. A signature proves
publisher identity, not review quality. The new developer import milestone removes
key-management friction without pretending arbitrary PDFs are ready-made packs.

Profile identity and capability rules are duplicated in Python/Kotlin/JNI, with
some Python dispatch based on module-name strings. Keep exact pins for reproducibility
but centralize the validated contract and require parity. Maintain one short current
status/capability matrix: the old M4 final-gate document still contains running/pending
rows, while later status reports completion. Preserve history under an explicit
historical heading instead of leaving old next-action statements looking current.

## What should remain

- Data-only packs, safe extraction, payload/database/index integrity and compatible
  embeddings. Removing these would create crashes or misleading retrieval.
- Immutable source identities and evidence snapshots, per-answer citation ownership,
  atomic activation/deactivation and rollback.
- Simple hybrid sparse/dense retrieval until measurements justify more infrastructure.
- Actual-model and cross-platform tests, proportionate to the change; immutable failed
  outputs and explicit separation of contract acceptance from semantic correctness.
- Clear distinction between signed authenticated content and unsigned developer input.

Missing weights, SDKs and private signing keys in a public source repository are
not architecture defects. Distribution bootstrap/wrapper work already exists. This
review found no reason to download another model or expand the corpus before fixing
the demonstrated pipeline problems and measuring the remaining generator limits.

## Research consulted

- [ALCE](https://arxiv.org/abs/2305.14627) motivates evaluating correctness and citation
  quality separately; it does not provide a perfect automatic truth test.
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) shows why larger available
  context alone need not make relevant information reliably usable. This is general
  research, not a direct measurement of this installed LFM artifact.
- [RECOMP](https://arxiv.org/abs/2310.04408) supports studying focused/compressed
  evidence. It does not establish that our untrained two-call selector will work;
  the existing pilot did not pass.
- [Granite multilingual R2 card](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2)
  documents multilingual embedding capabilities and a longer upstream input window;
  local profile limits and real Arabic retrieval quality still require validation.
- [Android background-work guidance](https://developer.android.com/develop/background-work/background-tasks)
  distinguishes lifecycle-bound asynchronous work from longer-running task mechanisms.
- [Liquid LFM2.5 card](https://huggingface.co/LiquidAI/LFM2.5-2.6B) documents model context
  and generation guidance. Changing sampling or context is an experiment, not a
  guaranteed repair for the demonstrated qualification reversals.

## Implementation sequence

The owner subsequently prioritized a separate copy and easy developer import.
That is I1/ADR-016, not a declaration that the audit findings are fixed. I2 addresses
admission/isolation; I3 the optional-pack conversational contract; I4 measured answer
quality; I5 Android integration/usability. See `PLAN.md`, `STATUS.md`, `DECISIONS.md`
and `DEVELOPER_IMPORT.md` for implemented changes and the exact security tradeoffs.
