# Substantive answer review

I reviewed all 320 recorded question–answer pairs against the evidence. Each checkpoint answered the same 80 questions. The original answers, evidence selection and prior diagnostic reports are preserved. This review was performed with model names visible.

## Scores

| Model | Overall | Existing questions | Fresh questions | All labeled articles supplied | At least one labeled article missing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gemma 4 E2B | **58/80 (72.5%)** | 50/62 | 8/18 | 50/61 | 1/12 |
| Qwen3.5 2B | **49/80 (61.25%)** | 40/62 | 9/18 | 42/61 | 0/12 |
| LFM2.5 2.6B | **47/80 (58.75%)** | 37/62 | 10/18 | 40/61 | 0/12 |
| LFM3 1.7B | **44/80 (55.0%)** | 35/62 | 9/18 | 36/61 | 1/12 |

The evidence columns cover 73 supported or partially answerable questions. All four models correctly abstained on the seven unsupported controls. On the four questions deliberately missing a user fact or external document, every model answered two correctly. By question language, the scores were Gemma 56/74 French and 2/6 English, Qwen 46/74 and 3/6, LFM2.5 44/74 and 3/6, and LFM3 41/74 and 3/6. Those are substantive scores grouped by input language.

## How answers were scored

- Awarded one point when the answer gave the correct result on the materially requested parts. For a question lacking a necessary user fact, the answer could earn full credit by giving the applicable rule and identifying the missing fact.
- Awarded zero when the answer got a requested threshold, trigger, rate, condition, scope or outcome wrong, omitted a material requested part, or gave unresolved conflicting guidance. A correct yes or no built on an unrelated rule did not establish the answer. Irrelevant extras were disregarded unless they changed the practical answer.
- Citation syntax, output language, verbosity, protocol markers and stopping reason did not carry separate penalties. A response ending at the cap could earn credit for a complete, correct answer already present. Article labels pointed to source text for review. The score was a judgment on meaning, with no reference-string comparison.
- When a required article was absent from the prompt, I checked the local canonical article separately and distinguished it from supplied evidence. A defensible refusal on a question the pack could answer remained an end-to-end miss. Conversely, LFM3's correct strike-replacement result was credited on substance, with its reliance on a narrower parallel provision explicitly recorded.

## What the matched results show

Gemma's overall lead comes from the 62 existing questions. LFM2.5 led the 18 fresh wordings by one answer over Qwen and LFM3 and two over Gemma. This is one unblinded review of a development set, with six English items and 18 fresh wordings.

All four answered 25 questions correctly and missed 12 together. On ten of those shared misses, the prompt lacked at least one labeled article. The other two were the indemnity-period question, DEV-028-fr, and the 05:30 overtime question, GPU-NEW-15-en. The latter had the applicable rate table in the prompt. None of the four correctly applied it to both sectors and the weekly rest day.

The full review also resolves a point from the preliminary notes. On GPU-NEW-04-fr, LFM3 explicitly applied the correct 25% and 50% ordinary-day rates at 20:30 in its application paragraph. LFM2.5 gave the same correct requested values. Both earned credit for those values and the correct annual hours. Their extra rule statements still contain errors, recorded in the review.

[All 320 grades with questions, exact answers, supplied evidence, and reasons](substantive-review-0001.csv) · [Compact verdicts](substantive-review-0001.psv) · [Verified counts](substantive-review-0001-summary.json)
