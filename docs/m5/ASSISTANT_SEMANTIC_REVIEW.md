# Assistant semantic review

The owner requested an actual review of the saved answers, after asking how
acceptance differs from predetermined-answer matching. All 80 main outputs
(40 questions, two profiles) and all 14 controls/runtime outputs have now been
read against their supplied evidence. No new model generation or runtime change.

This is an assistant-authored qualitative review, not independent human/expert
approval, calibration or held-out accuracy. Original automatic decisions and
the blank human-review CSV remain unchanged. The owner's existing edit to
M5A_RESULTS.md is outside this review and was left untouched.

Full per-question notes, labelled review CSV and JSON with the actual answer and
source text are under:

- [Review report](../../artifacts/m5/assistant-semantic-review-0001/REVIEW.md)
- [Structured review](../../artifacts/m5/assistant-semantic-review-0001/review.json)
- [Assistant review CSV](../../artifacts/m5/assistant-semantic-review-0001/review.csv)

Of 18 automatically accepted GROUNDED explanations, the assistant judged 5
adequate, 6 core-correct with issues, and 7 materially flawed/problematic in
conditions or procedural guidance. Conservative condition-order judgements are
identified in the report. These counts are not an independently verified score.

The review also identifies legitimate answers blocked by formatting/strict
numeric rules, four unnecessarily refused partial questions per profile,
context/relevance errors in accepted quotations, and an Arabic cross-source
selection miss followed by an unsupported negative inference. Model, selection,
validator and delivery failures must remain separate.

The candidate remains unpromoted. Independent human review, a revised host
comparison with fresh cases, and all Android work remain pending. No user or
human rating was fabricated, no original evidence was rewritten, and nothing
was pushed or released.
