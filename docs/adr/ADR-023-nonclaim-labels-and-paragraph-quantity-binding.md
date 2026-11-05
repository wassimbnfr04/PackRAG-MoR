# ADR-023: Preserve non-claim labels and bind quantities per cited paragraph

Date: 2026-10-28. Status: host contracts/replay complete, all1,512 regressions pass.
No new native call, default/Android promotion or semantic-quality completion.

The integrated FR14 answer correctly explains the five-year increment, total cap
and missing deadline, with actual automatically retrieved sources and bound factual
citations. The old plain validator rejects its isolated `Explication des points
demandés :` label as an uncited paragraph. That label makes no source claim. Do not
regenerate, insert citations, rewrite claims or hide the historical rejection.

Keep `plain-grounded-fr-v1` reproducible. Add `plain-grounded-fr-v2`, same model-facing
instructions and budgets, with a finite language/UI list of non-claim section labels
exempt only from the paragraph citation requirement. Arbitrary/factual headings,
unknown citations and truncated/control-bearing outputs still reject. Original final
text is returned unchanged. Do not exempt every short/colon-terminated paragraph.

Strengthen numeric binding: each factual paragraph's quantities must be supported
by that paragraph's cited sources or safeguarded attributed user data, not any
source cited elsewhere in the whole answer. Preserve global offsets in provenance.
This does not establish semantic entailment: a duration cap can still be wrongly
described as a deadline even when the same number occurs in a cited source.

Separate final validation from reasoning removal. The LFM buffer entry still
requires its actual reasoning delimiter; an already verified final can be checked
directly without fabricating a closing token. This is used for replay only here,
not an untested Qwen/product adapter.

Run contracts/regressions, then replay the five actual saved final/source pairs in
a new output directory. No native inference or evaluator-provided context. Record
the original and replayed states separately. The broad maternity failure remains
materially wrong; FR12's extra omitted consultation qualifier remains a strict
completeness defect. Neither is repaired by layout validation. All source/pilot
quality and physical-phone gates remain independently required.
