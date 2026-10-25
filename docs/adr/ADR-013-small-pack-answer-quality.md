# ADR-013: bounded structured one/two-call host comparison

25 October2026. Owner explicitly authorized this implementation plan after
choosing to compare both candidates and answer Arabic/Darija in clear MSA.
Status: experimental; software passed1,380tests. Four-case pilot completed with
12native calls: A0/4adequate, B1/4adequate. Neither candidate qualified; fresh,
independent and Android gates remain unexecuted/pending. No promotion.

Keep weights/template/runtime pins, retrieval, context3072/prefill1536/evidence1200/
four-chunk limits, old profiles and all historical results unchanged. No corpus
expansion, download, Android work, general-chat routing or publication.

Use deterministic language-aware request separators to anchor at most four parts
to exact original-question spans. Unsplit questions remain one complete part;
the last part retains any excess text. Models emit known part IDs, supported
claims and authenticated evidence bundle IDs, or missing part IDs. Every part
must be accounted for; no free invented GAP prose. The application renders only
those emitted references and a localized missing message quoting the actual
unsupported part. It never repairs claims or invents citations.

Signed development annotations reference exact source spans/hashes, roles,
applicability groups, required companions and order. They are publisher data,
not executable legal rules or proof of correctness. Validate against immutable
selected/admitted evidence. Build companion closures without retrieving hidden
rows; missing/unadmitted companions fail closed. No annotations: retain complete
declared source groups. Model references name complete compiled bundles, so
required conditions cannot disappear merely because the model names one rule.
Canonical DB/dense payloads stay byte-identical in the annotated test pack.

CandidateA:1call/1536generated cap/256reasoning. CandidateB:selection384/128reasoning
then explanation1152/256reasoning; combined cap1536, maximum2calls. Invalid/empty
selection may explicitly fall back to the complete admitted evidence for call2;
there is no third call, recursive retry or model self-approval. Use the pinned
native reasoning sampler and verify actual emitted closing-token bounds.

Grammar constrains JSON structure and reference IDs, not Arabic wording.
Retain numeric/user/derived provenance, unknown-ID/control/truncation rejection,
source identity guards, source order and source exports. Contract checks cannot
prove entailment, polarity, complete question coverage or legal truth.

Compare on seenP01/P04/P06/P07. A materially wrong accepted answer holds that
candidate before dependent fresh evaluation; preserve every failed run. Only a
passing pilot winner gets10frozen new DEVELOPMENT cases (8supported,2unsupported;
2supported cases partial),2existing repair scenarios and2scope-matched model-only
controls. At most38planned inference calls including the pilot, fewer on failure.
Choose cheaper when source-based quality is equivalent. Fresh gate:0materially
wrong accepts,>=7/8adequate supported answers,2/2correct unsupported handling,
no invented gaps/unfinished answers and green affected/full regressions.

Publish local exact final-only outputs, source/phase/token/timing manifests and
blank independent-review sheets. Assistant reading is not independent legal
approval, heldout accuracy, production promotion or phone performance.

Research: RECOMP https://arxiv.org/abs/2310.04408 ; Grammar-Aligned Decoding
https://arxiv.org/abs/2405.21047 ; ALCE https://arxiv.org/abs/2305.14627 . These
motivate experiments; none establishes effectiveness for this frozen model.
