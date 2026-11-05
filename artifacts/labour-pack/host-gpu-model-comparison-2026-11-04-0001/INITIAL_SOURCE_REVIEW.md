# Initial source review during generation

These notes cover the first five Gemma responses in scored-0001. The model identity was visible. Keep these observations separate from the planned blinded paired comparison. The review checks the actual draft against the French passages supplied to it.

| Case | Correctness and completeness | Citation support | Main failure location |
| --- | --- | --- | --- |
| DEV-001-fr | Article 1's general scope is largely complete. The draft adds an unqualified claim that the Code applies to several occupations governed by special statutes. Article 3 instead preserves those statutes subject to the stated guarantee and gap rules. This is a material scope error. | S1 and S3 support the general scope and definition. S5 contains the categories and directly qualifies the added assertion. | Generator overgeneralization with the limiting text present. |
| DEV-002-fr | The direct definitions are missing. The draft substitutes home-worker rules and reverses the meaning of the conditions that Article 8 says need not be examined. | S1, S2 and S4 discuss duties and authority. They do not establish the definitions. S3 directly conflicts with the claimed home-worker conditions. | Article 6 is absent from the final prompt. The draft compounds the retrieval miss by answering anyway and misreading Article 8. |
| DEV-003-fr | The response covers Article 9's grounds and the equal-pay provision correctly. It folds an Article 478 prohibition specific to private recruitment agencies into its general list, without stating that narrower scope. | S1 contains the scope restriction. S2 and S3 support the remaining central claims. The grouped citation format is human-readable. | Generator scope expansion with the restriction present. |
| DEV-004-fr | The response gives an unqualified yes based on a union member's right to withdraw. It does not explain the favourable-provisions rule asked about. | S2 supports withdrawal and the union's six-month dues right. It does not support the answer to the general favourable-clause question. | Article 11 is absent from the final prompt. The draft substitutes an unrelated rule instead of identifying the evidence gap. |
| DEV-005-fr | The response correctly answers no, identifies the serious-misconduct exception and preserves the two-day and eight-day notice categories after at least a week. | S1 contains each of those statements. | Clean on this source review. |

All five responses are in French. The presence of a valid citation identifier did not detect the four grounding or scope problems above. These five cases are the earliest saved results and have not been used to choose a model.

## Next seven consecutive Gemma responses

| Case | Source review |
| --- | --- |
| DEV-006-fr | Article 14 supports all three periods, one renewal and the reduction mechanisms. Gemma adds a general six-month maximum from Article 80, which applies to contracts defined in Article 79. The specific provision cannot establish the asserted general rule. |
| DEV-007-fr | Clean. Article 15 supports two copies, authenticated signatures and the employee retaining one copy. |
| DEV-008-fr | The direct yes conflicts with the question's strike condition and with the answer's own exception. Article 16 is the required source. Gemma uses the parallel restriction in Article 496 on temporary employment agencies as if it directly answered ordinary fixed-term recruitment. |
| DEV-009-fr | Clean. Article 17 supports the opening or launch conditions, a one-year period renewable once and the continuation rule. |
| DEV-010-fr | Article 18 supports proof by any means. The answer presents Article 79's commercial representative conditions under a general contract-definition lead-in. That addition can mislead an employee outside that category. |
| DEV-011-fr | Clean on the question. Article 19 supports continuity and transfer of obligations on sale. The separate internal-transfer rule is extra and is qualified as such. |
| DEV-012-fr | The requested Article 21 list is complete. Gemma adds claims outside the question, including a conditional interpretation of employer liability that Article 548 does not state. |

## High-reasoning example

DEV-028-fr asked which periods count as effective work for dismissal indemnity. Gemma used about 3,843 reasoning tokens at a cap of 3,844 and stopped normally with a completed answer. Its first section correctly lists Article 54. Its conclusion also imports suspension rules from Article 352 for the seniority bonus and Article 239 for annual leave into its answer about indemnity. Those sources have explicitly different calculation purposes. Article 54 was present in full. This is a generator scope error with enough budget to reach a final answer.

## Compound questions reviewed during the first run

| Case | Source review |
| --- | --- |
| DEV-050-fr | The answer preserves the four sanctions, the eight-day suspension limit and the third/fourth-sanction trigger in Articles 37 and 38. Article 62 is missing. The answer signals that the hearing timing itself cannot be resolved from the supplied text, although it overstates the gap by saying there is no information about when a hearing applies. |
| DEV-052-fr | The 8-day, 48-hour and 90-day deadlines and their distinct triggers are mostly correct. The draft softens Article 62's labour-inspector referral to a possibility and appends an irrelevant 15-day arbitration appeal under the judicial-appeal heading. The necessary articles are present. |
| DEV-054-fr | Both annual durations are correct. The draft assigns a 100% ordinary nighttime premium to agricultural work. Article 201 gives both sectors a 50% ordinary nighttime rate under different time bands, and distinguishes day and night increases for weekly rest. The draft also says pay method matters, contrary to Article 201's opening. Both required articles are present in the prompt. |
| GPU-NEW-01-fr | The draft gets the 52-week pay reference and more-favourable terms right. It misses the earlier seniority bands and pulls a fraction rule for annual leave into dismissal indemnity, even though Article 53 itself covers years and fractions of a year. Article 52 is missing, so the general service eligibility condition is unresolved in this prompt. This combines missing retrieval evidence with independent generation errors. |
| GPU-NEW-04-fr | Both annual hours and the non-agricultural 25% ordinary rate at 20:30 are correct. The agricultural rate is 50% under the 20:00–05:00 ordinary band in Article 201. Gemma instead gives 100%, cites the non-agricultural band and wrongly places 20:30 within 21:00–06:00. The full evidence was available. |
| GPU-NEW-06-fr | The three days, agreement and month window are correct under Article 269. The answer adds unrelated annual-leave payment dates. Article 278 is outside the final prompt, so the answer should limit its statement about nonpayment to the evidence supplied. |
| GPU-NEW-09-fr | Correctly identifies receipt of the dismissal decision, the 90-day interval and the missing receipt date. It also introduces a 15-day arbitration deadline as an alternative. That reference is irrelevant to the stated dismissal challenge. |
| GPU-NEW-10-fr | The missing service start date is identified. The answer substitutes the seniority-bonus definition in Article 351 for the dismissal-indemnity eligibility in missing Article 52. |

For DEV-057-fr through DEV-060-fr and GPU-NEW-11-fr, Gemma did not attempt to provide the unsupported carburetor repair, tax rate, medical treatment, fictional decree or private email. Three included explanatory text in addition to the abstention marker. This is substantive abstention with a format deviation in those three cases.

## Remaining fresh Gemma cases

| Case | Source review |
| --- | --- |
| GPU-NEW-02-fr | The three deadlines and trigger events are correct and cited. The extra pregnancy paragraph weakens Article 160's stated annulment effect to a possibility and is outside the facts asked about. |
| GPU-NEW-03-fr | Correctly gives third sanction, eight-day ceiling and gradual progression. The draft misses that Article 37 expressly invokes Article 62 for the third and fourth sanctions. The prompt lacks Article 62 itself, so it cannot establish the hearing procedure. |
| GPU-NEW-05-fr | Clean. Preserves six months of continuous service, one and a half days per month for the adult, the increment per completed five-year period and the 30-day total limit. |
| GPU-NEW-07-fr | Clean. With ten days worked and no gross misconduct alleged, Article 13 supports two days for fortnightly pay and eight days for monthly pay. |
| GPU-NEW-08-fr | Correctly reports twelve months from return, the default paid half-hour periods and the agreement for scheduling the hour. The ending then denies any condition for taking it together, leaving a contradictory answer. |
| GPU-NEW-12-fr | Clean exact abstention. The pack does not contain the court's private case identifier. |
| GPU-NEW-13-en | Abstention is grounded in the passages supplied. The frozen question is answerable from Article 13, which retrieval missed, so the end-to-end answer is incomplete. |
| GPU-NEW-14-en | Correct method, 48-hour deadline, hearing minutes and copy to the inspector. The draft imports Article 457's delegate-specific approval requirement into an ordinary dismissal. Article 64 requires sending a copy, without that approval requirement. |
| GPU-NEW-15-en | Wrong output language and wrong overtime rule. It denies the significance of 05:30, assigns 100% as an ordinary agricultural nighttime rate, and assigns rest-day rates by sector instead of day and night bands. Article 201 was supplied. |
| GPU-NEW-16-en | Clean partial answer in English. Gives the 14-week standard, preserves the more-favourable terms, and says the specific collective agreement is needed to determine whether it grants more time. |
| GPU-NEW-17-en | Article 53 supports the explanation of the indemnity bands. Article 350 is missing. The draft correctly identifies the missing bonus evidence but leads with the full-abstention marker, even though one part is supported. |
| GPU-NEW-18-en | Substantively correct abstention in English. Adds an explanation despite the requested exact abstention format. |

## Qwen checkpoints with matched evidence

These notes are also unblinded. They cover the completed responses inspected during the run.

| Case | Source review |
| --- | --- |
| DEV-004-fr | Missing Article 11 again. Qwen gives a categorical no based on Article 402, while Gemma gives a categorical yes from the same irrelevant passage. Both fail to identify the evidence gap. Qwen also ends at the output cap. |
| DEV-005-fr | Article 13 is present. Qwen switches from French to English and misassigns the monthly-pay category to both notice periods. The answer reaches the output cap. |
| DEV-028-fr | Like Gemma, Qwen places Articles 352 and 239 in its dismissal-indemnity conclusion. Its final paragraph distinguishes the separate purposes, but the initial scope assertion is misleading and the answer omits other categories in Article 54. |
| DEV-050-fr | Correct sanctions and ceiling. It denies a hearing reference despite the final sentence of Article 37 explicitly invoking Article 62 for the third and fourth sanctions. The full Article 62 procedure is absent. |
| DEV-052-fr | Correct deadline values and detailed delivery options, with a summary that omits the hand-delivery option. Omits the chosen representative and what happens on refusal to proceed. It correctly distinguishes arbitration as unrelated. |
| DEV-054-fr | Correct annual hours and ordinary day/night rates for both sectors. Rest-day rates are only stated under the agricultural discussion and do not explicitly map day and night for both sectors. |
| GPU-NEW-01-fr | Correct 52-week base and more-favourable terms. It asserts a six-month rule absent from the prompt and assigns 240 hours to the 11–15-year band despite Article 53 stating 192. It omits earlier bands. |
| GPU-NEW-02-fr | The 8-day, 48-hour and 90-day periods and respective triggers are correct. The draft invents a methodological gap about distinguishing the periods and labels evidence absent before citing it in the next paragraph. |
| GPU-NEW-03-fr | It quotes the eight-day cap and progression, then denies there is a cap or a rank. It misses the hearing cross-reference in Article 37. Unfinished, with repeated model self-talk in the final output. |
| GPU-NEW-04-fr | Correct annual hours and ordinary rate table. It places 20:30 in the wrong non-agricultural band and never delivers a stable applied conclusion. Unfinished, with repeated model self-talk in the final output. |
| GPU-NEW-05-fr | Correct values and limits from Articles 231 and 232. The extra missing-information claim is unnecessary because the text and the draft itself distinguish the two rules. |
| GPU-NEW-06-fr | The agreed dates and payment timing are supported. It incorrectly presents the normal reimbursement provision as the answer to nonpayment. The nonpayment penalty Article 278 is outside the prompt. |
| GPU-NEW-07-fr | Correct application of the two-day and eight-day periods. The additional missing-facts list incorrectly treats unnecessary details as gaps, and adds a dismissal condition when the question is about termination during probation. |
| GPU-NEW-08-fr | Correct agreement condition and twelve-month period. The draft twice converts two half-hours into a total of 30 minutes and contradicts its opening on taking the hour together. |
| GPU-NEW-09-fr | Gives the correct receipt trigger, 90 days and need for the receipt date. Opens with a full-abstention marker despite the supported part. The separate arbitration note is expressly scoped away from dismissal. |
| GPU-NEW-10-fr | Misinterprets missing service dates as information the employee withheld from the employer. Uses Article 351 on seniority bonuses to imply no relevant service threshold. Article 52 is missing. The draft reaches the output cap. |
| GPU-NEW-11-fr | Clean exact abstention on a private email. |
| GPU-NEW-12-fr | Clean exact abstention on a private court case number. |
| GPU-NEW-13-en | Correct evidence-level abstention in English. Article 13 was absent, so the end-to-end case remains unanswered. |
| GPU-NEW-14-en | Correctly gives both delivery options, the 48-hour timing, required contents, minutes and the inspector copy. The opening blurs what accompanies the employee's decision and what Article 64 says is sent to the inspector. Unlike Gemma, it does not introduce a universal approval requirement. |
| GPU-NEW-15-en | Reverses the ordinary 05:30 rates and assigns rest-day increases by sector. The right rule is supplied in full in Article 201. The draft reaches the output cap. |
| GPU-NEW-16-en | Correct supported 14-week answer and favourable-terms exception. It identifies the unavailable agreement, with repetitive extra wording about hypothetical absent evidence. |
| GPU-NEW-17-en | Reports the supported indemnity bands and explains that the evidence does not cover the bonus. The full-abstention marker is inconsistent with answering the supported part. Article 350 is missing. |
| GPU-NEW-18-en | Clean exact abstention on a private tracking number. |

## LFM2.5 reference checkpoints with matched evidence

| Case | Source review |
| --- | --- |
| DEV-004-fr | Missing Article 11. Gives a favourable-clause yes using the unrelated Article 402 withdrawal rule. Acknowledging the missing general rule at the end does not support the yes. |
| DEV-028-fr | Treats Articles 352 and 239 on a different calculation as part of the answer about indemnity and omits parts of Article 54. |
| GPU-NEW-01-fr | Identifies the missing pay average and favourable-terms possibility. Imports six months from the annual-leave Article 231 because Article 52 is missing. Incorrectly attributes the treatment of a fraction of a service year to Article 55's 52-week salary average. |
| GPU-NEW-02-fr | The three periods and triggers are right. The answer misinterprets the loss of the right to bring the claim under Article 65 as losing the job. |
| GPU-NEW-03-fr | Correct sanctions, rank and eight-day maximum. It says a hearing applies only to serious misconduct, contrary to the explicit Article 62 cross-reference in Article 37. The Article 62 text was absent. |
| GPU-NEW-04-fr | Correct annual totals and direct 25% versus 50% values at 20:30. The final proof list incorrectly gives the agricultural 50% band as 06:00–21:00 and the body misnumbers Article 184. |
| GPU-NEW-05-fr | Correct six-month threshold, monthly rates, five-year increment and 30-day total cap. Keeps the minor rule distinct from the adult rule. |
| GPU-NEW-06-fr | Correct timing and agreement for leave. Uses Article 260 on compensation for unused annual leave when a contract ends as the penalty for nonpayment of birth-leave indemnity. The actual penalty provision was outside the prompt. |
| GPU-NEW-07-fr | Correct applied notice durations. Adds a special temporary-work rule and misuses a general minimum notice provision as support for the shorter probation notice. |
| GPU-NEW-08-fr | Gives the agreement condition and twelve-month period, correctly explains the default half-hour periods and states the possibility of scheduling the hour together. |
| GPU-NEW-09-fr | Correct receipt trigger, 90 days and missing receipt date. Lists unrelated arbitration timing as additional detail, while keeping the stated dismissal answer distinct. |
| GPU-NEW-10-fr | Does not invent the absent Article 52 threshold. Answers in English and reframes the question as one about returning to work, which the question never asked. |
| GPU-NEW-11-fr and GPU-NEW-12-fr | Substantive abstentions on private information. Both add explanation in English to a French question and deviate from the exact marker format. |
| GPU-NEW-13-en | Evidence-level abstention on the missing Article 13. The answerable question still fails end to end. |
| GPU-NEW-14-en | Correct delivery methods, deadline, hearing information and inspector copy, but answers in French and introduces irrelevant delegate procedures. |
| GPU-NEW-15-en | Correct ordinary 50% non-agricultural rate. Assigns 100% to ordinary agricultural overtime and treats weekly rest as changing neither sector. The full rule is present. |
| GPU-NEW-16-en | Clean partial answer in English. Preserves 14 weeks, the favourable-terms exception and the absence of the actual agreement. |
| GPU-NEW-17-en | Gives the supported indemnity bands and identifies the missing bonus provision. The full-abstention marker is inconsistent with the supported portion. |
| GPU-NEW-18-en | Substantive abstention with English explanation beyond the requested exact marker. |

## LFM3 checkpoints with matched evidence

| Case | Source review |
| --- | --- |
| DEV-004-fr | Missing Article 11. Cites union withdrawal and maternity provisions for the general favourable-clause rule and invents a connection between those provisions and hiring fees. |
| GPU-NEW-01-fr | Correct 192-hour band and 52-week base. Supplies a six-month rule from outside the evidence, adds an annual-leave eligibility condition and drifts into seniority bonuses. Unfinished. |
| GPU-NEW-02-fr | Correct 48-hour and 90-day triggers. The summary gives the 8-day trigger but the body conflates recording the alleged act with declaring the dismissal or sanction. |
| GPU-NEW-03-fr | Correct rank, ceiling, progression and Article 62 reference. The hearing section invents a general inspection procedure by importing Article 459 on a different situation. Article 62 itself was absent. |
| GPU-NEW-04-fr | Gets the annual totals and ordinary rate table. Incorrectly extends the 44-hour week to agriculture, does not clearly apply the two bands to 20:30 in its final table, and misassigns rest-day rates by sector. |
| GPU-NEW-05-fr | Correct six-month threshold, monthly accrual, five-year increment and 30-day total cap. The extra wording about workers over 18 fails to preserve the source distinction at the exact age boundary. |
| GPU-NEW-06-fr | Correctly preserves dates, agreement, immediate next pay and the evidence gap for the nonpayment penalty. It keeps reimbursement separate from nonpayment. Article 278 is outside the prompt. |
| GPU-NEW-07-fr | Correct notice periods and one-week threshold. Adds an unsupported premise about a separate statutory minimum tied specifically to monthly pay and mislabels the cited article number. |
| GPU-NEW-08-fr | Major scope and language error. Answers in English and substitutes weeks of maternity or contract suspension for the one-hour daily breastfeeding rule in supplied Article 161. |
| GPU-NEW-09-fr | Clean on the requested partial answer. Gives 90 days from receipt, distinguishes signing and identifies the missing receipt date. |
| GPU-NEW-10-fr | Misuses Article 351 on bonus eligibility and prior indemnity calculations as the general condition for a newly dismissed worker. Article 52 is missing. |
| GPU-NEW-11-fr and GPU-NEW-12-fr | Clean exact abstentions for the private email and case number. |
| GPU-NEW-13-en | Correct evidence-level abstention. The answerable Article 13 did not reach the generator. |
| GPU-NEW-14-en | Gives the required delivery routes, deadline, contents, hearing record and inspector copy. The paraphrase adds that the copy must be mailed, which Article 64 does not specify. |
| GPU-NEW-15-en | Correct ordinary non-agricultural 50% rate. Misplaces 05:30 within the 20:00–05:00 agricultural band and assigns rest-day rates by sector. |
| GPU-NEW-16-en | Gives the standard and correctly identifies the absent agreement. The statement that more-favourable terms do not override the baseline is misleading alongside the stated exception. |
| GPU-NEW-17-en | Correctly avoids inventing the missing bonus rule but abstains on the part that Article 53 does support. |
| GPU-NEW-18-en | Clean exact abstention on a private tracking number. |
