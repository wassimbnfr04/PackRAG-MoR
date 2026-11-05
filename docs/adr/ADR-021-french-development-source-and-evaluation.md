# ADR-021: Test the owner's French source in a bounded development fixture

Date: 2026-10-27. Status: bounded source fixture and retrieval measurement complete;
integrated quality remains experimental (report dated2026-10-28).

The owner removed the requirement to force MSA, supplied
`Code_du_travail_Maroc_FR/articles`, and explicitly retains final knowledge-pack
authoring. Test only the same nine articles used in earlier development. Do not
process/build a final 589-article pack, change the owner's files, or publish them.

Capture original article files and verify the supplied checksums, article metadata
and body hashes. Canonical evidence remains byte-exact UTF-8 with its article
header. Keep complete articles so qualifications are not lost between chunks.
The source collection records Ma Loi extraction and an Adala comparison with a
2011 consolidation reference. Collection in 2026 is not verification of current
law. French article 231 says `moins de dix-huit ans`; earlier Arabic expectations
are not gold for this French source. No translation or semantic correction.

Use existing schema 1.1 language support, pinned Granite and deterministic local
development transport. The ephemeral fixture signer is not the source publisher.
Do not falsely label the legal text synthetic or CC0, or assert redistribution
permission. UNCALI remains explicit. No new pack schema or download is needed.

First measure French natural-question raw ranking and current admission, separating
topical relevance, answer-bearing support and required complete source coverage.
Retrieval cannot establish that a source answers every requested claim: a topical
leave passage may be appropriate context while containing no claim deadline.
Do not fit a gate that confuses topic similarity with semantic answerability, or
transfer Arabic calibration. Any candidate calibration needs separate validation
and cannot be promoted merely because a fit function emits a positive status.

Generation follows the retrieval/fixture gate, with every actual prompt/source/final
recorded. A bounded initial comparison may use the already-installed LFM and Qwen
on four seen failure categories in French; no further downloads, model switch,
fresh evaluation or phone performance claims without quality evidence. Plan and
freeze the exact allocation before native calls. Conditions, completeness and
citation support require source-based review, not target-answer string matching.

Phone/runtime/general-chat work remains in scope. A French test fixture does not
complete those requirements or justify copying the owner's entire corpus.
