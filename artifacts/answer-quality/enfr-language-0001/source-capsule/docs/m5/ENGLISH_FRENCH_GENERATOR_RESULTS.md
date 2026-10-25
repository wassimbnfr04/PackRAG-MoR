# English/French matched generator measurement

25 October2026. **French looked strongest on substantive content in this small
development batch. Citation support still prevents a full quality pass. English
also improved on several MSA failures, but retains substantive scope errors.**
No product language requirement, default profile, pack, retrieval implementation
or Android build was changed. MSA remains the owner's required capstone scope.

## Exact design and translation limits

Owner explicitly authorized measuring English and French after the MSA-only
diagnosis. ADR015allocates20new calls:the same10questions in English and French,
8supported including2partial,2unsupported. Prior36calls remain immutable;
cumulative observed count for this answer-quality diagnostic series is56.
This new allocation does not rewrite the earlier experiment's38-call ceiling.

Use exactly the source chunks selected in `msa-budget-0002`, in the same order
with the same source IDs. Questions, system instructions and complete passages
were translated by the implementation assistant before generation, with no
separate native/external translation-model or judge calls. All20prompts were
frozen before the first completion. Language order alternates by question.

These are **assistant-authored development translations**, not official English
or French legal texts or independently verified translations. Source-side review
and critical-phrase/digit contracts checked conditions, comparisons, quantities,
age boundaries and missing-information requests before inference. Such checks
do not prove perfect translation. Original signed Arabic text/offsets/hashes and
embeddings are unchanged; no new pack was built, indexed or installed.

For translated-source descriptors, `text` is the supplied translation.
`text_sha256` retains the original Arabic chunk identity, explicitly restated as
`canonical_arabic_sha256`; `translation_sha256` hashes the actual supplied `text`.
`canonical_arabic` stores the original source for side-by-side inspection. These
are diagnostic descriptors, not translated bytes claimed to be signed canonical
pack rows. Translation checks/review expectations never entered model prompts.

Same frozen LFM2.5GGUF, official template, pinned Windows CPU runtime,8threads,
1024reasoning/2048total/3072context, input<=1024/evidence<=1200/fourchunks,
temperature0/temperature-only sampler/repetition penalty1/seed0, no output grammar.
The existing MSA1024cell is the reference; no new Arabic call was made. No interim
tuning, retries, downloads, other model, corpus expansion, publication or phone use.

This tests generation from matched translated evidence, not English/French
retrieval or end-to-end product behavior. Original MSA admission/selection is
reused. F09has no admitted source and is an explicit empty-evidence refusal
probe; normal product admission would stop before generation. F10receives the
topical maternity passage but no financial data. No diagnostic is automatically
product accepted and private reasoning is never stored.

## Source-based findings

The assistant read every original question, supplied source and exact final.
Correctness, completeness, conditions, citations and target language are separate
judgments, not independent expert scores or target-answer string matching.

| Supported case | English | French |
|---|---|---|
| F01notice2vs8days | Adequate | Adequate; unasked weekly-pay comparison in summary |
| F02probation | Correct durations/renewal; wrongly asserts shorter CDIperiods are prohibited | Requested facts correct; shorter permission has noS2citation |
| F03user16vsminimum15 | Adequate age-only application | Adequate age-only application |
| F04favourable maternity | Adequate; preserves favourable direction | Adequate; preserves favourable direction; minor conjugation issue |
| F05breastfeeding | Correct start/pay; extra anytime permission omits employer agreement | Adequate, concise start/pay answer |
| F06sectors | Adequate agricultural annual/non-agricultural weekly distinction | Requested facts correct; extra comparative paragraph citesS1alone for an agricultural2496claim needingS2 |
| F07weekly rest + missing weekday | Adequate partial answer | Adequate partial answer |
| F08seniority + missing limitation | Main increment/cap/gap right; makes alternative younger-category rate additional | Adequate; preserves conditions,<=18boundary, increment, cap and actual missing part |

| Assistant review measure | English | French |
|---|---:|---:|
| Requested core supported points correct |7/8|8/8|
| Whole substantive content/conditions faithful, including additions |5/8|8/8|
| Fully adequate supported answer including citations |5/8|6/8|
| Requested unsupported financial facts correctly withheld |2/2|2/2|
| Whole unsupported response adequate including source IDs |1/2|1/2|

English F05/F08get the main requested points right but add an underqualified
permission or wrong category relation; those additions count against whole
answer fidelity. French F02/F06fail full adequacy on source binding, not wrong
requested numerical rules. Thus6/8fully adequate does not mean2French legal
conclusions were false, and7/8English core coverage does not mean7whole answers
were safe and faithful. Detailed per-case notes make borderline judgments explicit.

On F09both correctly refuse the contribution percentage, unlike the earlier MSA
probes which invented rates. However **both invent[S1]**for the empty-evidence
control notice despite no source ID being supplied. This is a citation/notice
attribution failure, not fabricated financial data. The normal app's correct
no-evidence gate prevents these calls entirely. On F10both refuse a precise
dirham amount and retain the favourable context without the MSA entitlement
reversal. No human/independent review or production approval is implied.

F02's shorter-than-above phrase crosses two chunks of one article. Segmentation
and relative-reference ambiguity can contribute to English's narrowing. The
excerpt does not establish a categorical prohibition, but this result does not
isolate weights from presentation. French's two supported-case citation failures
are documented separately instead of being described as failures to understand
the requested rule. Verified parent grouping/citation contracts remain possible
integration variables; neither was changed during this measurement.

## Comparison with MSA and actual cost

At the same1024reasoning/2048total limits, prior MSA had3/8fully adequate supported
answers and withheld1/2unsupported requested facts. English reached5/8and French
6/8fully adequate in this translated batch. This is a descriptive comparison on
familiar questions/source meanings, not a statistically established ranking or
pure intrinsic-language effect. Translation/prompt wording and tokenization
differ, and translations may resolve or introduce ambiguity. No independent
translation or legal review is complete.

| Per10questions | English | French | Prior MSA1024 |
|---|---:|---:|---:|
| Actual emitted tokens |6,439|6,823|7,561|
| Reasoning partition tokens |4,774|5,162|5,395|
| Natural reasoning closures |9|9|10|
| Forced reasoning closures |1|1|0|
| Final truncations |0|0|0|
| Summed host generation time |244.62s|270.93s|291.01s|
| Mean host generation time |24.46s|27.09s|29.10s|

F02hit the1024reasoning cap in both languages; all other calls ended reasoning
naturally. This is not an uncapped capability test. All20finals ended with EOS
and no final/input truncation. Reasoning partitions include the closing token.
Times include native prefill/completion/HTTP, exclude source verification,
translation preparation, retrieval, server startup and weight hashing. No TTFT,
repeated-run distribution, phone latency, RAM or energy result is claimed.

All20outputs were manually judged to use their requested language. Automatic
script detection labels both Latin languages asen; it cannot distinguish French
from English. Minor French grammar issues are recorded, and no independent
fluency score is claimed.

## Validation, evidence and decision

Seven translation/identity contracts passed before inference:age-boundary mutation
rejection, numerical scope, canonical identities/order, complete translated text
and keeping F09empty. Full regression: **1,400passed,0failures/errors/skips**,
37.87seconds. Full historical preservation passed at run end, critical input/code/
config checks per call. Both existing user document edits remain untouched.
No product runtime/default configuration/Android change or model promotion.

`artifacts/answer-quality/enfr-language-0001/` contains:

* `ANSWERS_FOR_REVIEW.md`:all20exact finals and actual supplied translations.
* `reviews/F01.json` through `F10.json`, `ASSISTANT_REVIEW.md`:separate judgments
  and distinctions between content, qualifications and citation failure.
* `cases.json`, `frozen.json`, `translation-review.json`:original Arabic/source
  hashes, exact translations, prompt tokens and pre-generation checks.
* `native-calls.jsonl`, `records.jsonl`, `measurement-summary.json`, `RESULTS.json`,
  `FINAL_AUDIT.json`:actual settings/counts/times, comparison and preservation.
* `independent-review.csv`:20blank rows; no independent judgment fabricated.

French is most promising on substantive reading in this batch; its remaining
supported-case issues are citations. English needs semantic qualification work
as well. Neither reaches the full>=7/8supported-adequacy gate plus fully source-
compliant unsupported handling. No profile is promoted. Good French results do
not establish an MSA solution or a French retriever/mobile product. No further
generation or product changes are authorized by this completed batch.
