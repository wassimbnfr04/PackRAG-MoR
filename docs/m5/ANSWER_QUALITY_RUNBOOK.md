# Experimental structured host path

Run from the repository root. This branch is a failed quality pilot, not a new
default product. The existing weights, Granite assets, native binary and official
template must already be available; these commands do not download them.

```powershell
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m pytest tests product/tests -q
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.answer_quality_guard --verify
```

New software: `structured_policy.py`, `structured_output.py`,
`evidence_structure.py`, `structured_runtime.py`. The three existing integration
hooks are opt-in policy recognition, native per-phase dispatch and runtime
branching; old callers/default profiles retain their path.

Application use is explicitly experimental: create the existing verified pack,
registry, Granite encoder and pinned host backend, then construct
`PackRAG(registry, encoder, backend, ONE_or_TWO, retrieval_policy=AR_RETRIEVAL)`.
The backend root policy must be the same ONE or TWO constant; do not mutate it
between calls. Only the orchestrator chooses immutable SELECT/EXPLAIN prompts.
Legal annotations are DEVELOPMENT fixture data, not a production legal pack.

Final signed fixture and frozen questions: `artifacts/answer-quality/inputs-0003`.
Do not overwrite it. `answer_quality_prepare` refuses existing output folders;
its random signer intentionally produces a new pack identity for a new fixture.
Canonical database and dense payloads must remain identical to the old fixture.

Historical invocation example (it must now refuse because the pilot is held):

```powershell
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.answer_quality_eval `
  --inputs artifacts/answer-quality/inputs-0003 `
  --out artifacts/answer-quality/pilot-B-P01-NEW `
  --assets-root '..' --candidate B --case P01
```

Do not clear the failed-pilot decision to rerun or consume fresh questions.
The inference ledger counts completion requests, including failed requests,
and caps this experiment at38. Current actual count12. Each run writes frozen
source/input identities, the actual result, phase final-only data, native budgets
and timings. No raw reasoning is stored. Review the question, emitted bundle
mapping and canonical source separately for correctness, completeness and
citation support. `ANSWER_ACCEPTED` denotes contract validity only.

To regenerate a new local report without inference, use a fresh output directory:

```powershell
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.answer_quality_report `
  --out artifacts/answer-quality/review-NEW
```

The independent-review CSV intentionally has blank judgment/reviewer cells.
Keep assistant reviews separate. Fresh evaluation/repair comparisons/model-only
controls require a defensible passing pilot first; they were not executed here.
