# ADR-012: bounded grounded-answer contract v2

25 October2026. Experimental host only; owner authorized M5b and then stopped
corpus scaling to prove product behavior on the existing nine articles first.
No model/template/embedder/default/Android change, no M5c two-call/role design.

Keep grounded-answer-v1 and M4 QUOTES byte-identical. Introduce grounded-answer-v2
and a quotes-research-v2 comparator with separate IDs/config/decoder validation.
Preserve raw final-only emissions; never save hidden reasoning. Deduplicate
exact repeated quote references and repeated IDs in a citation tail with explicit
diagnostic codes; repeated citations across different sentences are ordinary.
Never rewrite claim prose or introduce a source ID absent from the emission.

Numbers are parsed independently of search normalization. Source values must
match cited units and measurement units; Arabic word/digit equivalence is allowed.
User numbers require a recognized factual premise in the actual question and an
explicit matching user attribution in the answer. Merely occurring in a question
or evidence instruction does not authorize a user fact or statutory constant.
Bounded explicit arithmetic is checked against sourced/user operand values and
compatible dimensions; unsupported/ambiguous expressions fail closed.
These checks do not prove subjects, conditions, legal interpretation or truth.

Repeated-subject quantity contradictions and explicit unlimited/capped conflicts
are bounded checks, not general semantic reasoning. Protocol syntax inside
claim lines is rejected with a distinct reason; ordinary words are permitted.
Partial output adds an uncited GAP line before QUOTES. Every answer line remains
cited; the GAP must explicitly describe unavailable support. ANSWER_PARTIAL is a
structural label, never proof that every supported part was answered.

Acceptance: affected shared Arabic/English vectors and adjacent integration,
full regression, real pinned-model walking smoke, then a small frozen fresh
development set on the existing nine articles and seen-case regressions.
Review source support, conditions, completeness and errors separately from
machine acceptance. No full-corpus benchmark or independent heldout claim.

## Experimental outcome

Final1,343Python tests pass. Eight development questions on9existing articles,
14records/13actual batch generations, retain all failures. Subsequent bounded
case-inflection/noun-measure parsing and GAP-language repairs replay8saved finals
without regeneration; old source bytes live in an exact68-file capsule. Declared
model/template/prompt/decoder inputs are unchanged by this downstream repair.
Original2machine-accepted explanations become4under repaired validation, but
accepted scope/wording problems and one generation-limit failure remain.
Usefulness/promotion is NOT ACCEPTED. No independent legal or Android approval.
Detailed output/review is docs/m5/M5B_RESULTS.md. Corpus scaling remains stopped
at owner direction. Next work must address meaning/coverage, not inflate accepts.
