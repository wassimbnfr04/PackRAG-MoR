# Labour pack worklog

## Phase0 — 2026-10-29

- Owner authorized the collected corpus in the project directory and the full
  layered development-pack mission after the design review.
- Created local branch labour-pack-v1; no reset,stash,publication or push.
- Preserved initial Git status/tracked patch,320source hashes and preimages;
  existing user docs/m5 edits and unrelated Android changes remain untouched.
- Located the supplied French ZIP,589-record JSON,201-page French reference PDF,
  and earlier156-page Arabic extraction with589records and pinned source hash.
  This is inventory only; corpus acceptance awaits phase1hash validation.
- Baseline command: Python pytest.main(['product/tests','tests','-q','--tb=short',
  '--basetemp',workspace_path,'--junitxml',baseline_xml]) with tempfile.tempdir
  inside the workspace and required hard-link permissions. Result1573passed,
  0failures/errors,50.22s. JUnit:artifacts/labour-pack/2026-10-29-0001/baseline-tests.xml.
- Read PDF skill for read/render workflow; bundled pypdf/pdfplumber/Poppler are
  available,while the inference venv lacks PDF packages. Use separate bundled
  PDF extraction commands; no dependency download or model change needed.
- Added mission copy,design note,ADR-030and source access ledger. Clarified dual
  pack outputs,deterministic offline card authorship,early L0/L1baseline,unverified
  cross-edition comparisons and developer-vs-independent evaluation.
- No corpus mutation,card generation,embeddings or LFM completions in phase0.
- Next: French hash-verified ingest; stop on discrepancy before hierarchy/build.
