# LFM3 answer-quality reassessment at4096tokens

2026-10-28. Experiment complete. Quality/promotion gate FAILED.

## Result

More output room substantially improved COMPLETION. It did not establish reliable
source interpretation. Among the11matched questions, completed answers increased
from4/11 at2048total output to9/11 at4096. Across the full12case higher-budget
cohort,10/12finished. The additional unpaired FR01finished but was materially wrong.

Of10supported questions,4have clear correct complete requested rules under the
source-based assistant review. Only3meet the stricter whole-answer semantic review;
one otherwise correct rule explanation adds an unverified temporal assertion.
Three supported responses contain material errors, one is ambiguous/conflicting,
and two never finish. Both unsupported questions correctly identify missing
limitation-period information; the Arabic one adds a poor unasked factual summary.

These are seen development cases and assistant judgments, NOT independent legal
approval, a representative language accuracy score or a production acceptance.

|4096cohort|French|MSA Arabic|
|---|---:|---:|
|Supported questions|5|5|
|Clear correct complete requested rules|2/5|2/5|
|Strict whole-answer semantic adequacy|1/5|2/5|
|Supported responses unfinished|2|0|
|Ambiguous/conflicting completed response|0|1|
|Unsupported request correctly identified as missing|1/1|1/1|

Semantic adequacy here checks requested coverage, source fidelity and applicable
conditions. Citation FORMAT and numeric/provenance guards are scored separately.
It is not enough for an answer to finish, quote a number or display a known ID.

## Controlled procedure

- Same official LiquidAI LFM3-1.7B QAD-Q4_0 GGUF and unedited official thinkingON
  template as the earlier experiments. Exact hashes/revisions are preserved in the
  parent model manifests and this run's source capsule.
- Same b11960 Windows CPU runtime,8threads, no GPU. Same sampler:temperature0.1,
  top_k50, repeat_penalty1.1, repeat_last_n64, top_p1, min_p0, seed0; no grammar.
- Total generated ceiling4096, including private reasoning AND final/terminal
  tokens; context6144. Input remains<=1024, with unchanged evidence/selection limits.
  There is no separately forced reasoning cap. Actual native settings, emitted
  token partitions, EOS and input/output truncation are checked.
- Actual Granite encoding, retrieval, existing development admission and atomic
  selection were rerun for ALL12questions. Selected source identities/hashes and
  system/user messages matched the earlier frozen actual-retrieval results exactly.
  All12passed BEFORE any new completion. No gold article IDs or manually chosen
  passages were supplied to retrieval.
- Changing total output also requires context headroom. This compares practical
  profiles, not a factorial separation of context allocation/numeric implementation
  effects. No prompt, evidence, model or sampling repair was introduced mid-batch.

French sources are the existing nine complete owner-supplied articles. Arabic uses
the existing Arabic fixture, with a different article231age boundary. Each answer
is judged against its actual source snapshot, not certified current Moroccan law.
French STRICT under18 must not be substituted for Arabic inclusive18 or vice versa.
No new corpus, model download, Android call, app/default change or publication.

This is a retrieval-to-generation host diagnostic, not full APK/PackRAG.answer
acceptance. No phone performance is inferred from these host timings. The earlier
owner clarification about phone use remains recorded in the separate phone report.

## Cases and allocation

French:FR01probation,FR02maternity/favourable terms,FR12agricultural hours/partial,
FR14seniority/limitation-period partial,FR15strict age boundary,FR16unsupported
limitation period. Arabic:NR02probation,NR04maternity/favourable terms,NR11nonagri
hours,NR12agricultural hours/authority,NR14inclusive age boundary,NR16unsupported
limitation period.

Exactly10NEWcompletion requests were made. Two earlier4096host results,FR12andNR14,
were reused with matching actual prompt hashes, settings, device, input count,
record/capture hashes and fresh retrieval verification. They were not regenerated
or presented as fresh observations. FR01has no usable2048baseline because its first
recorder lost that final; no baseline is reconstructed.11comparisons remain paired.

All four answers that had ALREADYfinished under2048(FR16,NR02,NR11,NR12) are
byte-for-byte unchanged at4096. That equality is a comparison of two actual outputs,
NOT an answer-string acceptance criterion. Their correctness comes from source review.

## What improved and what did not

|Case|2048|4096|Source-based result|
|---|---|---|---|
|FR01|Unpaired/lost|Finished3442tokens|Wrong waiting-before-trial interpretation and denial of shorter CDI periods.|
|FR02|Truncated|Finished2266|Correct qualified maternity answer; genuine improvement.|
|FR12|Truncated|Finished2538(reused)|Annual2496, no weekly figure, consultation correct; unverified en-vigueur2011 wording/protocol details remain.|
|FR14|Truncated|Still truncated4096|No completed partial answer.|
|FR15|Truncated|Still truncated4096|No completed age-boundary answer.|
|FR16|Finished|Identical1800|Correct abstention.|
|NR02|Finished|Identical1680|Still wrongly denies the shorter-period provision.|
|NR04|Truncated|Finished2372|Favourable clause quoted, but explanation/closing exception is ambiguous and potentially reversed.|
|NR11|Finished|Identical1014|Requested hours/daily limit/exceptions correct; citation FORMAT fails.|
|NR12|Finished|Identical1838|Annual hours/authority/consultation correct; citation FORMAT fails.|
|NR14|Truncated|Finished3136(reused)|Still changes18toover20 and returns the wrong1.5day category for THIS Arabic source.|
|NR16|Truncated|Finished3585|Correctly says the excerpt supplies no limitation period; extra eligibility summary is malformed.|

FR02 illustrates why the larger TOTAL ceiling matters: its natural reasoning closes
at2028tokens in both runs.2048leaves only20tokens for its final, whereas4096allows
the final to finish. Extra room did not force a different reasoning process.

NR02 demonstrates the separate semantic problem. It already stopped naturally at
1680tokens, including1437reasoning, and its wrong shorter-period conclusion remains
identical with4096available. More maximum room does not revise an already finished
answer. NR14also completes natural reasoning(2949tokens) and still misreads the
user's age and the supplied category. These errors cannot all be attributed to a
forced reasoning interruption or missing retrieval.

## Contract acceptance is not factual approval

FR01passes BOTH the citation-format and quantity/unit/provenance checks in this
harness. It nevertheless says the cadre must wait three months BEFORE trial and
wrongly denies analogous shorter CDI periods. The source describes the duration
OF trial and permits lower periods. Its known source ID and source-present numbers
do not establish the claim's meaning. This is a materially wrong contract-passing
answer, so promotion is rejected regardless of the improved completion rate.

OnlyFR01andFR02pass the combined positive-answer contracts here; one is materially
wrong. FR12passes citation format but fails quantity/provenance checks. All six
Arabic outputs fail citation formatting, often using bare/boldS1 or uncited
paragraphs. Some have adequate substantive content despite that rejection. We did
not add citations, rewrite claims or repair outputs to improve their scores.

All completed responses were reviewed for source meaning, requested points,
conditions/exceptions, unsupported additions and citation support. The Arabic
NR04closing ambiguity is explicitly marked for independent adjudication instead
of pretending it is an unambiguous correct answer. NR12's small extra omission of
crop-needs detail is consistently treated as nonmaterial for its requested scope;
the independent reviewer can disagree. The strict FR12temporal-support issue is
shown separately from its otherwise correct requested rule. Nothing is graded by
matching a predetermined answer string or a model judge.

## Interpretation and limits

The larger budget was useful:5additional matched responses finish, and both
unsupported requests now identify the missing information. Faithful explanation
remains the blocking issue. Necessary source text is present in the failures above;
the evidence/message snapshots match exactly. Retrieval noise still exists, such
as unrelated231context in the agricultural Arabic case, but it does not explain
the single-article probation or age failures by itself.

This experiment does not isolate model weights, quantization and source presentation
as separate causes. Unit IDs and temporal metadata remain possible distractions;
they were deliberately kept fixed here. It also does not test a full Labour Code,
new/fresh questions, independent reviewers, model-only controls or repair-domain
generalization. A passing contract is not proof of entailment and a development
review is not a calibrated checker. LFM3 is NOT promoted into the app.

Across the12evaluated4096records,31,863tokens were emitted;29,756belong to reasoning
including closing tokens or unfinished capped traces(~93.4%). This includes the2
reused records; it is not10new-call cost. Private reasoning text is never published.
Host mean wall was83.54s across French6and58.99s across Arabic6, descriptive single
runs with different questions/outcomes; these do not predict phone performance.

## Review files and validation

Working copy:C:/Users/Fkagf/Downloads/MOR CAPTSONE/PackRAG-Improved-2026-10-27.
Versioned folder:artifacts/improvements/lfm3-quality-4096-2026-10-28-0001/.

- ACTUAL_ANSWERS_AND_SOURCES.md:all12questions, actual2048/4096finals or explicit
  unfinished/lost outcomes, exact selected canonical sources and source hashes.
- assistant-source-review.json:separate judgments/notes anchored to each raw record.
- independent-review.csv:blank review fields for another reader; not fabricated approval.
- actual-retrieval-reverification.json:all12fresh retrieval/selection equality checks.
- frozen-before-inference.json and source-capsule/:conditions and code/data provenance.
- records.jsonl, per-caseJSON, native-final-capture files and native-calls.jsonl:
  raw final-only emissions, actual token/settings/timing data and10new requests.
- summary.json:paired completions, rule/strict adequacy, raw-output identity and
  the materially wrong contract-passing case. Reused donor paths/hashes explicit.

22focused reuse/transport contracts passed before inference. Final host regression
gate:1540passed,0failures/errors. The known-good software path remains intact;
semantic quality gate fails. All native jobs finished. No additional inference,
Android promotion or architecture implementation follows automatically.
