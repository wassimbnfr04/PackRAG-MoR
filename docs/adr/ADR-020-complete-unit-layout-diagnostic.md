# ADR-020: Preserve evidence words while separating annotated units for reading

Date: 2026-10-27. Status: diagnostic completed; no product integration/promotion.

Both small generators confuse the scopes of adjacent provisions in flat, single-line
passages. The Qwen direct/greedy control is fluent but still prohibits shorter
probation and invents a claim deadline from a leave-duration cap. Its bounded thinking
control did not produce complete answers. Do not promote or download another model
before checking the evidence representation itself.

Introduce an optional **complete unit layout** built from existing validated source
spans. Keep every non-whitespace canonical character, in order, with the same source
IDs and source hashes. Separate annotated units by blank lines. Reject gaps that
drop qualifications, overlapping/altered spans and boundaries that split words.
Unannotated sources keep their entire existing text. This does not invent roles,
restore claimed original PDF layout, alter embeddings, or rewrite generated claims.

This is deliberately a source-presentation control, not oracle selection: **all**
units of each previously supplied chunk remain. On seen F02/F08, compare exactly
the same questions/model/template/greedy settings and 1,024-token output ceiling,
changing only this whitespace view. Maximum two additional Qwen calls (twelve
cumulative comparison calls). Existing outputs remain immutable. Fresh evaluation
and app promotion remain held until source-based review.

The generic view can later serve any annotated pack. A successful two-case control
would justify integration/fresh testing; it does not establish broad retrieval,
Arabic expertise or phone speed. If it fails, record the failure rather than
claiming annotation formatting fixes small-model source reasoning.

Outcome: 21 combined layout/comparison contracts passed; both actual controls
completed at EOS but retained material source errors. F02 still prohibits shorter
periods; F08 still invents a claim deadline and wrong seniority increments. Ledger
ends at twelve Qwen calls. Keep the optional view experimental. Exact finals,
sources, costs and source-based review are recorded in
`docs/GENERATOR_COMPARISON_REVIEW_2026-10-27.md` and the versioned layout output.
