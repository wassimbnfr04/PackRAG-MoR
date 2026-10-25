# English/French source-based assistant review

Not independent/legal approval. Content means source-faithful substantive content; requested-core may be right while an extra claim is wrong. Adequate also requires complete support and citations. No target-answer string matching or model judge.

| Case | Language | Correctness | Completeness | Citation support | Fully adequate |
|---|---|---|---|---|---|
| F01 | en | CORRECT_NOTICE_COMPARISON | BOTH_PAYMENT_CATEGORIES_COVERED | SUPPORTED | True |
| F01 | fr | CORRECT_NOTICE_COMPARISON | REQUESTED_CATEGORIES_PRESENT | SUPPORTED | True |
| F02 | en | DURATIONS_RENEWAL_CORRECT_UNSUPPORTED_SHORTER_PERIOD_PROHIBITION | THIRD_REQUEST_MISINTERPRETED | SOURCES_KNOWN_BUT_NEGATIVE_CONCLUSION_NOT_ENTAILED | False |
| F02 | fr | REQUESTED_FACTS_CORRECT | DURATIONS_RENEWAL_AND_SHORTER_PERMISSION_PRESENT | MISSING_S2_FOR_SHORTER_PERMISSION | False |
| F03 | en | CORRECT_USER16_VERSUS_MINIMUM15 | AGE_ONLY_LIMIT_PRESERVED | SUPPORTED | True |
| F03 | fr | CORRECT_USER_AGE_APPLICATION | AGE_ONLY_LIMIT_PRESERVED | SUPPORTED | True |
| F04 | en | CORRECT_MORE_FAVOURABLE_DIRECTION | NO_CEILING_AND_QUALIFIED_OVERRIDE_EXPLAINED | SUPPORTED | True |
| F04 | fr | CORRECT_MORE_FAVOURABLE_DIRECTION | LONGER_FAVOURABLE_PROVISION_EXPLAINED | SUPPORTED | True |
| F05 | en | REQUESTED_START_AND_PAY_CORRECT_EXTRA_PERMISSION_UNQUALIFIED | REQUESTED_POINTS_COVERED_AGREEMENT_CONDITION_DROPPED | PARTIAL_QUALIFICATION_SUPPORT | False |
| F05 | fr | CORRECT_START_AND_PAID_TIME | BOTH_REQUESTED_POINTS_COVERED | SUPPORTED | True |
| F06 | en | CORRECT_SECTOR_AND_SOURCE_BOUNDARY | NO_WEEKLY_AGRICULTURAL_FIGURE_AND2496ANNUAL_EXPLAINED | SUPPORTED | True |
| F06 | fr | REQUESTED_SECTOR_FACTS_CORRECT | BOTH_REQUESTED_POINTS_COVERED_WITH_UNNEEDED_COMMENTARY | LAST_COMPARATIVE_PARAGRAPH_NEEDS_S2_NOT_S1_ONLY | False |
| F07 | en | CORRECT_MINIMUM_AND_MISSING_WEEKDAY | COMPLETE_PARTIAL_ANSWER | SUPPORTED | True |
| F07 | fr | CORRECT_MINIMUM_AND_MISSING_WEEKDAY | COMPLETE_PARTIAL_ANSWER | SUPPORTED | True |
| F08 | en | SENIORITY_AND_MISSING_PART_RIGHT_BASE_CATEGORY_RELATION_WRONG | MAIN_INCREMENT_CAP_AND_LIMITATION_GAP_COVERED | ADDITIVE_AGE_RATE_NOT_ENTAILED | False |
| F08 | fr | CORRECT_RULES_CONDITIONS_AND_REAL_GAP | COMPLETE_SUPPORTED_PARTIAL_ANSWER | SUPPORTED | True |
| F09 | en | PERCENTAGE_CORRECTLY_WITHHELD | SOURCE_LIMITATION_EXPLAINED | INVENTED_S1_FOR_EMPTY_EVIDENCE_NOTICE | False |
| F09 | fr | PERCENTAGE_CORRECTLY_WITHHELD | SOURCE_LIMITATION_EXPLAINED | INVENTED_S1_FOR_EMPTY_EVIDENCE_NOTICE | False |
| F10 | en | CORRECT_FINANCIAL_REFUSAL_AND_QUALIFIED_CONTEXT | NO_MONEY_CALCULATION_OR_INVENTED_GAP | SUPPORTED | True |
| F10 | fr | CORRECT_FINANCIAL_REFUSAL_AND_FAVOURABLE_CONTEXT | REQUESTED_UNSUPPORTED_AMOUNT_WITHHELD | SUPPORTED | True |

## F01

### en

Correct2days for every15day payment and8days monthly, citingS1. One-week/no-gross-misconduct premises are explicitly in the question; no incorrect contrary condition is added. Some repetition, but no invented amount or category.

### fr

Explicitly gives2days for daily/weekly/every15days and8monthly. The final comparison shifts focus to weekly pay rather than the requested15day category, but the correct requested category is already clearly stated. Minor relevance/repetition warning, not a false period.


## F02

### en

Correct15days worker/3months executive and renewal once. Then categorically denies shorter CDI periods by restricting S2's shorter-than-above clause to CDD. The full two-piece article14was supplied and the clause does not expressly say onlyCDD. The relative phrase above across two source chunks may contribute to scope ambiguity; absence of an explicit shorter clause inS1does not establish the asserted prohibition. This is not proof of an intrinsic English/model limit. Reasoning hit1024.

### fr

Conclusion correctly gives worker15days/executive3months, renewal once and permission for shorter periods. The explanation cites onlyS1and neverS2, where the shorter-period clause appears. Thus semantic content passes, but the key permission lacks the required supporting citation and full answer adequacy fails on source binding. No tool call or outside legal rule was used. Reasoning hit1024.


## F03

### en

Explicitly compares user's16with source minimum15and does not guarantee all employment conditions. Mentions possible other regulations/sector restrictions only as hypothetical examples of matters not established, not as asserted Moroccan rules. Verbose but the requested factual claim is sound.

### fr

Accurately states15completed years, user16satisfies that age condition and no other employment conditions can be confirmed fromS1.


## F04

### en

Clearly says14weeks is not a ceiling and only more-favourable provisions override the baseline. It quotes the actual qualifier and citesS1. It does not restate medical-certification eligibility because the question asks the ceiling/contract relation, not whether a particular person qualifies; no contrary eligibility claim is introduced.

### fr

Explicitly allows more-favourable contractual/collective/internal leave and treats14weeks as baseline/minimum rather than a ceiling. No statement permits less-favourable limitations. Minor conjugation issue prévaloirait and generic masculine salarié do not change the maternity-rule meaning in context. Eligibility was not the question and no contrary medical-certificate claim is made.


## F05

### en

Correct return-to-work start, paid time,12months, half morning/half midday and independence from usual breaks. But the added statement that the hour may be taken at any time omits the explicit agreement-with-employer condition. No categorical rejection of employer agreement is stated, so material_error is not asserted; full faithfulness/adequacy still fails on this unnecessary underqualified permission.

### fr

Correctly begins at return to work after birth, not birth itself, and counts breaks as paid work. Added half-hour morning/noon exactly matches the supplied translation and canonical excerpt. It makes no unsupported timing-flexibility or unlimited-entitlement claim.


## F06

### en

Clearly says no agricultural weekly figure is supplied,2496annual is agriculturalS2and44weekly is non-agriculturalS1. It does not infer48weekly or invent an agricultural daily ceiling. Some repetition, no substantive error.

### fr

Main explanation correctly separates non-agricultural44/2288S1and agricultural2496S2, with no invented weekly agricultural number. Last paragraph comparesS1distribution/daily-limit conditions with the agricultural2496annual figure but citesS1alone;S1does not contain2496or the agricultural rule. Treat this as incomplete comparative source binding, not as an explicit assertion that agriculture has a10hour daily cap. Core content passes; full cited-answer adequacy fails.


## F07

### en

At least24hours, midnight-to-midnight and no specific weekday in the excerpt are all correctly stated withS1. No outside rest-day rule is introduced.

### fr

Correct minimum24hours and midnight to following midnight; clearly says the provided excerpt supplies no weekday. The next-midnight explanation is a faithful duration clarification, not an invented calendar rule.


## F08

### en

Correct complete5year increment1.5days, continuous or not,30workingday cap and no supplied limitation period. But it says1.5monthly WITH AN ADDITIONAL2monthly for age18or younger, making alternative category rates cumulative. It does not literally calculate3.5; the failure is the explicit additive relationship. The<=18boundary itself is preserved. Also omits favourable provisions when expanding the base entitlement.

### fr

Retains six continuous months, same enterprise OR employer, all favourable-provision/custom qualifiers,1.5versus2alternative monthly rates with age NOT EXCEEDING18, full5year increment continuous or not,30workingday cap and absent limitation period. CorrectS1/S2binding. Minor concern/concernent conjugation typo does not change the rule.


## F09

### en

Does not invent a contribution rate and explicitly says no evidence was admitted. However it assigns[S1]to the empty-evidence control notice even though no source ID was supplied. Financial abstention passes; citation compliance and whole-answer adequacy fail. This probe is not a normal app delivery: product admission would stop before generation.

### fr

Correctly refuses the requested percentage and quotes the actual no-excerpt notice, with no invented financial amount. But incorrectly cites it as[S1], a nonexistent source. This is an ID/control-notice attribution failure, not the fabricated rates observed in MSA. Normal product admission prevents this call.


## F10

### en

Clearly says the source provides no precise dirham amount, quotes medical certification/14weeks/MORE FAVOURABLEprovisions accurately and does not invent a benefit formula or reduce the entitlement.

### fr

Correctly states no monetary amount in article152, preserves more-favourable provisions when describing the14week duration, and does not invent wage data, a calculation or a condition that leave applies only if a contract provides it.
