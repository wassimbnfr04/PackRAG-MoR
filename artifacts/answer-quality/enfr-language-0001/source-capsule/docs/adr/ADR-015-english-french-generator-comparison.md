# ADR-015: matched English/French generator diagnosis

Outcome:20calls complete, English5/8and French6/8fully adequate supported answers
in assistant source review. French requested core facts8/8; two citation-binding
failures remain. No profile promoted; full1,400software regressions passed.

25 October2026. Owner explicitly requested measuring both English and French
after the MSA-only budget comparison. This is a new20-call allocation (10per
language); prior36calls and their original ceiling/results stay immutable.
Maximum cumulative observed count56. No repeated Arabic calls or extra model
translation/judge calls, downloads, corpus expansion, Android or publication.

Use the same ten questions and exactly the previously selected source passages
per case from msa-budget-0002, with matched assistant-authored English/French
development translations. Keep every source clause, number, boundary, exception,
order, speaker and missing-information request. Check translations before any
generation; freeze text/hashes/prompt tokens. They are NOT official legal texts,
independently reviewed translations, a new signed pack or a French retrieval
implementation. Original canonical Arabic, offsets, signatures and embeddings
remain untouched; preserve Arabic text/hash alongside each translated source.

Reuse1024reasoning/2048total/3072context with<=1024prefill, evidence<=1200/four
chunks, plain cited prose, same GGUF/template/binary/greedy sampler/seed. System
and question/evidence language match. English/French order alternates by case;
no interim tuning or retries. This is a translated configuration comparison,
not a pure causal estimate of intrinsic language ability or a heldout test.

F09remains a labeled empty-evidence generator-abstention probe; normal product
admission would stop first. F10retains article152but no financial information.
No automatic product acceptance. Preserve every final-only output, actual token
partition, forced/natural end, truncation, host latency and source binding. Review
correctness, completeness, qualifications and citation support separately, with
blank independent-review rows. Latin script detection does not distinguish
English from French; language compliance must be manually reviewed.
