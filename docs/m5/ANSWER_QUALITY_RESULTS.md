# Structured answer-quality comparison: software passed, quality pilot failed

25 October2026. Experimental host work on `codex/answer-quality-small-pack`.
No candidate is recommended or promoted. These results do not establish legal
expertise, independent approval, fresh-development accuracy or Android readiness.

## Scope and immutable inputs

The owner authorized one structured answer call versus selection followed by
structured explanation, using the same frozen LFM2.5 GGUF, official template,
pinned native Windows CPU research runtime and Granite encoder. No download,
corpus expansion, Android change, publication or new architecture/model occurred.
Existing profiles remain unchanged. The owner's edit in `M5A_RESULTS.md` remains
untouched and must not be included in a task commit.

`artifacts/answer-quality/inputs-0003` contains a newly signed DEVELOPMENT fixture
with41annotations over the same9articles/11chunks. Its `knowledge.sqlite` hash is
`299a442922f067655342e7c4af676817271a013be715f2497a5320e557b3957b` and
`dense.kdx` hash is
`9340402ac88c880214bcb57c0bc64742105df4d4e582c74a5d2e1ad7c9c54e38`:
both identical to the original fixture. The new pack hash is
`a4606fc59f79c86393e250f3b87d3c64b29478a61ce14f0ca7b92c1be803f386`.
Only the development public key is saved. There is no independent annotation
or legal review claim; the source spans/hashes and signed relationships are
mechanically validated, while their semantic adequacy still needs review.

## Implementation

ADR013 records the design. Internal question parts retain exact original text
and Unicode scalar offsets. Explicit request separators create at most4parts;
the remainder is retained, not silently discarded. A single unsplit question
cannot acquire a model-invented missing topic. Models emit claims with known Q
and B IDs plus missing Q IDs. The application appends references only from those
emitted B IDs and renders a localized missing message quoting actual Q spans.
It never rewrites a generated claim or manufactures an evidence citation.

Annotations retain canonical chunk identity, offsets, source-span hashes, roles,
applicability groups, source-bound scope phrases, order and required companions.
The generic compiler closes mandatory relationships and refuses absent or
unadmitted companions. It does not encode Moroccan legal rules in runtime code.
Roles never trigger automatic warning suppression. Without annotations, complete
declared source groups are retained; unknown multi-chunk source order rejects.

Source spans appear once in a compact catalog, and bundles reference complete
companion closures. If catalog overhead exceeds the unchanged budget, an
explicit diagnostic permits complete-group rendering instead, never source
clipping. None of the8pilot runs needed that fallback. No pilot needed the
invalid/empty-selection fallback either; its integration contract was tested.

Root generation policy remains immutable. A emits at most1536tokens with a256
reasoning budget. B selects with384/128 and explains with1152/256, at most2calls
and1536combined emitted tokens. Context3072, prefill1536, evidence1200 and4chunks
remain unchanged. The actual pinned native sampler controls reasoning; no fake
closing tags, template edits, recursive retry or self-approval call are used.
Guards surround each phase: active identities/manifests, live rows, annotation
hashes, runtime policy and generator identity. Unknown references, invalid JSON,
missing coverage, bad quantities/identifiers and incomplete output reject.

Contract checks do **not** establish semantic completeness, category/polarity
correctness, entailment or MSA fluency. Script detection distinguishes Arabic
from English, not Darija from MSA. Formal Q coverage can still consist of a
non-answer. An authenticated citation can still fail to support its claim.

## Validation and retained failures

1. Captured16,440protected historical/config/Android/owner-edit file hashes before
   changes. The pre-change baseline matched its1,343passing-test source hashes.
2. First input preparation failed on a strict-zip length mismatch; retained
   `inputs-0001`. A first annotation fixture was produced in `inputs-0002`.
   Source-bound scope checks then exposed Arabic prefix mismatches; corrected
   the annotation phrases and created final `inputs-0003`, without overwrites.
3. An ordinary sandbox attempt could not create the verified temporary pack on
   Windows. Reran local fixture checks with normal temporary-directory access.
   This was an environment permission failure, not a model result.
4. Initial integrated test helpers supplied the wrong synthetic jurisdiction
   and used `tokens` instead of the existing `emitted_tokens` field. Corrected
   both before any native pilot. All failed test logs remain in new locations.
5. Initial full suite:1,376passed. Added conservative unknown-part/order, source
   mutation, phase-policy and truncation checks. Final full suite: **1,380passed,
   0failures/errors/skips**,43.17seconds, in `final-regression-0001/junit.xml`.
6. Ran8seen-case comparisons, one case per invocation and source review before
   continuing that candidate. This used **12actual completion requests**, with a
   durable ledger ceiling38. No hidden generation or model judge was used.
7. B/P04originally accepted a literal question echo. Preserved that result and
   source revision, added a generic exact-echo rejection, and replayed the saved
   final with **0new inference calls**. The replay now rejects it. This does not
   catch every paraphrased request or repair the model's explanation ability.

`pilot-revision-1-source` preserves the pre-echo implementation, and each native
run has a frozen source/config/input manifest. Later hardening did not change
the generation prompts or budgets. First P01phase counts are retained in the
result diagnostics; subsequent runs also have direct final-only native emission
audits. No private reasoning text is persisted.

## Source-based pilot review

These are assistant judgments against the supplied canonical sources, not an
independent reviewer, automatic entailment score or comparison against target
answer strings. Correctness, completeness and citation support were assessed
separately. Exact final JSON, rendered answers, phase selections, source text,
original saved baseline output and detailed notes are in
`artifacts/answer-quality/review-0001/ANSWERS_FOR_REVIEW.md`.

| Case | A: single call | B: two calls |
|---|---|---|
| P01notice categories | Wrong equal-period conclusion, English; rejected | Correct direct no and2vs8days under the question premise; adequate, repetitive |
| P04favourable maternity provision | Contradictory interpretation, English; rejected | Literal Darija question echo; originally accepted, now rejected on zero-call replay |
| P06sector/polarity | Correct core distinction, English; rejected | Correct opening; second tail unsupported by emitted non-agricultural bundle; inadequate |
| P07seniority plus unavailable net salary | Completed Arabic but wrong bundle binding and missing-part handling; rejected | Misassigned question parts to provisions, echoed requests; rejected |

A has **0/4adequate accepted answers**. B has **1/4**. Original contract states:
A0accepted/4rejected; B3accepted/1rejected. After replaying only the exact-echo
contract, B has2accepted/2rejected; this is **not**2correct useful answers.
One remaining accepted answer has a citation-support defect. No clear materially
false accepted numeric/legal conclusion was identified; that narrow observation
does not make the accepted source-support defect acceptable.

P01Bimproved on the saved invented-gap baseline. P07no longer exhausted the token
cap, but neither candidate delivered an accepted complete partial answer. All
twelve native phase outputs ended normally; fixing exhaustion did not fix meaning.
The table reports measured failures instead of redefining success as valid JSON.

## Actual host cost

Counts come from actual emitted token IDs; the reasoning partition **includes
the closing reasoning token**. A partitions were257each for a256budget. B's
selection/explanation partitions were129+257=386each. These are within the
verified sampler's closing-token allowance. Total counts include reasoning,
final JSON and terminal tokens, not just user-visible prose.

| Candidate /4cases | Calls | Reasoning partition tokens | Total emitted tokens | Sum host generation wall time |
|---|---:|---:|---:|---:|
| A |4|1,028|1,834|88.18s|
| B |8|1,544|2,045|119.21s|

Per-question integrated host latency was A16.01–33.64seconds and
B23.92–35.04seconds. Generation timing sums actual completion wall time including
prefill; integrated timing also includes embedding/retrieval/orchestration.
Neither includes owned-server startup, weight hashing or fixture loading outside
the query. Eight CPU threads, one request at a time, CPU research binary; no GPU
speed or phone performance inference. These are one-shot observations on4seen
cases, not a hardware benchmark distribution. Quality is not equivalent, so the
cheaper-candidate tie-break cannot select A.

## Gate decision and remaining work

`pilot-decision.json` holds both candidates. B is comparatively better, but its
1/4adequacy and known explanation/source-support defects do not justify a winner
recommendation or dependent testing. The10new DEVELOPMENT questions were frozen
before inference but remain **unexecuted**. Their7/8supported and2/2unsupported
development gate is **not measured**, not failed or passed by extrapolation.
The2actual repair scenarios and2scope-matched model-only controls are also held;
do not claim measured domain neutrality or a model-control gain from this pilot.
The blank8-row independent review sheet remains pending. No candidate was
promoted, no Android readiness was claimed, and no new corpus was collected.

Remaining demonstrated defects: single-call language compliance; selecting the
right provision for each real request; producing an explanation rather than
echoing request data; preserving sector scope in every claim; binding each
claim to evidence that actually supports it; and using missing IDs for the
unsupported part. Structural/quantity checks cannot solve these by themselves.
Report these failures before proposing another architecture or model.

The research motivated testing, not success expectations:
[RECOMP](https://arxiv.org/abs/2310.04408),
[Grammar-Aligned Decoding](https://arxiv.org/abs/2405.21047), and
[ALCE](https://arxiv.org/abs/2305.14627). No compressor training, GAD sampler or
ALCE benchmark implementation was claimed here.
