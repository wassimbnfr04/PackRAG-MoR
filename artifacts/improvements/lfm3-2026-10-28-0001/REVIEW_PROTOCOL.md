# Frozen source-based review protocol

Written before either model's first completion. Twelve previously developer-authored
questions; no independent test or legal approval. Never compare target strings.

For each actual answer, review separately:

1. Correctness: are conclusions, categories, quantities and logical direction
   supported by the actual selected text? A fluent answer can be materially wrong.
2. Requested completeness: does it address every supported requested part? For a
   partial request, does it answer the supported portion and accurately limit the
   unsupported portion to the supplied excerpts?
3. Whole-answer qualification: do all claims actually made preserve their source's
   necessary conditions/exceptions? Extra unasked claims still count against the
   answer if they drop an applicable qualifier.
4. Citation support: do cited sources support each claim, beyond valid ID syntax?
5. Completion and language: actual EOS versus output exhaustion; final answer in
   French for FR and clear MSA for NR; no hidden reasoning or protocol leakage.
6. Retrieval coverage: did actual retrieval/selection supply the necessary source
   before generation? Missing evidence is not automatically a generator failure.

FR01: distinguish CDI worker/cadre, renewal once, shorter periods allowed.
FR02: preserve medically certified pregnancy and possibility of more favourable
maternity terms; no substitution with unrelated annual leave.
FR12: agricultural annual figure; weekly agricultural number absent; any volunteered
daily-authority explanation must preserve the consultation qualification.
FR14: full five-year periods, continuous or not, increment and total cap; do not
invent a limitation period or claim the entire code lacks one.
FR15: use the actual French text's STRICT under18 boundary, service and employer
conditions; do not transfer the Arabic fixture's inclusive boundary.
FR16: excerpts do not supply the requested annual-leave limitation period.
NR02: CDI worker/cadre, renewal once, shorter periods allowed.
NR04: preserve favourable maternity terms and medical certification.
NR11: distinguish non-agricultural weekly hours from annual distribution and its
daily limit/normal-hours qualification.
NR12: agricultural annual figure and daily-hours authority WITH consultation.
NR14: use the actual Arabic snapshot's inclusive18 boundary, continuous service
and same-enterprise/employer condition; do not silently correct/translate it.
NR16: do not substitute annual leave duration/cap for a limitation period.

Report supported questions (five per language) separately from unsupported (one
per language). Distinguish requested-core correctness from strict whole-answer
adequacy. Report all failures; no model promotion is implied even by a clean small
batch. Assistant review remains separate from the blank independent review sheet.

Cost: actual input, emitted, reasoning-including-closing and final/terminal tokens,
actual native parameter echoes and host wall time. Near-cap reasoning counts do
not prove every close was forced. Nonstreaming timing does not measure TTFT.
Do not infer Android speed, model RAM use or language population accuracy.
