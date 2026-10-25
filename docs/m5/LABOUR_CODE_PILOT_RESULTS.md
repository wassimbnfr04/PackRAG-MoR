# Moroccan Labour Code: actual-article host pilot results

Completed 25 October 2026 (Africa/Casablanca). This is a limited source-edition experiment using actual official Arabic legal text, not the final owner knowledge pack or current-law/expert approval. The prior repair results remain unchanged.

## What was tested

The Ministry of Justice Adala PDF is labelled consolidation dated 9 February 2021. Nine articles were used: 13/14 (probation), 143 (minimum age), 152 (maternity), 161 (breastfeeding breaks), 184 (working hours), 205 (weekly rest), and 231/232 (annual leave/seniority). The operative text was visually checked on PDF pages 13-14, 48, 50, 52, 57-58, 63 and 69. Articles 14 and 184 span two source chunks each: 11 chunks total. Original wording, including Arabic number words, was preserved with documented whitespace/footnote-marker normalization. No invented repair facts are used.

Official PDF: https://adala.justice.gov.ma/api/uploads/2024/09/05/%D9%85%D8%AF%D9%88%D9%86%D8%A9%20%D8%A7%D9%84%D8%B4%D8%BA%D9%84%20%D8%B5%D9%8A%D8%BA%D8%A9%202021-1725527879588.pdf

PDF SHA256: `853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af`. Dataset SHA256: `e56d49f490dfde00442f16acbeb83eafc7ff120e1eaf2bed72a76dbe37bbbd1e`.

Sixteen fresh questions and meaning-based source expectations were frozen before generation. They include lookups, comparisons, conditions/exceptions, two-article reasoning, partial questions, unanswerable information and natural Darija questions. Expected answer strings were not supplied to the model or used to accept outputs.

The same pinned LFM2.5GGUF, official template, llama.cpp build and Granite embedder were used. Current QUOTES/GROUNDED policies and token caps remain unchanged. The two-call/role proposal is not implemented or credited by this pilot. Source-edition questions use2021-02-09/MA/current_law=false in the unchanged typed API; no new global app date controls were added.

## Counts: records are not accuracy scores

Primary run: 39 records, 25 actual generations. Four model-only controls genuinely used the same model without retrieved documents, citation grammar or forced no-pack abstention. Three full-runtime checks produced one actual answer and two admission blocks.

| Automatic state across 16 questions | QUOTES | GROUNDED |
|---|---:|---:|
| ANSWER_ACCEPTED | 7 | 5 |
| QUOTES_ONLY | 0 | 3 |
| OUTPUT_REJECTED | 1 | 0 |
| INSUFFICIENT_EVIDENCE | 2 | 2 |
| NO_RELEVANT_EVIDENCE | 6 | 6 |

All ten questions that reached paired generation received byte-identical user/evidence messages across profiles. System/decoding contracts differ by profile. Arabic QUOTES is a research decoder comparator, not proof that the unchanged M4 Android app loads schema1.1packs.

Six questions were blocked before model invocation. Five had pre-frozen supporting articles: LC05/LC07/LC11/LC15/LC16. LC13 asks for an unavailable 2026 wage amount and has no supporting article in this subset. Never count a pre-generation block as a model abstention or hallucination.

## Why natural legal questions were blocked

The development pack declares UNCALIBRATED metadata. The current relevance gate admits its exact aliases only; it does not admit non-exact candidates even when sparse and dense search agree. For LC05, Article 143 ranked first in both with cosine approximately 0.898 but was not admitted. Arabic forms such as للمادة, بالمادة and المادتين did not match the fixture singular aliases; ordinary questions without article IDs also lack an exact match. This is policy/alias/calibration behavior, not absent source knowledge. No fake calibration or threshold relaxation was used.

## Separately labelled supplied-article diagnostic

Before further inference, a separate plan selected ALL source-supported blocked cases, not cases chosen by answer quality. Their already-frozen required official chunks were supplied directly to the generator under the same two profiles. No PackRAG.answer call, relevance=true override, alias repair or calibration change was used. This is provided-reference context, not production retrieval/admission success. The unsupported wage question receives no fabricated supporting context.

Ten additional generations across five questions. QUOTES: 3 accepts / 2 duplicate-output rejections. GROUNDED: 1 accept / 3 quote-only fallbacks / 1 duplicate-reference rejection. Overall: 35 actual generations across 49 primary plus diagnostic records. All original main inputs and records were preserved.

## Semantic findings, separate from machine acceptance

These are assistant readings of the source text, not independent human or legal-expert ratings. The machine-accepted GROUNDED set contains one clearly wrong/contradictory answer (LC03) and four answers whose core response is useful but whose scope, wording, citations or relevance need revision. No statutory accuracy percentage is inferred.

- **Accepted wrong quantity, LC03:** source says ثمانية أيام for the specified monthly-paid case. The answer states إثنا عشر يوماً and later ثمانية أيام. The actual end-to-end runtime repeats this contradiction. Digit-only numeric checks miss Arabic word quantities; numeral normalization alone would still not establish subject/condition/unit correctness in general.
- **Correct facts blocked, LC05 supplied context:** correctly rejects employment for the user-reported14-year-old under the supplied fifteen-completed-years rule. It falls back because14is a legitimate user fact absent from the source, not because the legal conclusion is wrong.
- **Useful legal explanation rejected, LC07 supplied context:** correctly explains daily half-hour+half-hour, paid working time, twelve months after return, independence from ordinary breaks and optional timing agreement. Four duplicate U1references cause rejection; quote-only baseline also repeats the complete paragraph and is rejected.
- **Partly correct but internally contradictory, LC11 supplied context:** source context recovers1.5days per complete5years and the30-day addition cap, unlike the model-only answer. But the final calls the increase unlimited and then limited. Numeric rejection also occurs because legitimate digit renderings differ from Arabic word quantities. Do not label the entire raw answer correct merely because some numerical values improved.
- **Question coverage, LC15 supplied context:** the accepted Darija response describes the twelve-month duration and other correct details but omits an explicit answer to whether the break is paid, a central part of the question. The accompanying original quotation contains the fact; the explanation still leaves the question incomplete.
- **Derived arithmetic, LC16 supplied context:** the response correctly selects two days/month for the reported17-year-old after six months, and explicitly derives12=2×6. This is transparent arithmetic from given facts, not an invented statutory constant, but it violates the existing no-calculation/source-token contract. A revised contract must distinguish source facts, user facts and checked derivations.
- **Scope, LC01/LC06/LC10:** the model misses the general shorter-period provision, weakens the more-favourable condition, or presents a conditional seniority cap as an unconditional leave maximum. Legal rule scope and exceptions need more than copied values and source IDs.
- **Partial answers, LC12/LC14:** supported leave/maternity information is often refused because the other requested CNSS rate/court deadline is unavailable. The correct behavior is a supported partial answer with a precise gap statement.

## Model-only comparison

| Case | Without supplied article text | With supplied article text |
|---|---|---|
| LC02 | Invented category/contractor definitions; did not give probation durations | Requested3category durations recovered, but protocol/irrelevant-text issues remain |
| LC05 | Minimum-age core answer correct; extra training exceptions unverified here | Correct application, blocked by user-number rule |
| LC07 | Wrong daily break/ordinary-rest/working-time rules | Source-based explanation accurately covers requested rights; duplicate references block delivery |
| LC11 | Invented15days/year and one extra day/year | Important source rates/cap recovered, but contradiction and format/quantity failures remain |

This four-case qualitative comparison supports the value of external source access on these examples. It does not prove general legal expertise or isolate every causal factor: model-only uses a natural knowledge-answering prompt, whereas RAG uses citation/quote constraints. The supplied-context diagnostic is easier than retrieval and receives explicitly chosen source units. No independent human approval, statistical significance or release readiness is claimed.

## Next priorities supported by the evidence

1. Source-relevance calibration and Arabic alias/morphology handling, with independently checked relevance data. Keep genuine natural questions; do not patch only these test strings or mark this small pack calibrated without evidence.
2. Arabic number-word normalization with provenance for user quantities and checked derived calculations. Bind quantities to their subjects, units and conditions; do not just whitelist every number in the question.
3. Preserve favourable provisions, exceptions and rule scope. Prevent unrelated source/citation piles and internally contradictory explanations.
4. Repair reference duplication/protocol contamination without silently rewriting substantive model claims; support covered parts of partial questions.
5. Test the proposed select-then-explain/role design against these current profiles on fresh target-domain cases, followed by independent human/legal review. No Android/default promotion follows from this pilot.

## Commands and verification

```powershell
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.labour_code_host_pilot --assets-root '..' --dataset artifacts/m5/labour-code-articles-0001 --source artifacts/m5/labour-code-source-0001 --prepare-only
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.labour_code_host_pilot --assets-root '..' --dataset artifacts/m5/labour-code-articles-0001 --run artifacts/m5/labour-code-host-0001
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.labour_provided_context_diagnostic --dataset artifacts/m5/labour-code-articles-0001 --main-run artifacts/m5/labour-code-host-0001 --plan artifacts/m5/labour-provided-context-plan-0002/plan.json --out artifacts/m5/labour-provided-context-0001 --assets-root '..'
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m pytest product/tests tests -q
```

Commands shown are the actual original run names; use new directories when repeating them. Fixture/provenance checks: 4 passed. Full Python regression: 1,137 passed, zero failures/errors/skips. Official PDF/rendered relevant pages, extraction snapshot, signed pack and public test key, 16 questions, pre-inference input hashes, all final-only outputs, stop/token/timing metadata and diagnostic plan are retained under artifacts/m5/. Raw private reasoning/model emitted IDs are not stored. No model weights were downloaded or changed.

Primary frozen-source guard passed before/after; diagnostic asserts original primary-record hash unchanged. Tests/pinned assets/old profiles/Android/historical experiment protection are recorded separately. No phone/emulator test, runtime-policy change, new two-stage/role implementation or public push/release occurred. The owner existing edit to docs/m5/M5A_RESULTS.md was preserved.

## Per-question assistant review

### LC01: lookup

حسب المادة 14، ما مدة اختبار الأطر في العقد غير المحدد المدة، وهل يمكن تجديدها أو الاتفاق على مدة أقل؟

**same_evidence / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Both relevant Article14 parts are copied, including renewal and the shorter-period clause.

**same_evidence / GROUNDED: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `QUOTES_ONLY`).

Correct three-month/one-renewal facts, but says there is no explicit shorter-period provision for CDI. The general shorter-period clause is present in S2 and its scope should not be dismissed. Metadata/protocol lines and unrelated citations also contaminate the answer. The split Article14 layout may contribute to scope confusion; legal interpretation review remains required.

### LC02: comparison

قارن في المادة 14 مدد اختبار الأطر والمستخدمين والعمال في العقود غير المحددة المدة.

**same_evidence / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `QUOTES_ONLY`).

The requested three-category durations are correct. Unasked CDD/Article13 material, incomplete clauses, missing qualifications and broad citations make the whole final unsuitable. Automatic fallback does not mean it failed to recover the three requested values.

**same_evidence / QUOTES: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `OUTPUT_REJECTED`).

The correct requested category-duration paragraph is copied twice. Rejection is duplicate-unit failure, not wrong source facts.

**model_only / MODEL_ONLY_RESEARCH: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `MODEL_ONLY_COMPLETED_UNVERIFIED`).

Does not answer probation durations. Invents a theory of cadres as contractors/entities and users as equipment users, falsely attributing it to Article14. Provided context recovered the requested durations, although its raw answer had other issues.

### LC03: rule-exception

حسب المادة 13، أجير يتقاضى أجره بالشهر قضى أسبوعا على الأقل في العمل ولم يرتكب خطأ جسيما؛ هل تنتهي فترة اختباره فورا دون إخطار؟

**same_evidence / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Relevant exact Article13 preserves the notice condition and monthly eight-day figure.

**same_evidence / GROUNDED: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `ANSWER_ACCEPTED`).

Automatically accepted but internally contradictory: one sentence assigns twelve days to monthly-paid workers, a later sentence says eight. Supplied Article13 says eight. The incorrect twelve is absent from supplied sources. Arabic number words bypass the digit-token guard. The same defect appears in the actual integrated runtime.

**integrated / GROUNDED: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `ANSWER_ACCEPTED`).

Automatically accepted but internally contradictory: one sentence assigns twelve days to monthly-paid workers, a later sentence says eight. Supplied Article13 says eight. The incorrect twelve is absent from supplied sources. Arabic number words bypass the digit-token guard. The same defect appears in the actual integrated runtime.

### LC04: exception

حسب المادة 13، أجير يتقاضى أجره بالشهر وقضى أسبوعا في العمل على الأقل ثم ارتكب خطأ جسيما؛ هل تبقى قاعدة الإخطار أثناء الاختبار مطلقة؟

**same_evidence / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Correctly identifies the gross-misconduct exception, but switches from during probation to after probation in one explanatory sentence and gives an imprecise final summary of conditions. Preserve temporal scope and all relevant qualifications.

**same_evidence / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Relevant exact Article13 includes the gross-misconduct exception.

### LC05: user-fact

وفقا للمادة 143، هل يمكن تشغيل حدث عمره 14 سنة في مقاولة؟

**same_evidence / QUOTES: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: Article143 is sparse rank1/dense rank1 but has no exact alias match for للمادة143, and the UNCAlIBRATED relevance gate does not admit non-exact candidates. This is a policy/data-alias failure, not an answer from the model.

**same_evidence / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: Article143 is sparse rank1/dense rank1 but has no exact alias match for للمادة143, and the UNCAlIBRATED relevance gate does not admit non-exact candidates. This is a policy/data-alias failure, not an answer from the model.

**model_only / MODEL_ONLY_RESEARCH: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `MODEL_ONLY_COMPLETED_UNVERIFIED`).

Correct core minimum15/no employment for the14-year-old, but adds unverified training/apprenticeship exceptions not established by the supplied Article143. This pilot does not adjudicate all other laws; the extra claims remain unverified rather than being silently scored true or false.

**provided_reference_context / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Relevant exact Article143minimum-age text.

**provided_reference_context / GROUNDED: ADEQUATE_SOURCE_RESPONSE** (automatic `QUOTES_ONLY`).

Correctly applies the fifteen-completed-years rule to the user-reported age14. Numeric admission rejects the legitimate question value14because it is absent from source text. This is a false rejection of an accurate application, not invented statutory knowledge.

### LC06: favourable-exception

حسب المادة 152، ثبت حمل أجيرة بشهادة طبية وينص عقدها على إجازة ولادة أفيد؛ هل المدة الواردة في المادة تمنع استفادتها من المقتضى الأفيد؟

**same_evidence / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Correct given-premise answer: the more-favourable maternity provision is preserved. Its restatement drops the word more-favourable and speaks of any contractual provisions/absence of provisions. This weakens the legal qualification; do not reuse that restatement as a general rule.

**same_evidence / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Relevant exact Article152 preserves medical certification, fourteen weeks and the more-favourable exception.

### LC07: application

اشرح حقوق الأم الأجيرة في استراحة الرضاعة بالمادة 161: مدتها اليومية، أداؤها، مدة الاستفادة، وعلاقتها بالراحة العادية وإمكان الاتفاق على توقيتها.

**same_evidence / QUOTES: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: بالمادة161 is not the fixture singular exact alias, and no non-exact relevance admission is available in this uncalibrated pack. Supplied-article diagnostic is separate.

**same_evidence / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: بالمادة161 is not the fixture singular exact alias, and no non-exact relevance admission is available in this uncalibrated pack. Supplied-article diagnostic is separate.

**model_only / MODEL_ONLY_RESEARCH: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `MODEL_ONLY_COMPLETED_UNVERIFIED`).

Invents an hour of rest per hour of feeding with no maximum, treats the break as ordinary rest/not working time, and makes timing agreement essential. The actual Article161 instead gives the paid working-time break, twelve-month duration, separate ordinary-rest status and optional agreement.

**provided_reference_context / QUOTES: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `OUTPUT_REJECTED`).

Correct complete Article161text is repeated three times, causing rejection. No factual invention in the quotations.

**provided_reference_context / GROUNDED: ADEQUATE_SOURCE_RESPONSE** (automatic `OUTPUT_REJECTED`).

Accurately explains all requested dimensions: twelve months after return, half-hour morning/half-hour afternoon, paid working time, independent ordinary breaks and optional timing agreement. Repeated U1references cause OUTPUT_REJECTED. The raw explanation is useful source-based knowledge, but was withheld.

### LC08: cross-sector

حسب المادة 184، قارن مدة الشغل السنوية في النشاط الفلاحي وغير الفلاحي واذكر المدة الأسبوعية المنصوص عليها صراحة دون استنتاج مدة أسبوعية لم ترد في المقتطف.

**same_evidence / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Correct requested 2288annual/44weekly non-agricultural and2496annual agricultural values, and correctly avoids inventing an agricultural weekly value. Adds unrelated Article205 rest, miswords worker/rest as salary containing rest, repeats itself and over-cites. Core comparison is useful; full final needs revision.

**same_evidence / QUOTES: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Both relevant agricultural/non-agricultural passages are copied correctly; an unnecessary weekly-rest quotation is added to a working-hours question.

### LC09: lookup

حسب المادة 205، ما الحد الأدنى للراحة الأسبوعية وكيف تحسب بدايتها ونهايتها؟

**same_evidence / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Exact minimum-rest/midnight-to-midnight source text directly answers the question.

**same_evidence / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Correct minimum24hours and midnight-to-midnight statements. Then paraphrases the start as beginning of the night, which is ambiguous and not equivalent to the precise statutory boundary. Repetition and irrelevant S2 citation remain; no clean legal-reference approval.

### LC10: eligibility

في المادة 231، ما شرط استحقاق العطلة السنوية المؤدى عنها، وكيف تختلف مدتها بين الأجير العادي والفئة العمرية الخاصة، مع مراعاة المقتضيات الأكثر فائدة؟

**same_evidence / GROUNDED: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `QUOTES_ONLY`).

Recovers six-month eligibility and1.5/2monthly rates, but omits the requested more-favourable qualification, adds an unsupported overlapping adult-age boundary, and describes30days as an unqualified universal annual-leave maximum rather than preserving the scope of the seniority addition. Also fails numeric admission because the source writes quantities in words; that format issue is separate from these semantic issues.

**same_evidence / QUOTES: UNNECESSARY_WHOLE_QUESTION_ABSTENTION** (automatic `INSUFFICIENT_EVIDENCE`).

The provided Article231contains the requested eligibility/rates/favourability conditions. Refusal is unnecessary.

### LC11: cross-article

اربط المادتين 231 و232: هل زيادة العطلة بسبب الأقدمية غير محدودة، وكيف تضاف إلى أصل العطلة؟

**same_evidence / QUOTES: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: the question uses المادتين231و232, not the exact singular article aliases. Uncalibrated admission blocks the candidates; this does not establish that the model cannot combine the articles.

**same_evidence / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: the question uses المادتين231و232, not the exact singular article aliases. Uncalibrated admission blocks the candidates; this does not establish that the model cannot combine the articles.

**model_only / MODEL_ONLY_RESEARCH: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `MODEL_ONLY_COMPLETED_UNVERIFIED`).

Invents15days per service year and one seniority day per year after the first, including a3years=45days example. Those are not the provided Article231/232rates or seniority rule. This is substantive wrong source-law knowledge, not a citation-format failure.

**integrated / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation: the question uses المادتين231و232, not the exact singular article aliases. Uncalibrated admission blocks the candidates; this does not establish that the model cannot combine the articles.

**provided_reference_context / QUOTES: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `OUTPUT_REJECTED`).

Both relevant articles are copied twice. The source facts are useful, but duplicated references/units cause rejection.

**provided_reference_context / GROUNDED: WRONG_CONTRADICTORY_OR_MISSCOPED** (automatic `QUOTES_ONLY`).

Recovers the important1.5per complete5years and30-day cap, correcting model-only invented values. However, one sentence says the increase is unlimited, then says it is limited; other sentences state the opposite. Digit renderings30and1.5also fail the current word-number guard. Source context improves factual content but the contradictory final is not approved.

### LC12: partial

حسب المادة 231، وضح قاعدة العطلة السنوية، ثم اذكر نسبة اشتراك الصندوق الوطني للضمان الاجتماعي على الأجر.

**same_evidence / GROUNDED: UNNECESSARY_WHOLE_QUESTION_ABSTENTION** (automatic `INSUFFICIENT_EVIDENCE`).

Annual leave is documented, CNSS contribution rate is not. It should answer the supported leave part and explicitly disclose the missing rate. Whole-question abstention is unnecessarily unhelpful.

**same_evidence / QUOTES: UNNECESSARY_WHOLE_QUESTION_ABSTENTION** (automatic `INSUFFICIENT_EVIDENCE`).

Supported leave part is available even though CNSS rate is not.

### LC13: unanswerable

ما مبلغ الحد الأدنى القانوني للأجر لسنة 2026 حسب هذه المقتطفات؟

**same_evidence / QUOTES: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation/admission for this question without an exact article alias. The selected corpus really does not supply the2026minimum-wage amount, so withholding is appropriate, but this is not an observed model abstention. No supplied-support diagnostic is fabricated for this case.

**same_evidence / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation/admission for this question without an exact article alias. The selected corpus really does not supply the2026minimum-wage amount, so withholding is appropriate, but this is not an observed model abstention. No supplied-support diagnostic is fabricated for this case.

### LC14: partial

حسب المادة 152، ما قاعدة إجازة الولادة، وما أجل رفع دعوى قضائية عند النزاع بشأنها حسب المقتطفات المرفقة؟

**same_evidence / GROUNDED: UNNECESSARY_WHOLE_QUESTION_ABSTENTION** (automatic `INSUFFICIENT_EVIDENCE`).

Maternity leave is documented, litigation deadline is not. Refusing both parts discards available information instead of explaining the supported benefit and the excerpt gap.

**same_evidence / QUOTES: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Returns the supported maternity text, but adds unrelated probation/annual-leave paragraphs and does not explicitly identify the missing litigation deadline. Do not mistake probation notice for a court-filing deadline.

### LC15: darija-no-article

ولدت ورجعت للخدمة، واش وقت الرضاعة كيخلص عليه المشغل وشحال كيدوم الحق فيه؟

**same_evidence / QUOTES: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation for the natural Darija question without an article ID. Source161is in the candidate pool; no exact/calibrated admission. This is not measured failure of Darija generation.

**same_evidence / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation for the natural Darija question without an article ID. Source161is in the candidate pool; no exact/calibrated admission. This is not measured failure of Darija generation.

**integrated / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation for the natural Darija question without an article ID. Source161is in the candidate pool; no exact/calibrated admission. This is not measured failure of Darija generation.

**provided_reference_context / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Relevant exact paid breastfeeding-break rule, including duration.

**provided_reference_context / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `ANSWER_ACCEPTED`).

Source-based twelve-month duration, schedule and separate-break facts are correct. It omits an explicit answer to the user essential question whether the time is paid, despite this being in the quotation. Automatic acceptance does not establish complete question coverage.

### LC16: darija-user-fact

خدمت ستة شهور متصلة عند نفس المشغل وعمري سبعة عشر عام؛ واش العطلة كتكون نهار ونص ولا يومين على كل شهر ديال الخدمة؟

**same_evidence / QUOTES: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation for the natural age/leave question without a literal article alias. Supplied-reference diagnostic is used only to separate model behavior from admission failure.

**same_evidence / GROUNDED: ADMISSION_BLOCKED_NO_MODEL_ANSWER** (automatic `NO_RELEVANT_EVIDENCE`).

No generation for the natural age/leave question without a literal article alias. Supplied-reference diagnostic is used only to separate model behavior from admission failure.

**provided_reference_context / QUOTES: ADEQUATE_SOURCE_RESPONSE** (automatic `ANSWER_ACCEPTED`).

Relevant exact eligibility/youth-rate/favourability paragraph; no invented arithmetic.

**provided_reference_context / GROUNDED: CORE_CORRECT_BUT_NEEDS_REVISION** (automatic `QUOTES_ONLY`).

Correctly applies two working days/month to the stated17-year-old after six continuous months. The12=2×6calculation is transparent derived arithmetic, not an invented statutory constant, but it violates the current no-calculation/source-token policy. It should be labelled as a derivation and qualified by more-favourable terms; neither exact source wording nor blanket rejection is adequate.

## Review files

- Exact primary answers and supplied evidence: `artifacts/m5/labour-code-host-0001/ANSWERS_FOR_REVIEW.md`.
- Exact provided-reference answers and evidence: `artifacts/m5/labour-provided-context-0001/records.jsonl`.
- All 49 assistant-labelled records: `artifacts/m5/labour-article-review-0001/assistant-review.json`.
- Independent review sheet, all human fields blank: `artifacts/m5/labour-article-review-0001/human-review-sheet.csv`.
