# I1 execution record — 27 October 2026

1. Owner changed the proposed catalog direction back to retaining import and asked
   for easy developer imports, documented security changes and an independent copy.
2. Refused to overwrite an already-existing `PackRAG-Improved` directory. Created
   `PackRAG-Improved-2026-10-27` instead, copying source, documentation, historical
   evidence, local dependencies and Git history. Excluded regenerable build/cache
   directories. No weights were downloaded.
3. Independently compared 20,806 copied non-cache/non-Git files against the original:
   zero differences. Separately checked 598 source/document files. The first copy
   script's final metadata-directory creation encountered an existing directory
   created by the separate verification; the data copy was complete. The successful
   independent `copy-verification.json` is the authoritative copy record.
4. Created branch `codex/developer-import-improvements` in the new copy. Preserved
   the two existing user edits in M5 documentation. Added ADR-016 and current-state
   sections to STATUS, PLAN and DECISIONS without deleting earlier history.
5. Implemented opt-in unsigned host import, bounded unsigned-manifest parsing,
   prepare/validate CLI, equivalent Android developer import, persistent unsigned
   trust state, accurate import/source wording, separate debug package ID and
   instrumentation provider namespace. Release/demo import remains signed-only.
6. First host attempt: 16 passed/12 fixture setup errors from sandbox TEMP access.
   Set TEMP/TMP and pytest output to new workspace directories. Second attempt:
   27 passed/1 test-helper failure (audit metadata is intentionally absent from
   immutable EvidencePack). Moved the trust assertion to the importer boundary.
   Third attempt: 28/28 passed. All XML result attempts remain available.
7. Broad Python run: 1,406 passed; one pre-existing distribution test encountered
   a sandbox-denied hard link. The unchanged distribution module passed 17/17
   outside the sandbox. Across these runs all 1,407 unique cases passed; this does
   not mean the main full run itself had zero failures.
8. First Gradle attempt failed to connect to the daemon in the sandbox. The same
   offline build outside it passed: 101 Kotlin/JVM tests plus debug/product and
   instrumentation APKs. No dependency/model download was needed.
9. ADB startup had the same sandbox local-connection restriction. Outside the
   sandbox it detected the connected Samsung SM_S908B. Installed only the separate
   improved package and its test APK; original application data was not migrated,
   replaced or cleared.
10. Ran one isolated Android test: unsigned activation, actual SQLite/index
    validation and overview, deactivate/reactivate, process-local registry close/
    reopen, trust-state persistence, signed-only rejection and unknown-signer
    rejection. Passed in approximately 2.023 seconds. It did not test a simulated
    power loss, UI file picker, model inference or phone performance.
11. Exercised the preparation/validation CLI on a second synthetic example. Initial
    CLI attempt lacked workspace TEMP and failed in the sandbox; retry with the
    documented environment succeeded. Original signed input stayed intact. Saved
    unsigned example is `export/unsigned-developer-example.kpack`.
12. Restored original newline conventions in modified test sources to avoid noisy
    diffs. Incremental offline packaging passed; both final APK hashes remained
    identical to the device-tested APK hashes.
13. Added the detailed architecture audit, developer guide, security tradeoff table
    and a workspace pointer. Rechecked the original 20,806 files: zero mismatches.
14. Ran one final host smoke using actual pinned Granite embeddings and LFM/llama.cpp,
    a newly built unsigned synthetic pack and the existing QUOTES profile. One
    completion only. Accepted answer correctly quoted the inspection prerequisite
    with S1; 415 prompt tokens, 152 emitted tokens, EOS without truncation, roughly
    11.532 seconds for the answer path after setup. Reasoning text was not persisted.
15. Record final hashes and evidence in `validation-summary-final.json`. I1 is
    complete under this stated scope. I2–I5 remain explicitly unimplemented. No
    publication, corpus expansion, general-chat change or quality promotion occurred.

Exact security tradeoffs are in `docs/DEVELOPER_IMPORT.md`. The initial
`validation-summary.json` predates the final native smoke and intentionally remains
as an earlier snapshot; use `validation-summary-final.json` for the final state.
