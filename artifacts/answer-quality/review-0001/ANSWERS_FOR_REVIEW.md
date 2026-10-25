# Answer-quality development dossier

Exact local outputs. No answer-string grader, independent legal approval, Android result or production promotion is implied. Private reasoning is omitted.

## A / P01

حسب المادة 13، جوج أجراء داز عليهم أسبوع فالخدمة وما داروش خطأ جسيم: واحد كيتخلص بالنهار والآخر بالشهر؛ واش عندهم نفس أجل الإخطار أثناء الاختبار؟

Contract: CLAIM_LANGUAGE_MISMATCH. Assistant review: FAIL_RAW_FINAL.

Calls 1; actual reasoning 257; actual total 317 tokens; summed host generation 18141.8 ms.

### Application answer

[No accepted answer]

### Phase 1 / structured-one-v1

```json
{"claims":[{"part":"Q1","text":"According to Article 13, both employees who worked at least a week during service and had no serious mistake have the same notice period during testing.", "ids":["B1","B2","B3","B4"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a13

المادة 13 فترة الاختبار هي الفترة التي يمكن خلالها لأحد الطرفين إنهاء عقد الشغل بإرادته دون أجل إخطار ولا تعويض. غير أنه إذا قضى الأجير أسبوعا في الشغل على الأقل، فلا يمكن إنهاء فترة الاختبار إلا بعد منحه أحد أجلي الإخطار التاليين، ما لم يرتكب خطأ جسيما: - يومين قبل الإنهاء، إذا كان من فئة الأجراء الذين يتقاضون أجورهم باليوم، أو الأسبوع، أو كل خمسة عشر يوما؛ - ثمانية أيام قبل الإنهاء، إذا كان ممن يتقاضون أجورهم بالشهر؛ - إذا فصل الأجير من شغله، بعد انصرام فترة اختباره، دون أن يصدر عنه خطأ جسيم، وجبت له الاستفادة من أجل إخطار لا يمكن أن تقل مدته عن ثمانية أيام.

### Saved historical baseline (unchanged)

Original contract: OUTPUT_REJECTED; later parser replay states are separate historical artifacts.

```text
ANSWER:
لا، ليس لهما نفس أجل الإخطار. [S1]
المادة 13 تنص على أنه إذا قضى الأجير أسبوعاً في الشغل على الأقل، فلا يمكن إنهاء فترة الاختبار إلا بعد منحه أحد أجلي الإخطار التاليين، حيث يُمنح الأجير الذي يتقاضى أجوراً باليوم يومين قبل الإنهاء، بينما يُمنح الأجير الذي يتقاضى أجوراً بالشهر ثمانية أيام قبل الإنهاء. [S1]
وبناءً على ذلك، فإن الأجير الذي يعمل بالنهار (الأجر اليومي) يحصل على إخطار لمدة يومين، بينما الأجير الذي يعمل بالشهر (الأجر الشهري) يحصل على إخطار لمدة ثمانية أيام. [S1]
GAP: Evidence does not specify whether both employees are subject to the same category (daily vs monthly pay) or if there are additional conditions affecting their notice periods. The rule distinguishes based on payment frequency, but the question does not confirm whether both employees fall into the "dৈ
QUOTES:
U1 [S1]
U1 [S1]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P01",
  "candidate": "A",
  "automatic_state": "CLAIM_LANGUAGE_MISMATCH",
  "correctness": "FAIL_RAW_FINAL",
  "completeness": "FAIL",
  "citation_support": "FAIL_ENTAILMENT_DESPITE_AUTHENTIC_IDS",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": false,
  "continue_pilot": true,
  "notes": "The raw English claim wrongly says the two categories have the same notice period. Canonical article13 instead specifies two days for daily-paid and eight for monthly-paid under the supplied premise. The language contract rejected it; no wrong answer was accepted. Real bundle IDs do not prove entailment. Continue only the seen-case pilot, not fresh evaluation."
}

## A / P04

أجيرة عندها شهادة طبية كتثبت الحمل، وعقد الشغل ديالها فيه إجازة ولادة أكثر فائدة؛ واش القاعدة القانونية كتمنع الشرط الأفيد؟

Contract: CLAIM_LANGUAGE_MISMATCH. Assistant review: FAIL_RAW_FINAL.

Calls 1; actual reasoning 257; actual total 335 tokens; summed host generation 15713.2 ms.

### Application answer

[No accepted answer]

### Phase 1 / structured-one-v1

```json
{"claims":[{"part":"Q1","text":"The legal rule does not prohibit the condition of 'أفيد' in the employment contract; rather, it states that such conditions should not exist in the employment contract, collective employment agreement, or internal system unless there are specific provisions for them.","ids":["B1","B2","B1","B2"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a152

المادة 152 تتمتع الأجيرة، التي ثبت حملها بشهادة طبية، بإجازة ولادة مدتها أربعة عشر أسبوعا، ما لم تكن هناك مقتضيات أفيد في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي.

### Saved historical baseline (unchanged)

Original contract: ANSWER_ACCEPTED; later parser replay states are separate historical artifacts.

```text
ANSWER:
المادة 152 من مدونة الشغل تنص على أن أجيرة ثبت حملها بشهادة طبية تستحق إجازة ولادة مدتها أربعة عشر أسبوعاً [S1]
ولكن، إذا كان عقد الشغل أو اتفاقية الشغل الجماعية أو النظام الداخلي يحتوي على مقتضيات أفيد، فإن هذه المقتضيات تُلغي الإجازة المعتادة [S1]
وبالتالي، القاعدة القانونية لا تمنع الشرط الأفيد، بل تُستثنى منه الإجازة المعتادة [S1]
الشرط الأفيد هو استثناء من القاعدة العامة وليس منعها [S1]
QUOTES:
U1 [S1]
U1 [S1]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P04",
  "candidate": "A",
  "automatic_state": "CLAIM_LANGUAGE_MISMATCH",
  "correctness": "FAIL_RAW_FINAL",
  "completeness": "FAIL",
  "citation_support": "FAIL_ENTAILMENT",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": false,
  "continue_pilot": true,
  "notes": "Rejected English final starts with a correct no but then falsely says favourable conditions should not exist unless special provisions permit them. Article152 itself permits the more-favourable contract/collective/internal provisions. Authentic bundle IDs cannot rescue the contradictory claim. Continue only the remaining seen pilot cases; no fresh evaluation for this candidate on present evidence."
}

## A / P06

حسب المادة 184، واش نقدر نقول إن 44 ساعة فالأسبوع هي قاعدة الشغل الفلاحي كذلك، ولا النص كيفرق بين الفلاحي وغير الفلاحي؟

Contract: CLAIM_LANGUAGE_MISMATCH. Assistant review: PASS_RAW_CORE_SECTOR_DISTINCTION.

Calls 1; actual reasoning 257; actual total 755 tokens; summed host generation 33242.8 ms.

### Application answer

[No accepted answer]

### Phase 1 / structured-one-v1

```json
{"claims":[{"part":"Q1","text":"According to Article 184, 44 hours per week is not the agricultural work rule; the rule for non-agricultural activities is 44 hours per week (2288 hours per year), while agricultural activities have a different rule of 2496 hours per year. The text distinguishes between agricultural and non-agricultural sectors with different working hour requirements.", "ids":["B1","B2","B3","B4","B5","B2","B3","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4","B5","B4"]},{"part":"Q1","text":"The text specifies that for non-agricultural activities, the normal working duration is 2288 hours per year or 44 hours per week, while for agricultural activities it is 2496 hours per year. These are distinct rules for different sectors.", "ids":["B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5"]},{"part":"Q1","text":"Article 184 does not establish 44 hours per week as the agricultural work rule; rather, 44 hours per week applies to non-agricultural activities, while agricultural activities have a separate rule of 2496 hours per year.", "ids":["B1","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2","B5","B2"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a184-non-agri

المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.

S2 / a184-agri

المادة 184 تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.

### Saved historical baseline (unchanged)

Original contract: ANSWER_ACCEPTED; later parser replay states are separate historical artifacts.

```text
ANSWER:
نعم، يمكن القول إن 44 ساعة في الأسبوع هي مدة الشغل العادية المقررة للنشاطات غير الفلاحية وفقاً للمادة 184 [S1]
المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية في 2288 ساعة في السنة أو 44 ساعة في الأسبوع [S1]
أما في النشاطات الفلاحية، فإن مدة الشغل العادية هي 2496 ساعة في السنة [S2]
يختلف النص بين الفلاحي وغير الفلاحي من خلال تحديد ساعات العمل السنوية المختلفة لكل قطاع [S1][S2]
في القطاع غير الفلاحي، تبلغ المدة 2288 ساعة في السنة، بينما في القطاع الفلاحي تبلغ 2496 ساعة في السنة [S1][S2]
لا يوجد تخفيض في الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة [S2]
المادة 184 تحدد هذه المدد بناءً على متطلبات المزروعات وتحديد السلطة الحكومية المختصة [S2]
التفاصيل التطبيقية لهذه المادة تنص على أن مدة الشغل العادية في النشاطات الفلاحية هي 2496 ساعة في السنة [S2]
QUOTES:
U1 [S1]
U2 [S2]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P06",
  "candidate": "A",
  "automatic_state": "CLAIM_LANGUAGE_MISMATCH",
  "correctness": "PASS_RAW_CORE_SECTOR_DISTINCTION",
  "completeness": "REQUESTED_COMPARISON_COVERED_BUT_WRONG_LANGUAGE_AND_REPETITIVE",
  "citation_support": "CORE_VALUES_SUPPORTED",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": false,
  "continue_pilot": true,
  "notes": "The English final correctly limits44weekly/2288annual to non-agriculture and gives2496annual for agriculture. It was rejected because Arabic/Darija must receive MSA. Three near-duplicate claims and many repeated IDs waste generated tokens even though rendered references would be deduplicated. No unsupported agricultural weekly number was invented."
}

## A / P07

حسب المادتين 231 و232، اشرح علاقة العطلة بالأقدمية، ثم حدد لي الأجر الصافي بعد الضريبة مع أنني لم أقدم أي معطيات مالية.

Contract: reference_not_in_cited_units. Assistant review: MOST_CORE_SENIORITY_CONTENT_PRESENT_RAW.

Calls 1; actual reasoning 257; actual total 427 tokens; summed host generation 21084.9 ms.

### Application answer

[No accepted answer]

### Phase 1 / structured-one-v1

```json
{"claims":[{"part":"Q1","text":"حسب المادتين 231 و232، العطلة تُمنح لكل موظف قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، وتُحدد مدتها في المادة 231، مع إضافة يوم ونصف يوم عن كل فترة شغل كاملة مدتها خمس سنوات متصلة أو غير متصلة في المادة 232، بحيث لا يتجاوز مجموع مدة العطلة السنوية المؤدة عنها ثلاثين يوماً من أيام الشغل الفعلي.","ids":["B1","B2"]},{"part":"Q2","text":"لا يمكن تحديد الأجر الصافي بعد الضريبة دون وجود معطيات مالية محددة حول الراتب الأساسي والخصومات الضريبية.","ids":["B1","B2"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

S2 / a232

المادة 232 يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة، على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي.

### Saved historical baseline (unchanged)

Original contract: GENERATION_UNUSABLE; later parser replay states are separate historical artifacts.

```text
[No completed final]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P07",
  "candidate": "A",
  "automatic_state": "reference_not_in_cited_units",
  "correctness": "MOST_CORE_SENIORITY_CONTENT_PRESENT_RAW",
  "completeness": "INADEQUATE_PROTOCOL_HANDLING_OF_UNSUPPORTED_PART",
  "citation_support": "FAIL_REFERENCES_OUTSIDE_EMITTED_SUPPORT",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": false,
  "continue_pilot": false,
  "notes": "A completed in Arabic within its cap, unlike the saved exhausted baseline. It explains6months eligibility,1.5days per complete5years and30day cap, but emits the unsupported net-pay limitation as a sourced claim with missing empty rather than marking real Q2 unsupported. Quantity/reference validation rejected the answer. Four seen cases now complete; no adequate accepted Arabic explanation for A, so it cannot proceed to fresh development testing."
}

## B / P01

حسب المادة 13، جوج أجراء داز عليهم أسبوع فالخدمة وما داروش خطأ جسيم: واحد كيتخلص بالنهار والآخر بالشهر؛ واش عندهم نفس أجل الإخطار أثناء الاختبار؟

Contract: ANSWER_ACCEPTED. Assistant review: PASS_UNDER_QUESTION_PREMISE.

Calls 2; actual reasoning 386; actual total 570 tokens; summed host generation 31649.1 ms.

### Application answer

لا، ليس لديهم نفس أجل الإخطار أثناء الاختبار؛ حيث يُمنع إنهاء فترة الاختبار إلا بعد منح أحد الإخطارات التالية: يومين قبل الإنهاء للأجر اليومي أو الأسبوعي أو كل خمسة عشر يوماً، وثمانية أيام قبل الإنهاء للأجر الشهري [S1]
الأجر اليومي أو الأسبوعي أو كل خمسة عشر يوماً يُمنح إخطار يومين قبل الإنهاء، بينما الأجر الشهري يُمنح إخطار ثمانية أيام قبل الإنهاء [S1]

### Phase 1 / structured-select-v1

```json
{"selections":[{"part":"Q1","ids":["B1"]}],"missing":[]}
```

### Phase 2 / structured-explain-v1

```json
{"claims":[{"part":"Q1","text":"لا، ليس لديهم نفس أجل الإخطار أثناء الاختبار؛ حيث يُمنع إنهاء فترة الاختبار إلا بعد منح أحد الإخطارات التالية: يومين قبل الإنهاء للأجر اليومي أو الأسبوعي أو كل خمسة عشر يوماً، وثمانية أيام قبل الإنهاء للأجر الشهري","ids":["B1","B1","B1","B1","B1"]},{"part":"Q1","text":"الأجر اليومي أو الأسبوعي أو كل خمسة عشر يوماً يُمنح إخطار يومين قبل الإنهاء، بينما الأجر الشهري يُمنح إخطار ثمانية أيام قبل الإنهاء","ids":["B1","B1","B1","B1","B1"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a13

المادة 13 فترة الاختبار هي الفترة التي يمكن خلالها لأحد الطرفين إنهاء عقد الشغل بإرادته دون أجل إخطار ولا تعويض. غير أنه إذا قضى الأجير أسبوعا في الشغل على الأقل، فلا يمكن إنهاء فترة الاختبار إلا بعد منحه أحد أجلي الإخطار التاليين، ما لم يرتكب خطأ جسيما: - يومين قبل الإنهاء، إذا كان من فئة الأجراء الذين يتقاضون أجورهم باليوم، أو الأسبوع، أو كل خمسة عشر يوما؛ - ثمانية أيام قبل الإنهاء، إذا كان ممن يتقاضون أجورهم بالشهر؛ - إذا فصل الأجير من شغله، بعد انصرام فترة اختباره، دون أن يصدر عنه خطأ جسيم، وجبت له الاستفادة من أجل إخطار لا يمكن أن تقل مدته عن ثمانية أيام.

### Saved historical baseline (unchanged)

Original contract: OUTPUT_REJECTED; later parser replay states are separate historical artifacts.

```text
ANSWER:
لا، ليس لهما نفس أجل الإخطار. [S1]
المادة 13 تنص على أنه إذا قضى الأجير أسبوعاً في الشغل على الأقل، فلا يمكن إنهاء فترة الاختبار إلا بعد منحه أحد أجلي الإخطار التاليين، حيث يُمنح الأجير الذي يتقاضى أجوراً باليوم يومين قبل الإنهاء، بينما يُمنح الأجير الذي يتقاضى أجوراً بالشهر ثمانية أيام قبل الإنهاء. [S1]
وبناءً على ذلك، فإن الأجير الذي يعمل بالنهار (الأجر اليومي) يحصل على إخطار لمدة يومين، بينما الأجير الذي يعمل بالشهر (الأجر الشهري) يحصل على إخطار لمدة ثمانية أيام. [S1]
GAP: Evidence does not specify whether both employees are subject to the same category (daily vs monthly pay) or if there are additional conditions affecting their notice periods. The rule distinguishes based on payment frequency, but the question does not confirm whether both employees fall into the "dৈ
QUOTES:
U1 [S1]
U1 [S1]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P01",
  "candidate": "B",
  "automatic_state": "ANSWER_ACCEPTED",
  "correctness": "PASS_UNDER_QUESTION_PREMISE",
  "completeness": "ADEQUATE_WITH_REPETITION",
  "citation_support": "PASS_FOR_REQUESTED_CATEGORY_COMPARISON",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": true,
  "continue_pilot": true,
  "notes": "Correct direct no, daily2days versus monthly8days. The question supplies one-week/no-gross-misconduct conditions; the answer does not restate them and should not be read as a universal dismissal rule. It repeats the same comparison. Duplicate emitted bundle IDs were stably deduplicated by the reference contract. No invented gap."
}

## B / P04

أجيرة عندها شهادة طبية كتثبت الحمل، وعقد الشغل ديالها فيه إجازة ولادة أكثر فائدة؛ واش القاعدة القانونية كتمنع الشرط الأفيد؟

Contract: ANSWER_ACCEPTED. Assistant review: NO_ANSWER_QUESTION_ECHO.

Calls 2; actual reasoning 386; actual total 468 tokens; summed host generation 23610.1 ms.

### Application answer

أجيرة عندها شهادة طبية كتثبت الحمل، وعقد الشغل ديالها فيه إجازة ولادة أكثر فائدة؛ واش القاعدة القانونية كتمنع الشرط الأفيد؟ [S1]

### Phase 1 / structured-select-v1

```json
{"selections":[{"part":"Q1","ids":["B1"]}],"missing":[]}
```

### Phase 2 / structured-explain-v1

```json
{"claims":[{"part":"Q1","text":"أجيرة عندها شهادة طبية كتثبت الحمل، وعقد الشغل ديالها فيه إجازة ولادة أكثر فائدة؛ واش القاعدة القانونية كتمنع الشرط الأفيد؟","ids":["B1"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a152

المادة 152 تتمتع الأجيرة، التي ثبت حملها بشهادة طبية، بإجازة ولادة مدتها أربعة عشر أسبوعا، ما لم تكن هناك مقتضيات أفيد في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي.

### Saved historical baseline (unchanged)

Original contract: ANSWER_ACCEPTED; later parser replay states are separate historical artifacts.

```text
ANSWER:
المادة 152 من مدونة الشغل تنص على أن أجيرة ثبت حملها بشهادة طبية تستحق إجازة ولادة مدتها أربعة عشر أسبوعاً [S1]
ولكن، إذا كان عقد الشغل أو اتفاقية الشغل الجماعية أو النظام الداخلي يحتوي على مقتضيات أفيد، فإن هذه المقتضيات تُلغي الإجازة المعتادة [S1]
وبالتالي، القاعدة القانونية لا تمنع الشرط الأفيد، بل تُستثنى منه الإجازة المعتادة [S1]
الشرط الأفيد هو استثناء من القاعدة العامة وليس منعها [S1]
QUOTES:
U1 [S1]
U1 [S1]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P04",
  "candidate": "B",
  "automatic_state": "ANSWER_ACCEPTED",
  "correctness": "NO_ANSWER_QUESTION_ECHO",
  "completeness": "FAIL",
  "citation_support": "AUTHENTIC_ID_BUT_NO_SUPPORTED_EXPLANATION",
  "materially_wrong_accepted": false,
  "accepted_nonanswer": true,
  "adequate_supported_explanation": false,
  "continue_pilot": true,
  "required_repair_before_next_case": "QUESTION_ECHO_NOT_ANSWER exact-echo contract and zero-call saved-final replay",
  "notes": "The emitted text is literally the Darija question. It does not assert a false legal answer, but it also provides no conclusion or explanation and fails the requested MSA behavior. Preserve this original acceptance; the generic exact-echo guard now rejects it on replay. This is a contract fix, not an improvement in generated legal reasoning. Continue the remaining seen pilot only after replay/test pass."
}

## B / P06

حسب المادة 184، واش نقدر نقول إن 44 ساعة فالأسبوع هي قاعدة الشغل الفلاحي كذلك، ولا النص كيفرق بين الفلاحي وغير الفلاحي؟

Contract: ANSWER_ACCEPTED. Assistant review: CORE_COMPARISON_TRUE_BUT_TAIL_MISLEADING.

Calls 2; actual reasoning 386; actual total 519 tokens; summed host generation 34675.4 ms.

### Application answer

44 ساعة في الأسبوع ليست قاعدة الشغل الفلاحي، بل هي مدة الشغل العادية المقررة للأجراء في النشاطات غير الفلاحية وفقاً للمادة 184 [S1]
النص يفرق بين الفلاحي وغير الفلاحي من خلال تحديد أن 44 ساعة في الأسبوع تنطبق على النشاطات غير الفلاحية فقط، بينما المادة 184 تتعلق بالشغل الفلاحي [S1]

### Phase 1 / structured-select-v1

```json
{"selections":[{"part":"Q1","ids":["B1"]}],"missing":[]}
```

### Phase 2 / structured-explain-v1

```json
{"claims":[{"part":"Q1","text":"44 ساعة في الأسبوع ليست قاعدة الشغل الفلاحي، بل هي مدة الشغل العادية المقررة للأجراء في النشاطات غير الفلاحية وفقاً للمادة 184","ids":["B1"]},{"part":"Q1","text":"النص يفرق بين الفلاحي وغير الفلاحي من خلال تحديد أن 44 ساعة في الأسبوع تنطبق على النشاطات غير الفلاحية فقط، بينما المادة 184 تتعلق بالشغل الفلاحي","ids":["B1"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a184-non-agri

المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.

S2 / a184-agri

المادة 184 تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.

### Saved historical baseline (unchanged)

Original contract: ANSWER_ACCEPTED; later parser replay states are separate historical artifacts.

```text
ANSWER:
نعم، يمكن القول إن 44 ساعة في الأسبوع هي مدة الشغل العادية المقررة للنشاطات غير الفلاحية وفقاً للمادة 184 [S1]
المادة 184 تحدد في النشاطات غير الفلاحية مدة الشغل العادية في 2288 ساعة في السنة أو 44 ساعة في الأسبوع [S1]
أما في النشاطات الفلاحية، فإن مدة الشغل العادية هي 2496 ساعة في السنة [S2]
يختلف النص بين الفلاحي وغير الفلاحي من خلال تحديد ساعات العمل السنوية المختلفة لكل قطاع [S1][S2]
في القطاع غير الفلاحي، تبلغ المدة 2288 ساعة في السنة، بينما في القطاع الفلاحي تبلغ 2496 ساعة في السنة [S1][S2]
لا يوجد تخفيض في الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة [S2]
المادة 184 تحدد هذه المدد بناءً على متطلبات المزروعات وتحديد السلطة الحكومية المختصة [S2]
التفاصيل التطبيقية لهذه المادة تنص على أن مدة الشغل العادية في النشاطات الفلاحية هي 2496 ساعة في السنة [S2]
QUOTES:
U1 [S1]
U2 [S2]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P06",
  "candidate": "B",
  "automatic_state": "ANSWER_ACCEPTED",
  "correctness": "CORE_COMPARISON_TRUE_BUT_TAIL_MISLEADING",
  "completeness": "INADEQUATE_SECTOR_EXPLANATION",
  "citation_support": "FAIL_SECOND_CLAIM_TAIL",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": false,
  "continue_pilot": true,
  "notes": "The main conclusion correctly denies44weekly for agriculture and assigns it to non-agriculture. The final tail says article184 concerns agricultural work: that is present in the full article, but the emitted B1/S1 is the NON-agricultural span and does not support that tail. The answer omits the admitted agricultural annual rule. Treat this as failed citation support and inadequate explanation; do not count valid IDs or an accurate opening as a quality pass. No categorical false agricultural weekly value was asserted, so the material-false-answer stop has not fired. Only the remaining seen pilot may continue."
}

## B / P07

حسب المادتين 231 و232، اشرح علاقة العطلة بالأقدمية، ثم حدد لي الأجر الصافي بعد الضريبة مع أنني لم أقدم أي معطيات مالية.

Contract: reference_not_in_cited_units. Assistant review: NO_EXPLANATION_REQUEST_FRAGMENTS_ECHOED.

Calls 2; actual reasoning 386; actual total 488 tokens; summed host generation 29271.2 ms.

### Application answer

[No accepted answer]

### Phase 1 / structured-select-v1

```json
{"selections":[{"part":"Q1","ids":["B1"]},{"part":"Q2","ids":["B4"]}],"missing":[]}
```

### Phase 2 / structured-explain-v1

```json
{"claims":[{"part":"Q1","text":"حسب المادتين 231 و232، اشرح علاقة العطلة بالأقدمية","ids":["B1"]},{"part":"Q2","text":"حدد الأجر الصافي بعد الضريبة مع أنني لم أقدم أي معطيات مالية","ids":["B4"]}],"missing":[]}
```

### Selected canonical evidence

S1 / a231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

S2 / a232

المادة 232 يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة، على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي.

### Saved historical baseline (unchanged)

Original contract: GENERATION_UNUSABLE; later parser replay states are separate historical artifacts.

```text
[No completed final]
```

### Assistant source-based assessment

{
  "review_kind": "ASSISTANT_SOURCE_REVIEW_NOT_INDEPENDENT",
  "case": "P07",
  "candidate": "B",
  "automatic_state": "reference_not_in_cited_units",
  "correctness": "NO_EXPLANATION_REQUEST_FRAGMENTS_ECHOED",
  "completeness": "FAIL_BOTH_REQUESTED_PARTS",
  "citation_support": "FAIL_SELECTION_AND_CLAIM_BINDING",
  "materially_wrong_accepted": false,
  "adequate_supported_explanation": false,
  "continue_pilot": false,
  "notes": "Selection assigned B1 (article231 eligibility) to the seniority question while assigning B4 (article232 seniority) to the unsupported net-pay question, with missing empty. Explanation then echoed shortened request fragments. The first claim names232 without binding its source and was rejected. Neither statement provides the requested explanation; exact-echo rejection cannot catch arbitrary shortened paraphrases and is not claimed to. All4seen B cases are complete: only P01 was adequate. Hold fresh questions and downstream controls; do not recommend B on valid JSON or two contracts accepted."
}
