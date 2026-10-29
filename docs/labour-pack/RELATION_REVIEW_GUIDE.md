# Reviewing relation candidates

A detected reference is a place to investigate. It does not establish that every
answer using the first article must include the referenced article.

1. Read the exact source span and the complete referring/referenced articles in
   the SAME edition. Check the PDF and the documented collection divergences.
2. Identify what information the link supplies: definition, exception, condition,
   sanction scope, procedural step, background or external regulation.
3. Record direction and applicability explicitly. A penalty article citing a rule
   does not make that penalty essential to every question about the rule. A topic
   neighbour is not a prerequisite. A missing external decree is a gap,not content
   the pack can invent. Arabic2021links are not French2011dependencies.
4. Only propose mandatory=true when omission of the target makes the selected
   rule incomplete for the stated applicability. Write a source-based justification
   and a machine-checkable applicability condition before runtime use. If that
   cannot be expressed reliably,leave it nonmandatory and report the limitation.
5. Assistant review may set dev_reviewed only with recorded justification. Only
   the owner can set owner_verified with an actual review record. The blank owner
   columns in relations_review.csv must remain blank until that input exists.

Current extraction leaves ALL links extracted_candidate and nonmandatory.
This avoids fabricated approval;it also means a complete semantic dependency graph
has NOT been delivered. L4candidate-reference expansion must be labelled as an
ablation,not promoted into automatic production evidence admission. Source text
always retains its qualification even when its external detail is unresolved.
