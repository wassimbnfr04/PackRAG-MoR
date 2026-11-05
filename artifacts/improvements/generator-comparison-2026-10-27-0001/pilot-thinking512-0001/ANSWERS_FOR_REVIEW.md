# Qwen3.5-2B comparison: exact answers

Seen MSA cases. Same complete sources as LFM; sampling=thinking512. No semantic promotion.

## F02

حسب المادة 14، قارن مدة اختبار العامل مع مدة اختبار الإطار في العقد غير المحدد المدة، واذكر هل يمكن التجديد وهل يسمح النص بمدة أقل.

### LFM saved greedy baseline

بناءً على المقتطفات الموثقة، إليك الإجابة:

**الخلاصة:**
تحدد المادة 14 مدة اختبار العامل مقارنة بالإطار في العقد غير المحدد المدة، حيث تبلغ مدة اختبار العامل خمسة عشر يوماً، بينما تبلغ مدة اختبار الإطار (والأطر وأشباهها) ثلاثة أشهر. كما تسمح المادة 14 بتجديد فترة الاختبار مرة واحدة [S1].

**النقاط المطلوبة:**

1. **مقارنة مدة الاختبار:** في العقد غير المحدد المدة، تكون مدة اختبار العامل خمسة عشر يوماً، بينما تكون مدة اختبار الإطار (والأطر وأشباهها) ثلاثة أشهر، مما يعني أن مدة اختبار الإطار أطول بكثير من مدة اختبار العامل.

2. **إمكانية التجديد:** نعم، يمكن تجديد فترة الاختبار مرة واحدة وفقاً للمادة 14 [S1].

3. **إجازة المدة الأقل:** ينص النص على أن المادة 14 لا يمكن أن تتجاوز فترة الاختبار في العقود المحددة المدة، ولكن في العقود غير المحددة المدة، تُحدد المدة بشكل محدد (15 يوماً للعاملين و3 أشهر للأطر) ولا يُسمح بتعديلها بشكل عام. ومع ذلك، يُذكر في المقتطف [S2] أن النص يمكن أن يسمح بمدد أقل في عقود الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، مما يشير إلى مرونة في بعض الحالات الخاصة [S2].

**الخلاصة النهائية:**
مدة اختبار العامل (15 يوماً) أقصر بكثير من مدة اختبار الإطار (3 أشهر) في العقد غير المحدد المدة، ويمكن تجديد فترة الاختبار مرة واحدة، بينما لا يُسمح بتجاوز المدد المحددة في العقد غير المحدد المدة، إلا في حالات خاصة من عقود الشغل أو الاتفاقيات الجماعية حيث يمكن النص على مدد أقل [S1][S2].

### Qwen3.5-2B final

*   Wait, I need to check the text again.
        *   **Source [S1]:** "المادة 14 تحدد فترة الاختبار بالنسبة للعقود غير المحددة المدة كما يلي: - ثلاثة أشهر بالنسبة للأطر وأشباههم؛ - شهر ونصف بالنسبة للمستخدمين؛ - خمسة عشر يوما بالنسبة للعمال. يمكن تجديد فترة الاختبار مرة واحدة."
        *   **Source [S2]:** "المادة 14 لا يمكن أن تتجاوز فترة الاختبار، بالنسبة للعقود المحددة المدة، المدد التالية: - يوما واحدا عن كل أسبوع شغل على ألا تتعدى أسبوعين بالنسبة للعقود المبرمة لمدة تقل عن ستة أشهر؛ - شهرا واحدا بالنسبة للعقود المبرمة لمدة تفوق ستة أشهر. يمكن النص في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي على مدد أقل من المدد المذكورة أعلاه."

    *   **Correction:** The question asks about "العقود غير المحددة المدة" (Indefinite-duration contracts) specifically regarding Article 14.
    *   **Question:** Compare testing period for employee vs framework in an indefinite contract. Mention renewal and shorter period.

    *   **Analysis of [S1] for Indefinite Contracts:**
        *   Employee (العمال): 15 days.
        *   Frameworks (الأطر): 3 months.
        *   Renewal: Once allowed.
        *   Shorter period: Not explicitly mentioned in [S1] for indefinite contracts, but [S2] mentions "can be shorter" for *specific* contracts (محددة المدة). However, the question asks about indefinite contracts.
        *   Wait, the question asks: "Compare the testing period for the employee with the testing period for the framework in an indefinite contract".
        *   [S1] says: Indefinite contracts -> Employee: 15 days, Framework: 3 months.
        *   [S2] says: Indefinite contracts (specifically "محددة المدة" - wait, S2 title says "العقود المحددة المدة" but the text says "لا يمكن أن تتجاوز فترة الاختبار، بالنسبة للعقود المحددة المدة").
        *   **Crucial Check:** The question asks about "العقود غير المحددة المدة" (Indefinite contracts).
        *   [S1] explicitly states: "العقود غير المحددة المدة" (Indefinite contracts).
        *   [S2] explicitly states: "العقود المحددة المدة" (Specific contracts).
        *   So, for the question, I must use [S1] for the indefinite contract comparison.
        *   [S1] says: Employee = 15 days. Framework = 3 months.
        *   [S1] says: Renewal = Once allowed.
        *   [S2] says: For specific contracts, testing period cannot exceed 1 day per week for <6 months contracts (max 2 weeks), 1 month for >6 months contracts. It also says "can be shorter" (يمكن النص في عقد الشغل... على مدد أقل).
        *   **Wait, the question asks about indefinite contracts.**
        *   [S1] is the only source for "Indefinite contracts" (العقود غير المحددة المدة).
        *   [S2] is for "Specific contracts" (العقود المحددة المدة).
        *   The question asks: "According to Article 14, compare the testing period for the employee with the testing period for the framework in an indefinite contract".
        *   So I must rely on [S1] for the indefinite contract comparison.
        *   Does [S1] mention renewal? Yes ("يمكن تجديد فترة الاختبار مرة واحدة").
        *   Does [S1] mention shorter period? No, it lists the minimums. It doesn't explicitly say "you can choose a shorter period" for indefinite contracts in the same way [S2] does for specific contracts.
        *   However, the question asks "هل يسمح النص بمدة أقل" (Does the text allow a shorter period).
        *   [S1] lists the minimums (15 days for employees, 3 months for frameworks). It does not explicitly state that a shorter period is allowed for indefinite contracts, unlike [S2] which says "can be shorter" for specific contracts.
        *   Wait, I need to check if [S1] implies a shorter period is allowed. It says "Three months for frameworks... 15 days for employees".

Native stop: limit; output tokens: 1536; structural check: GENERATION_UNUSABLE.

### Exact supplied evidence

[S1] article 14

المادة 14 تحدد فترة الاختبار بالنسبة للعقود غير المحددة المدة كما يلي: - ثلاثة أشهر بالنسبة للأطر وأشباههم؛ - شهر ونصف بالنسبة للمستخدمين؛ - خمسة عشر يوما بالنسبة للعمال. يمكن تجديد فترة الاختبار مرة واحدة.

[S2] article 14

المادة 14 لا يمكن أن تتجاوز فترة الاختبار، بالنسبة للعقود المحددة المدة، المدد التالية: - يوما واحدا عن كل أسبوع شغل على ألا تتعدى أسبوعين بالنسبة للعقود المبرمة لمدة تقل عن ستة أشهر؛ - شهرا واحدا بالنسبة للعقود المبرمة لمدة تفوق ستة أشهر. يمكن النص في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي على مدد أقل من المدد المذكورة أعلاه.

## F08

حسب المادتين 231 و232، وضح كيف تدخل الأقدمية في مدة العطلة وحد مجموعها؛ ثم ما أجل تقادم المطالبة بالتعويض عن العطلة حسب المقتطفات؟

### LFM saved greedy baseline

بناءً على المقتطفات المقدمة، إليك الإجابة:

**الخلاصة المباشرة:**
تحدد المادة 231 من القانون أن كل موظف قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل يستحق عطلة سنوية، وتحدد مدتها حسب جدول محدد. وتحدد المادة 232 أن مدة العطلة السنوية تضاف إليها يوم ونصف يوم من أيام الشغل الفعلي عن كل فترة شغل كاملة (خمس سنوات متصلة أو غير متصلة)، بشرط ألا يتجاوز المجموع الإجمالي 30 يوماً من أيام الشغل الفعلي.

**توضيح النقاط المطلوبة:**

**1. دور الأقدمية في مدة العطلة وحدها:**
- الأقدمية تُحدد الأهلية للحصول على العطلة السنوية؛ حيث يستحق الموظف العطلة إذا قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل [S1].
- تُحسب مدة العطلة السنوية بناءً على الأقدمية: يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل لجميع الموظفين [S1].
- يُضاف إلى ذلك يوم ونصف يوم عن كل فترة شغل كاملة (خمس سنوات على الأقل) [S2].
- لا يجوز أن يتجاوز مجموع مدة العطلة السنوية 30 يوماً من أيام الشغل الفعلي [S2].

**2. أجل تقادم المطالبة بالتعويض عن العطلة:**
- لا تحتوي المقتطفات المقدمة على أي نص يُحدد مدة تقادم المطالبة بالتعويض عن العطلة. [S1][S2]

**الخلاصة:**
الأقدمية (العمل ستة أشهر متصلة) هي الشرط الأساسي للحصول على العطلة السنوية، وتُحسب مدتها حسب جدول محدد (1.5 يوم/شهر للكل، 2 يوم/شهر لمن تحت 18 سنة) [S1]. أما الحد الأقصى للمجموع، فيُحدده القانون بحد 30 يوماً من أيام الشغل الفعلي [S2]. أما بخصوص مدة تقادم المطالبة بالتعويض، فلا يوجد ذكر في المقتطفات المرفقة، لذا لا يمكن الإجابة على هذا الجزء بناءً على المصادر المتاحة.

### Qwen3.5-2B final

).
    *   **Question Analysis:** The question asks about "الأقدمية" (Seniority) entering the vacation period.
    *   **Source Text Analysis:**
        *   [S1] Article 231: "يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها..." (Whoever works for six months continuously... is entitled to annual vacation...). It specifies the calculation: "يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل" (Half a day and half a day of actual work days per month of work). It mentions exceptions (contract, collective agreement, internal rules, custom).
        *   [S2] Article 232: "يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة..." (Add half a day and half a day of actual work days per full period of work, lasting five years continuous or not...). It has a limit: "على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي" (Such addition shall not raise the total vacation days to more than thirty days of actual work days).
    *   **Problem:** The question asks about "الأقدمية" (Seniority) entering the vacation period.
    *   **Observation:** The provided text [S1] and [S2] does *not* mention "الأقدمية" (Seniority) explicitly in the context of entering the vacation period. It talks about "الشغل" (Work) and "الشغل الفعلي" (Actual Work).
    *   **Constraint 9:** If a part is difficult due to missing data, answer the supported part and clearly state the limits for the other part.
    *   **Constraint 10:** Do not add rules or facts outside the source text.
    *   **Constraint 11:** Cite source numbers like [S1] for factual paragraphs.
    *   **Constraint 12:** Do not invent references or references.
    *   **Constraint 13:** Answer in Arabic Fusha.

    *   **Wait, I need to check the text again.**
    *   [S1] Text: "يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة."
    *   [S2] Text: "يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة، على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي."

    *   **Critical Finding:** The text provided does *not* contain information about "الأقدمية" (Seniority) entering the vacation period. It talks about "الشغل" (Work) and "الشغل الفعلي" (Actual Work).
    *   **Question:** "حسب المادتين 231 و232، وضح كيف تدخل الأقدمية في مدة العطلة وحد مجموعها؛ ثم ما أجل تقادم المطالبة بالتعويض عن العطلة حسب المقتطفات؟" (According to Articles 231 and 232, explain how seniority enters the vacation period and their total; then, what is the statute of limitations for claiming compensation for the vacation according to the text?)
    *   **Constraint 9:** If a part is difficult due to missing data, answer the supported part and clearly state the limits for the other part.
    *   **Constraint 10:** Do not add rules or facts outside the source text.
    *   **Constraint 11:** Cite source numbers like [S1] for factual paragraphs.
    *   **Constraint 12:** Do not invent references or references.

    *   **Wait, I need to check if there is a misunderstanding.** The question asks about "الأقدمية" (Seniority). The text provided is about "الشغل" (Work) and "الشغل الفعلي" (Actual Work). There is no mention of "الأقدمية" in

Native stop: limit; output tokens: 1536; structural check: GENERATION_UNUSABLE.

### Exact supplied evidence

[S1] article 231

المادة 231 يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.

[S2] article 232

المادة 232 يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة، على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي.
