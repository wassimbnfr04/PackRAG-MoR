# PackRAG-MoR v1.3 implementation plan

L1–L4complete:20English/French calls,56cumulative, full1,400tests green. English
5/8fully adequate supported; French6/8with8/8requested core content correct and
two citation-binding failures. Both unsupported facts refused but F09fakeS1
prevents full source compliance. No product/default/pack/language promotion.
Source-based report, raw outputs and blank independent-review sheet complete.
MSA remains required capstone scope; English/French retrieval not measured.

Authorized English/French diagnostic (ADR015): L1faithful development translations
and critical-boundary tests; L2freeze20matched prompts; L3run10English/10French
at1024reasoning/2048total with fixed native settings; L4source-based review,
comparison with the existing MSA1024cell, independent blank worksheet and audit.
This is a separately authorized20call allocation, cumulative56including prior36.
MSA remains required product scope; no automatic language/product promotion.

E1–E4complete:20new/36combined MSA diagnostic calls; all8supported required
article sets selected. 1024removed forced reasoning closure (10/10natural) but
did not pass source-fidelity gate. Strict supported adequacy256:4/8,1024:3/8;
empty-source generator probes hallucinated at both budgets, normal app admission
would prevent those calls. Final1,393software tests green. Keep production hold;
source-based report, exact outputs and blank independent sheet are complete.
No further generation, comparison model or corpus/Android work authorized here.

Authorized MSA diagnosis (ADR014): E1budget/end-state contracts; E2freeze current
retrieval/admission/selection and both prompts for10frozen MSA questions;
E3run20paired256/1024reasoning calls with identical Arabic instructions/evidence;
E4source-based review and final preservation/regression report. Common2048output
cap and<=1024prefill fit3072context. Prior16calls remain immutable; total<=36/38.
No production acceptance, fresh-question tuning mid-batch, sampling/model change,
corpus expansion, Android or publication. Preserve both existing user doc edits.

Current required-language scope: MSA questions -> MSA answers. Owner explicitly
excluded Darija as too ambitious. Previous mixed-language pilot results remain
immutable exploratory evidence; no Darija quality gate applies to the capstone.
Next evaluation proposal must separate MSA-only results and account for forced
reasoning closure. Existing10frozen questions are already MSA. No additional
inference, corpus expansion or product rewrite is started by this scope note.

Authorized follow-up: D1freeze4seen questions and identical complete canonical
source passages; D2plain prompt/free prose using unchanged native settings;
D3source-based correctness/completeness/citation review and comparisons against
saved A/Boutputs. Maximum4new calls (16combined including prior12). Acceptance
for diagnosis: exact input/source identity, unchanged sampling/budgets, final-only
output preservation, no automatic answer acceptance. This does not promote a
profile or authorize fresh/Android/corpus work. Relevant harness tests first.

D1–D3complete:4calls, original questions/sources and native settings verified.
All4EOS, no truncation;3Arabic outputs, main content improved but source-fidelity
defects persist. No profile promoted; prior quality hold remains. Final1,385tests
green. Exact per-case findings and open configuration variables are documented
in PLAIN_INTERFACE_DIAGNOSTIC_RESULTS.md. No additional calls authorized here.

Active answer-quality milestones (ADR013): Q1signed exact-span annotations and
anchored structured contracts, unit/interface/regression acceptance; Q2one/two-call
integration with immutable phase/source/budget checks and real pilot; Q3review
seenP01/P04/P06/P07, hold any candidate with materially wrong accepted output;
Q4onlypassingwinner→10frozen new DEVELOPMENT cases+2repair+2scope-matched controls;
Q5local evidence/audit/results and pending independent/Android gates. Maximum38
planned native calls, no unbounded retries. Corpus expansion remains stopped.

25October2026 checkpoint: Q1/Q2software implementation complete, final1,380tests
green. Q3four-case A/Bnative pilot complete but QUALITY FAILED: A0/4adequate,
B1/4adequate;12calls. Q4HELD: no winning candidate, no fresh/repair/control calls.
Q5local report, exact outputs, assistant reviews and blank independent sheet are
complete. Report remaining quality failures before any new architecture/model;
do not present unfinished Q4or independent/Android acceptance as passed.

Current checkpoint: bounded product evaluation and report COMPLETE; usefulness
acceptance FAILED, so no dependent corpus scaling or default/Android promotion.
Final1,343 software tests passed;13actual batch generations on8questions/9articles.
Parser-only revalidation of8saved finals adds no new model results. Inspect
docs/m5/M5B_RESULTS.md and exact outputs before choosing the next generation/
source-faithfulness revision. Retain all failing cases as SEEN regressions, never
heldout results. Resolve misleading scope, spurious gaps and generation exhaustion
before broad content work. Independent review and all Android gates remain pending.

OWNER STEERING, 25 October2026: STOP corpus expansion/collection. Prove the
product on the existing nine-article pack first. Full-corpus packs,120-question
retrieval scaling and broad corpus review are DEFERRED by owner instruction.
The collection attempt already extracted/rendered the fixed589-article source;
it is retained as an unaccepted collection artifact, not indexed or promoted.
Do not execute corpus variants/workbench tooling or acquire further content.
Current bounded dependencies: passed Arabic/admission walking path → versioned
answer-contract repairs → small fresh actual-model product evaluation against
existing source text → case-by-case correctness/completeness/support review.
Preserve the old16seen cases for regression. Acceptance states are not accuracy.
Continue host-only; no Android/default promotion/publication or M5c roles.

Current M5b milestone sequence and explicit acceptance are recorded in
docs/m5/M5B_DESIGN_NOTE.md. Baseline1,137 passed. Dependencies: language contracts
→ small signed opt-in admission/runtime smoke → full-source verified corpus
and three representations → frozen split retrieval/calibration measurements
→ versioned output contracts → seen/fresh integrated model comparisons → final
audit/report. Relevant tests/regression must pass at every boundary; preserve
the working end-to-end path and all failed attempts. Independent held-out/legal/
currency review and Android are pending external/later acceptance, never invented.

25 October 2026 target-domain extension: completed actual Moroccan Labour Code
host pilot, nine official 2021-edition Arabic articles / 16 frozen questions /
35 actual model generations. Fixture/provenance contracts and 1,137-test full
regression passed; exact outputs and assistant review are retained in
docs/m5/LABOUR_CODE_PILOT_RESULTS.md. This is limited development evidence,
not completion of the legal builder, final owner pack or legal accuracy gate.
Do not promote the current profile: Arabic quantity-word contradictions,
rule scope, incomplete answers, numeric/reference false rejections and
uncalibrated natural-query admission remain unresolved. Any next revision must
preserve these original results, test the affected contracts and integrated
runtime, then use fresh cases and independent human/legal review. Supplied-
reference diagnostic success cannot replace retrieval/admission acceptance.
The proposed two-call selection/explanation and role schema are not implemented.
No Android/default/publication change is authorized by this pilot.

Current development: M5a host-first execution finished on 24 October 2026.
H1/H2 immutable profile/contracts and actual English walking path passed;
H3 signed canonical Arabic/parent evidence passed; H4 frozen 40-case paired
comparison plus controls/integrated checks finished; H5 bounded audit repairs,
54-final revalidation/one actual source-binding smoke and 1,133-test full regression
passed. See docs/m5/M5A_RESULTS.md. Model semantic/usefulness failures remain;
the experimental profile is not promoted. Human review and all Android
port/parity/UI/native/physical gates are pending. QUOTES remains product default.
This is not completion of full M5–M8 or ADR-009 general-chat/routing work.

The following M4 plan text is retained as closure history, superseded for current
execution state by the paragraph above and STATUS.md.

Current phase: M4 validation complete; exact public checkpoint pending. Actual ARM native, primary app guide/source/visible diagnostics, reviewed original images, matched compiled nondevelopment policy, verified debug restoration and owner/historical/source auditsPASS. No requiredM4 functional test remains. Commit and verify the explicit public whitelist, then proceed toM5 software. Original optional emulator remains undisturbed on0119 and its frozen source capsule; no emulator pass inferred. Final owner packs excluded; no full-project completion claim.

Scope: implement the full RAG system and mobile app incrementally. Final owner knowledge-pack content is excluded; signed synthetic/sample testing packs are authorized. Preserve all historical MoR/SmolLM2/LFM/KPack/phone outputs and unrelated changes. Owner authorized the separate versioned runtime revision; literal v1.3 remains a reproducible baseline. Necessary affected tests only; use emulator for suitable UI/policy checks and actual phone for native/physical acceptance. Mobile data remains on. No global font/radio/security/RAM/governor changes or destructive owner-data reset.

## Shared completion rule

Each milestone needs relevant unit tests, format/interface contracts, adjacent integration, regression coverage and an actual end-to-end smoke whenever runtime changes. Preserve question → verified active KPack → retrieval → evidence admission → selection → pinned LFM2.5 → reasoning removal → output/citation validation → accepted answer or deterministic abstention. If validation fails, stop dependent progression, preserve originals, repair and rerun the affected gate. Correct → tested → integrated → measured → optimized. Architecture changes require evidence and ADR; routine decisions go in DECISIONS.md. Maintain STATUS/PLAN/full documentation and exact result/source/APK manifests. No milestone acceptance from compilation alone.

## Dependency-ordered remaining gates

| Gate | Depends on | Explicit acceptance |
|---|---|---|
| M4 primary app revision | Actual ARM quoted-native PASS,1054 Python regressions,99 Kotlin host contracts | Current primary factory uses pinned immutable policy; exact source/native/config/trust/no-INTERNET APK contracts pass. One actual complete fan guide from the chat; exact original source binding; visible emitted-token and captured-profile diagnostics; later NoActive cannot rebind olderS1; recreation/New chat and real deactivation; strict51 owner files unchanged. Original settled images and final-only semantic review pass. |
| M4F3 closure | U1/U2 and primary app revision | Authenticated installed-pack details/active identity/freshness; observed validation stages/safe failures/atomic prior preservation; consent/rollback/removal; date/jurisdiction/current-law; local assets/picker/cancel/restart; accessible narrow/large-font/source/diagnostics/recreation. Existing scoped results may be reused only with unchanged component/source identity and explicit coverage boundaries. Required changed-path regressions and current runtime/UI smoke pass. |
| M4F4 audit/checkpoint | All current M4F3 behavior verified | Matched compiled development/approved admission policy builds; no INTERNET/development bypass; relevant format/security/retrieval/tokenizer/generator/lifecycle/parity regressions; final source/APK/native/config/result identities; immutable historical/public-owner custody; privacy/no raw reasoning; full reproduction/compliance documentation and exact public whitelist checkpoint. No M4 completion/M5 advancement before acceptance. Matrix: docs/v1.3/M4_FINAL_GATE_MATRIX.md. |
| M5 software | Verified M4 | Repair-domain builder/provenance/licensing/structure-aware chunk/source-hash/build/signing/calibration interfaces tested on independently fixed synthetic/sample data. Relevant contracts/adjacent integration/regression and real pack/runtime smoke pass. Owner supplies final equipment content, permissions, human review and verified40-case development gold; sample schema calibration is not actual release calibration. |
| M6 software | M5 software | Legal builder/canonicalAR/FR/separateEnglish rendering/language-validity-authority-version/provenance/calibration interfaces and24-query language probes tested on sample data. Format/runtime/adjacent/policy/language smoke passes. Owner supplies real Labour Code content, redistribution and translation review/development gold. |
| M7 software | M4 + M5/M6 interfaces | PackBench split integrity/leakage rejection/sparse-dense-hybrid-graph ablations/same-evidence comparisons/coverage-accuracy/paired-statistics/reproduction validated on fixed independent samples. Original180 verified80development+80held-out+20system cases depend on owner real packs/gold; never invent held-out accuracy or approval. |
| M8 software | M4–M7 software gates | Concrete nondebug signed APK without INTERNET; pinned assets/desktop-phone golden and both-domain testing-pack E2E; controlled interactive cadence distinct from stress; measured phase-bound latency/tokens/memory/thermal/hardware-software bottleneck observations; physical acceptance/release hashes/reproduction/full documentation; exactly three verified public ZIPs≤500000000bytes each excluding weights/exports/private signing custody. Signing-certificate migration must preserve data; no uninstall/clear to force success. Final owner-pack content/licensing/review/calibration/gold acceptance stays separate. |

M0–M3/M4A–E/F1/F2 are verified; prior public checkpoint1d3e6916e8220249572f2409c8b37f27d6a88152. The owner requested consolidated remainingF3/F4 acceptance, while retaining local correctness/integration and stopping failed dependencies. Use old detailed plan snapshots and full durable logs for history; current guide integration plan and matrix govern remaining work.

## Device and evidence constraints

Request a fresh announced untouched window only when a prepared foreground test needs it. Current background native class requires no untouched screen; original phone class has completed. The old emulator test remains active after observer expiry, is not killed/reinstalled and retains its original APK/device inputs. Full old639 public-source capsule preserves its evidence independently of new working-tree changes. Late results must use that old source identity. Mobile data stays on; local/no-INTERNET is required, airplane-mode demonstration is not claimed.

Historical experiment outputs are immutable. New experiments use new versioned locations and retain failures/actual commands/settings/input hashes/caps/admission/selection/final-only results. KnownC02 missing6A, repeatedly inspected development comparisons and literal-unit/multi-unit completeness limits stay explicit. No native performance/peak-memory/visible-answer latency claim from functional samples. Final owner content is an external acceptance constraint, not a reason to stop independent authorized software work.

Documentation repair: implicitWindows cp1252 encoding failed during a durable-plan write. Current PLAN/STATUS were restored from verified results and the retained full implementation logs in explicitUTF8; historical result files were unaffected. Continue automatically until authorized software scope is complete or genuine user/external action is needed.

## M5a host-first (24 October 2026)
Owner authorizes host implementation/testing first; Android source, builds, tests and phone gates are deferred. Dependency order: H1 new immutable profile/validator/shared vectors + adjacent runtime contracts; H2 actual pinned English walking smoke; H3 signed schema1.1 Arabic + conservative parent evidence + actual AR smoke; H4 frozen synthetic paired generation/integrated evaluation and blank human review; H5 full Python regression/results/reproduction. Each gate requires relevant contracts, adjacent integration and real runtime smoke before dependent work. Keep old profiles, model/template/encoder and historical evidence unchanged. Current default remains QUOTES. See docs/m5/M5A_DESIGN_NOTE.md and ADR-010. Android parity/RTL/native/physical acceptance and ADR-009 routing remain pending.

## Labour Code domain pilot (owner requested actual articles)
Test current host profiles before deciding the two-call/roles redesign. Official Adala PDF consolidation2021-02-09 acquired and SHA-pinned; nine visually checked articles13/14/143/152/161/184/205/231/232 form11chunks.16fresh questions frozen before inference,4genuine model-only controls and3integrated runtime checks. Source edition only, not complete/current law or final owner pack. Paired profiles share actual selected evidence. Review meaning separately from numeric-format/citation failures; especially Arabic written quantities versus digits and partial questions. Source/fixture contracts4passed. Next: run frozen pilot, complete regression, read actual answers, write separate domain report. Android/default/historical outputs unchanged.
