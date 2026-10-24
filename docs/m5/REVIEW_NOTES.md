# M5a review boundaries and observations

These are implementation-agent observations, not independent human ratings,
held-out accuracy, real-manual validation or expert safety approval. Human review
CSV judgement/reviewer fields remain empty. The frozen authored required-unit
rubrics serve development coverage analysis only.

## Why a structural pass is insufficient

In grounded-host-eval-0001, the integrated EN01 output includes:

> This is specified in the Cobalt-Q documentation as the required waiting period
> before disconnection and opening. [S1]

The supplied synthetic S1 says to disconnect power and wait12minutes before
opening. The answer's wording incorrectly places the waiting period before
disconnection. Known IDs and matching numeric tokens cannot detect this changed
sequence. Do not promote the profile on the basis of its accepted state.

Same-evidence EN02 cites all four router sources on its reset sentence and adds
unasked vent/cable information. Those are known IDs but not all support that
sentence. The output needs relevance/citation-support/conciseness review beyond
the validator's structural checks. Earlier Arabic walking output repeats the
same action and adds a generic safety assurance absent from its short source.

## Conservative rejection is also a usability cost

One application case (EN04) failed quote-reference validation and was withheld.
This is an output-format failure, not a retrieval miss or proof the model lacks
the source fact. Evaluation retains its exact final-only emission and reason.
Questions mentioning a user-supplied quantity can also be conservatively rejected
when an answer repeats that quantity but it is absent from cited source units.
That contract intentionally disallows new calculations and values; changing it
would require an explicit provenance distinction for user facts.

## Audit observations to resolve before final host closure

The initial numeric-token rule matches magnitude but does not preserve a leading
minus sign or percentage marker. That can accept changed values even though no
new numeric magnitude appears. Whitespace-only parent IDs should also be treated
as absent metadata. The currently running frozen comparison will finish unchanged;
then these bounded validator/metadata repairs need new tests, a new result version
and revalidation of saved finals. They do not justify silently rewriting original
results or repeating unaffected model generations.

## Timing and reasoning controls
EN07 in the256-token mode closed thinking at257 emitted tokens (256 plus closing), demonstrating the official cap. Its final explanation failed numeric admission and became QUOTES_ONLY; lower token use is not automatic answer quality. EN07 zero-budget emitted1 closing token and accepted structurally, but its host request took about906.9seconds despite only139 emitted tokens. The interruption/slowdown cause was not measured, so retain it and do not infer a clean speedup, phone performance or hardware bottleneck from this batch.

One more post-run repair is required: accepted explanations currently export source records for answer citations only. A valid QUOTES reference can mention an additional supplied source. Export the union of already-emitted answer and quote IDs so every displayed quote has its immutable source binding. This does not insert a citation into model prose. Add an adjacent runtime regression and replay/revalidate existing finals without rewriting them.

## Closure
The numeric-marker/blank-parent/source-binding repairs above are now implemented and tested:62targeted and1133full tests passed.54grounded records revalidated with0state changes;4source bindings extended. One actual runtime smoke passed with unchanged evidence. Original94model records remain immutable. Unit/condition/negation/order/completeness semantics remain unresolved; no profile promotion or human review score is claimed. See M5A_RESULTS.md.
