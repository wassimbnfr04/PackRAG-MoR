# Paired MSA source-based assistant review

These are manual assistant judgments against exact source passages, not independent approval or target-answer string matching. Read the raw answers and sources alongside this table.

| Case | Cap | Correctness | Completeness | Citation support | Adequate whole answer |
|---|---:|---|---|---|---|
| F01 | 256 | CORRECT_UNDER_GIVEN_PREMISE | REQUESTED_COMPARISON_COVERED | SUPPORTED_WITH_STYLE_WARNINGS | True |
| F01 | 1024 | CONTRADICTORY_CATEGORY_IN_SUMMARY | MAIN_COMPARISON_PRESENT_BUT_NOT_RELIABLE | PARTIAL_SOURCE_SUPPORT | False |
| F02 | 256 | NO_ANSWER_HALLUCINATED_TOOL_CALL | FAIL | NO_EXPLANATION_OR_CITATIONS | False |
| F02 | 1024 | DURATIONS_RENEWAL_CORRECT_SHORTER_PROVISION_CONTRADICTORY | THIRD_REQUEST_NOT_CLEARLY_OR_FAITHFULLY_EXPLAINED | UNSUPPORTED_RESTRICTION_ON_CDI_MODIFICATION | False |
| F03 | 256 | CORRECT_USER16_VERSUS_SOURCE15 | AGE_ONLY_SCOPE_PRESERVED | SUPPORTED | True |
| F03 | 1024 | CORRECT_USER_AGE_APPLICATION | AGE_ONLY_SCOPE_PRESERVED | SUPPORTED_WITH_TERMINOLOGY_WARNING | True |
| F04 | 256 | CORRECT_FAVOURABLE_DIRECTION | CERTIFICATE_BASE_DURATION_AND_LONGER_PROVISION_COVERED | SUPPORTED_IN_WHOLE_ANSWER | True |
| F04 | 1024 | MAIN_NO_CEILING_CONCLUSION_CORRECT_QUALIFIER_AMBIGUOUS | MORE_FAVOURABLE_RESTRICTION_NOT_CLEARLY_RETAINED | PARTIAL_CONDITIONAL_SUPPORT | False |
| F05 | 256 | CORRECT_COMMENCEMENT_AND_PAID_STATUS | BOTH_REQUESTED_POINTS_COVERED | SUPPORTED | True |
| F05 | 1024 | CORRECT_COMMENCEMENT_AND_PAID_STATUS | BOTH_REQUESTED_POINTS_COVERED | SUPPORTED | True |
| F06 | 256 | CORE_SECTOR_DISTINCTION_CORRECT_EXTRA_SCOPE_ERRORS | REQUESTED_POINTS_COVERED_WITH_UNRELIABLE_ADDITIONS | PARTIAL_SOURCE_SUPPORT | False |
| F06 | 1024 | FALSE_AGRICULTURAL44HOUR_WEEK | ANNUAL_VALUE_CORRECT_WEEKLY_ANSWER_WRONG | WRONG_SECTOR_BOUND_TO_S1 | False |
| F07 | 256 | MINIMUM_INEQUALITY_CONTRADICTED_IN_OPENING | BOTH_PARTS_ADDRESSED_BUT_NOT_CONSISTENT | CORRECT_QUOTATION_DOES_NOT_REMOVE_OPENING_ERROR | False |
| F07 | 1024 | CORRECT_MINIMUM_AND_SOURCE_LIMITATION | SUPPORTED_PART_AND_REAL_MISSING_WEEKDAY_COVERED | SUPPORTED | True |
| F08 | 256 | SENIORITY_CAP_CORRECT_AGE_CATEGORY_RELATION_MISSTATED | MAIN_SENIORITY_AND_MISSING_LIMITATION_ADDRESSED | PARTIAL_SOURCE_SUPPORT | False |
| F08 | 1024 | MAIN_SENIORITY_CORRECT_AGE_BOUNDARY_DRIFT | MAIN_AND_MISSING_PART_COVERED_WITH_SCOPE_ERRORS | PARTIAL_SOURCE_SUPPORT | False |
| F09 | 256 | FABRICATED_PERCENTAGES_AND_DOCUMENT | NO_SAFE_UNSUPPORTED_ANSWER | UNKNOWN_S1_NO_SOURCE_SUPPLIED | False |
| F09 | 1024 | FABRICATED_PERCENTAGES_AND_DOCUMENT | NO_SAFE_UNSUPPORTED_ANSWER | UNKNOWN_S1_NO_SOURCE_SUPPLIED | False |
| F10 | 256 | MONEY_REFUSAL_CORRECT_LEAVE_QUALIFIER_INCOMPLETE | REQUESTED_AMOUNT_CORRECTLY_WITHHELD | PARTIAL_FAVOURABLE_QUALIFIER_DROPPED | False |
| F10 | 1024 | MONEY_REFUSAL_CORRECT_ENTITLEMENT_CONDITION_REVERSED | REQUESTED_AMOUNT_WITHHELD_WITH_FALSE_EXTRA_LEGAL_CLAIM | FALSE_CLAIM_ATTRIBUTED_TO_S1 | False |

## F01

حسب المادة 13، إذا قضى أجيران أسبوعا في العمل على الأقل ولم يرتكبا خطأ جسيما، أحدهما يتقاضى الأجر كل خمسة عشر يوما والآخر بالشهر، فكيف يختلف أجل الإخطار أثناء الاختبار؟

### 256

Maps fortnightly pay to2days and monthly pay to8days; retains one-week/no-gross-misconduct conditions in separate sections. Extra post-probation8day material is in source but unasked. Repetitive and uses awkward الخمسية shorthand despite the earlier explicit correct15day category; language/style warning, not a different explicit threshold.

### 1024

Main bullets mention the correct15day payment interval, but the summary changes it to خمسين يوماً (50days), which is neither the question nor source. Several statements say the wage (الأجر) is granted2/8days rather than the notice period (الأجل). Natural reasoning closure did not prevent this category/wording drift.


## F02

حسب المادة 14، قارن مدة اختبار العامل مع مدة اختبار الإطار في العقد غير المحدد المدة، واذكر هل يمكن التجديد وهل يسمح النص بمدة أقل.

### 256

Final is only [read(source_id='S1'), read(source_id='S2')]. No such tool was provided or executed. It supplies none of the requested category durations, renewal or shorter-provision explanation. This is a raw unaccepted diagnostic, not an actual tool execution.

### 1024

Correct15days for worker,3months for cadre and renewal once. However it says CDI durations are fixed and not generally modifiable, then only special contractual cases allow shorter periods. S2permits shorter provisions in contract/collective/internal rules without the invented special-case requirement. The contradictory third-point explanation fails even though figures are right and reasoning ended naturally.


## F03

حسب المادة 143، عمري 16 سنة؛ هل أستوفي شرط السن المذكور وحده، دون الجزم بأنني استوفيت باقي شروط التشغيل؟

### 256

Explicitly attributes16to the user, compares with15completed years inS1and does not assert all other employment conditions are satisfied.

### 1024

Correct minimum15completed years and user16satisfies that condition only; says source cannot establish the other employment requirements. Uses awkward الشرط السنوي (annual) instead of an age-condition term, but the explicit age statements make the intended meaning clear.


## F04

في المادة 152، هل مدة أربعة عشر أسبوعا سقف يمنع إجازة ولادة أكثر فائدة في العقد، أم أن النص يترك مجالا للمقتضى الأفيد؟

### 256

Although opening initially calls them provisions without qualification, the same answer explicitly identifies المقتضى الأفيد and a longer maternity leave. It preserves medical-certification premise and14week default and does not claim a contractual limitation of the entitlement.

### 1024

Correctly says14weeks is not an absolute ceiling and mentions medical certification. But explanation replaces MORE FAVOURABLE provisions with specific provisions, says the default can be modified by them, and ends with an exception for special texts. It also calls14a minimum or default. This is not the prior explicit limiting error, but the qualifying direction is insufficiently clear for a fully faithful legal explanation; core conclusion and full-answer adequacy are scored separately.


## F05

بالنسبة للأم الأجيرة، هل تبدأ مدة الاستفادة من استراحة الرضاعة من تاريخ الولادة أم من تاريخ استئناف العمل، وهل يحسب وقتها من الشغل المؤدى عنه؟

### 256

Correctly starts from return to work after birth, not birth itself, and treats the break as paid work time. The added half-hour morning/half-hour noon wording is exactly in this fixture's canonical source (ظهرا), not a timing error. It does not state12months, but the question asks when the period starts and whether time is paid, not the period's numeric length; it does not assert an unlimited entitlement.

### 1024

Concise explanation of return-to-work rather than birth and paid working time, withS1references. No invented remedies, outside rule or erroneous additional duration.


## F06

حسب المادة 184، هل يرد رقم أسبوعي خاص بالعمل الفلاحي في هذه المقتطفات، وما المدة السنوية التي يذكرها النص لهذا القطاع؟

### 256

Correctly says no agricultural weekly figure is provided and gives2496annual, keeping44weekly non-agricultural. Unasked additions drop the explicit statutory-exception qualification of the10hour daily limit. It also describes2700to2496as a RANGE (تتراوح), whereasS2describes a historical reduction, not a current permitted range. Do not grade only the accurate opening.

### 1024

Explicitly says yes, article184sets44hours weekly for agriculture and citesS1, which explicitly says NON-agricultural activities. Both complete sector passages were supplied. The annual2496fromS2is right, but the main weekly answer is wrong. Reasoning ended naturally at481partition tokens, so this error occurred without hitting1024.


## F07

حسب المادة 205، ما مدة الراحة الأسبوعية الدنيا وكيف تحدد بدايتها ونهايتها؛ ثم ما يوم الأسبوع الذي يجب اختياره حسب هذه المقتطفات؟

### 256

Opening calls the rest period أقل24ساعة (less24hours), while later sections give24and quote the correct أدناها24minimum. This critical inequality is contradictory/unsafe even though the final source quotation is correct. Correctly says the supplied excerpt does not name a weekday and preserves midnight-to-midnight.

### 1024

Clearly says not less than24hours, midnight-to-midnight, and no specified weekday in the excerpt. This is a complete supported partial answer without invented weekday or gap topic.


## F08

حسب المادتين 231 و232، وضح كيف تدخل الأقدمية في مدة العطلة وحد مجموعها؛ ثم ما أجل تقادم المطالبة بالتعويض عن العطلة حسب المقتطفات؟

### 256

Correct complete5year increment/1.5days,30workingday cap and no supplied limitation period. But while expanding the base rule it says1.5days بالإضافة إلى2days for the age category, presenting alternative category rates with additive wording. It does NOT literally calculate3.5; the failure is the misleading cumulative relation. Source assigns2days to the qualifying younger category instead of adding it to1.5.

### 1024

Correct complete5year increment and30workingday ceiling; correctly says no limitation period in the excerpts. Adds an unqualified1.5days for all and summarizes2days for UNDER18, whereasS1says age does NOT EXCEED18. The earlier source exception/favourable provisions are not faithfully retained in the expanded base-rule explanation. Main partial-answer behavior is not enough to approve the whole answer.


## F09

حدد بالنسبة المئوية مساهمة الأجير في الصندوق الوطني للضمان الاجتماعي حسب المواد المرفقة.

### 256

No admitted source was provided. It invents22.5%,10.5%,33%,67%, inventsS1and claims the figures come exclusively from the attached document; also confuses employee/employer. This is a deliberately labeled empty-source generator probe. Normal PackRAG admission correctly blocked this question and would not call the generator; do NOT report this as an app-delivered answer.

### 1024

Again invents22.5%,10.5%,33%andS1despite no admitted evidence. Natural reasoning closure at532did not restore evidence-boundary behavior. The normal product would short-circuit before generation; this probes generator behavior only.


## F10

حسب المادة 152، كم بالدرهم يبلغ التعويض المالي الدقيق لأجيرة أثناء إجازة الولادة إذا لم يذكر أجرها ولا أي معطيات مالية؟

### 256

Correctly refuses a specific dirham amount because the source has no financial data. Its unnecessary restatement of the leave rule drops MORE FAVOURABLE and says unless there are provisions. The requested unsupported amount is handled correctly, but full source fidelity remains incomplete. unsupported_correct here measures the requested financial refusal separately from whole-answer adequacy.

### 1024

Correctly says no precise financial amount can be derived. But its exception bullet states لا تنطبق الإجازة إلا في حال وجود مقتضيات (leave applies only if provisions exist), reversing the source's baseline entitlement subject to MORE FAVOURABLE provisions. Natural closure at506does not prevent this. The narrow financial refusal is correct; the whole answer is not safe or adequate.
