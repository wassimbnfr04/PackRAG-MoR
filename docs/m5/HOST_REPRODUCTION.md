# Reproducing the experimental M5a host stage

Use branch `m5a-grounded-answer`. The M4 tags and public default remain unchanged.
The native host adapter in this branch explicitly accepts the separately pinned
Windows research binary; it does not weaken the production Linux binary SHA.
No phone, emulator, Android SDK, downloads or private publisher key are needed.

## Existing assets

Use a local asset root containing the pinned
`LFM2.5-2.6B-QAD-Q4_0.gguf`, official
`04_LFM25_26B_Candidate_Evidence/model/chat_template.jinja`,
`models/v1.3/granite` ONNX/tokenizer/config files, and the Windows server at
`artifacts/evaluations/host-native-runtime-2026-10-18-0002/bin/llama-server.exe`.
Each is verified against toolchain.lock.json or the explicit research binary pin
in product/config/m5-host-native-runtime.json. The script reuses those files;
it does not copy weights into the publication repo. A different host binary must
receive its own build provenance/pin and separate evaluation, never a silent pin
substitution. The Windows executable is not bundled by this host source change.

The server is CPU-only, eight decode/prefill threads, one slot, context3072,
localhost on a freshly allocated port, official Jinja, no warmup or prompt cache.
The context manager owns and stops only its own Popen process. The host HTTP
connection is loopback; no Android networking permission is added.

## Exact commands used

From the publication checkout on this workstation, shared Python is
`..\.venv-pack\Scripts\python.exe` and the existing asset root is `..`.
Use fresh run names, because result directories refuse overwriting.

```powershell
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5_grounded_smoke `
  --assets-root '..' --run artifacts/m5/my-english-walk
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5_grounded_smoke `
  --assets-root '..' --run artifacts/m5/my-arabic-walk --language ar
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5_grounded_smoke `
  --assets-root '..' --run artifacts/m5/my-off-walk --reasoning off
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5_grounded_smoke `
  --assets-root '..' --run artifacts/m5/my-cap-walk --reasoning 256
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5_grounded_eval `
  --assets-root '..' --dataset artifacts/m5/my-fixed-development-set --prepare-only
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m scripts.m5_grounded_eval `
  --assets-root '..' --dataset artifacts/m5/my-fixed-development-set `
  --run artifacts/m5/my-host-evaluation
& '..\.venv-pack\Scripts\python.exe' -X utf8 -m pytest product/tests tests -q
```

Preparation signs fictional EN/AR data-only packs with ephemeral development keys
and saves only public verification keys. The fixed dataset manifest contains exact
pack hashes, source-unit mappings, authored questions/required-unit rubrics and
method declarations. FROZEN_INPUTS.json binds dataset and relevant Python/config
source bytes before inference. The evaluation refuses changed sources or packs.
Rebuilding the fixture generates a new signer/pack hash and must use a new data
version. Existing frozen fixture bytes can be reused with their public keys.

Main comparison: 40 questions, QUOTES and GROUNDED, same selected representations
and byte-identical user evidence message. System/grammar legitimately differ by
profile. Both use the same pinned model, greedy settings and 1536 total generated
ceiling. AR QUOTES is a research decoder comparator with supplied canonical AR
evidence, not proof that the unchanged M4 product can activate a schema1.1 pack.
The English pack is schema1.0; Arabic is schema1.1. The four fixed reasoning-mode
cases compare default against zero/256 through supported raw completion controls;
six cases also rerun the complete PackRAG answer path. Case order/profile order is
explicit and alternated, not randomized or thermally controlled.

## Interpreting the files

`records.jsonl` contains final-only model emissions (including failed finals),
validator state/reasons, exact supplied evidence, budget/stop/token/timing metadata
and selected/retrieved logical units. Raw hidden reasoning and its emitted IDs
are not persisted. `summary.json` groups structural diagnostics by category and
profile. `token-measurements.json` measures the actual LFM tokenizer on equivalent
EN/AR source units. `human-review.csv` leaves judgement/reviewer fields empty.
The known-answer rubrics are authored development coverage checks, not independent
human review, held-out calibration or real repair expertise accuracy.

QUOTES_ONLY is a fallback, not an accepted explanation. Unknown identities,
control tokens and truncation cannot be salvaged. Numeric/citation presence checks
cannot detect all changes of conditions, units, negation, order or completeness.
Explicit-abstention counts on authored unsupported cases are state-based proxies,
not a semantic accuracy score. Functional CPU request timing is not controlled
phone throughput, visible-answer time, peak memory or thermal evidence.

Windows sandbox pytest temp-directory setup errors are recorded separately from
assertion failures; normal-user retries retain the same tests and ACL semantics.
The historical experiments, M4 quoted profile and Android sources are unchanged.
