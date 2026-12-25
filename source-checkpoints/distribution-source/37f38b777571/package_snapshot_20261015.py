"""Create the owner's compact, verified current implementation handoff (no weights)."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/delivery-2026-10-15"
ARCHIVE = ROOT / "PackRAG_IMPLEMENTATION_AND_EVIDENCE_2026-10-15.zip"
LIMIT = 500_000_000
PRUNE = {".git", ".cache", ".pytest_cache", "__pycache__", ".gradle", ".kotlin",
         ".cxx", "node_modules", ".private", "private", "custody", "et-wheels",
         "android-sdk", "android-cli", "platform-tools", "gradle-9.6.0", "java", "maven",
         "linux-tools", "wsl-build", "android-diagnostics", "build", "build-arm64",
         "dist", "delivery-2026-10-15", "temp", "stage", "pytest-temp", "host-temp", "runner-temp"}
WEIGHTS = {".gguf", ".safetensors", ".pt", ".pth", ".pte", ".onnx", ".h5", ".tflite"}
BUILD = {".apk", ".aab", ".exe", ".dll", ".o", ".obj", ".pdb", ".lib", ".a",
         ".jar", ".whl", ".pyc", ".class", ".dex"}
SECRET = {".seed", ".pem", ".p12", ".pfx", ".jks", ".keystore", ".key"}
ARCHIVES = {".zip", ".7z", ".tar", ".gz", ".xz", ".bz2", ".zst"}
APK_NAMES = ("artifacts/v1.3/m4/build-0120/app-debug.apk",
             "artifacts/v1.3/m4/build-0120/app-debug-androidTest.apk")
APK_HASHES = ("176475b17787c3b9ab4c7e5115291c0ab03be44cc7194bf629ad0c74814400a7",
              "7a4862d48e9631b74210bbc84bad2f8bad8513787f34115bd666aa58ba59be39")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-c", f"safe.directory={ROOT.as_posix()}", *args], cwd=ROOT)


def reason(path):
    rel = path.relative_to(ROOT)
    lower = rel.as_posix().lower()
    name = path.name.lower()
    if path.is_symlink():
        return "symlink_not_followed"
    if path.suffix.lower() in WEIGHTS or (path.suffix.lower() == ".bin" and "kdx" not in name):
        return "model_weight_or_serialized_export"
    if path.suffix.lower() in SECRET or any(x in name for x in ("private-key", "private_key", "private-seed", "private_seed")):
        return "private_signing_custody"
    if path.suffix.lower() in BUILD or path.suffix.lower() == ".so":
        return "rebuildable_binary_or_superseded_apk"
    if path.suffix.lower() in ARCHIVES or name.endswith((".zip.sha256", ".part", ".partial", ".tmp")):
        return "previous_archive_or_temporary_download"
    if name in {"local.properties", ".ds_store"}:
        return "host_specific_configuration"
    if lower.startswith("vendor/") and not lower.startswith(("vendor/llama.cpp/", "vendor/executorch/", "vendor/flash-attn/")):
        return "downloaded_toolchain"
    if path.stat().st_size > 32_000_000:
        return "large_generated_payload_review"
    return None


def linked(path):
    value = path.lstat()
    return stat.S_ISLNK(value.st_mode) or bool(getattr(value, "st_file_attributes", 0) & 0x400)


def scan():
    selected = []
    omitted = []
    dirs_omitted = []
    errors = []
    for base, dirs, files in os.walk(ROOT, followlinks=False, onerror=lambda e: errors.append(str(e))):
        parent = Path(base)
        keep = []
        for name in dirs:
            path = parent / name
            low = name.lower()
            if (name in PRUNE or low.startswith((".venv", "pytest-", "pytest-cache-files-", "llvm-mingw-"))
                    or low.endswith(("-temp", "-pytest", "-pytest-temp"))
                    or "-temp-" in low or low.startswith(("packrag-verified-", "quote-api-tests-"))
                    or low == "quote-python-regression-0001" or linked(path)):
                dirs_omitted.append(path.relative_to(ROOT).as_posix())
            else:
                keep.append(name)
        dirs[:] = keep
        for name in files:
            path = parent / name
            why = reason(path)
            rel = path.relative_to(ROOT).as_posix()
            row = {"path": rel, "bytes": path.stat().st_size}
            if why:
                omitted.append({**row, "reason": why})
            else:
                selected.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"selected": sorted(selected, key=lambda r: r["path"]), "excluded_files": omitted,
              "excluded_directories": dirs_omitted, "scan_errors": errors}
    (OUT / "inventory.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    groups = Counter()
    for row in selected:
        parts = row["path"].split("/")
        groups["/".join(parts[:3]) if parts[0] == "artifacts" else parts[0]] += row["bytes"]
    print(json.dumps({"files": len(selected), "bytes": sum(r["bytes"] for r in selected),
                      "groups": groups.most_common(), "largest": sorted(selected, key=lambda r: -r["bytes"])[:25],
                      "errors": errors[:10], "error_count": len(errors)}, indent=2), flush=True)


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def history_check():
    baseline = json.loads((ROOT / "artifacts/v1.3/m0/historical-evidence-guard.json").read_text(encoding="utf-8"))["files"]
    changed = [name for name, digest in baseline.items() if not (ROOT / name).is_file() or sha(ROOT / name) != digest]
    if changed:
        raise RuntimeError("Historical evidence differs: " + repr(changed))
    return {"checked": len(baseline), "unchanged": True}


START = """# PackRAG implementation and evidence handoff — 15 October 2026

This is the full CURRENT implementation snapshot with documented evidence, not a
claim that the complete v1.3 project or a production release has finished. M4 was
accepted at commit 8f0ccaa5cfac125c2ec2adf291cef3d1d7d4c3b0. M5–M8 remain.
The current working tree includes later documentation and the unfinished,
unvalidated `product/packrag/builder_contracts.py`; inclusion does not certify it.
Packaging made no product changes and ran no new inference/device tests.

## Read in this order

1. `STATUS.md` and `PLAN.md`: accepted milestones, remaining work and dependencies.
2. `artifacts/delivery-2026-10-15/FULL DOCUMENTATION.md`: consolidated original
   implementation narrative plus the later v1.3 detailed working log.
3. `docs/v1.3/M4_IMPLEMENTATION_LOG.md`, `M4_CHAT_REPAIR_RESULTS.md`,
   `M4_REPRODUCTION_AND_ACCEPTANCE.md`, `M4_FINAL_GATE_MATRIX.md`, `DECISIONS.md`
   and `docs/adr/`: methods, failed iterations, validation and decisions.
4. `artifacts/v1.3/m4/chat-repair-final-gate-0001/closure-0001.json` and
   `checkpoint-verification-0001.json`: exact M4 closure/checkpoint.
5. `artifacts/delivery-2026-10-15/PACKAGING_STEPS.md` and
   `RESTORE_AND_BUILD.md`: exactly how this handoff was assembled and its limits.

## Contents and evidence

`product/android` is the current app; `product/packrag` is the desktop/reference
runtime. Shared configuration, native source, tests, schemas, scripts, historical
Week-1/MoR/SmolLM2/LFM2.5 evidence, M0–M4 reports/logs/JUnit XML/screenshots, public
trust material and signed testing packs are retained. The architecture DOCX is
reference data; its contents do not replace the owner's scope decisions.
Pinned third-party source is retained without its large model/serialized fixtures.

The tested primary debug APK and matching test APK are at
`artifacts/v1.3/m4/build-0120/`. These are instrumentable development artifacts,
not a final signed production release. Model weights are separate from APKs.
Other APK/build copies are omitted; original reports/source-at-build-start maps
and recorded hashes remain. No APK install, phone operation or new acceptance
claim was made during packaging.

Known limits remain: the literal-source repair candidate passed 8/8 supported
development cases and 4/4 negatives; G0 was 24/25, with C02 missing 6A still FAIL.
These repeatedly inspected cases are not held-out accuracy or universal procedure
completeness. One physical complete-guide functional call took 559302.601875 ms
(about 9 minutes); this is a usability concern, not a controlled performance or
bottleneck benchmark. The old optional emulator observer timeout is not a pass;
this package does not re-observe or alter that device run.

## Exclusions and verification

Weights (including Granite ONNX), serialized exports, private signing custody,
Git internals, Python environments, SDK/NDK/JDK/Gradle downloads, caches, temporary
test working trees, previous delivery ZIPs and redundant built artifacts are
excluded. `EXCLUSIONS.json` lists scanned omitted files/directory rules;
`OMITTED_WEIGHTS_AND_SERIALIZED_FILES.json` has fresh SHA256/size for detected
omitted payloads and vendor model/vocabulary fixtures. Files inside explicitly
excluded toolchain/private/temp trees were intentionally not enumerated.
Original test reports are retained; temporary test-generated copies are omitted.

`DELIVERY_MANIFEST.json` gives every payload member's SHA256 and byte count.
Run `python artifacts/delivery-2026-10-15/VERIFY_EXTRACTED.py` from the extracted
PackRAG root. It detects missing/changed packaged files and verifies its manifest
against `SHA256SUMS.txt`; it does not execute the models or certify new behavior.
The separate delivery ZIP SHA256 and verification JSON are beside the ZIP.
Extract to a fresh directory. Restore dependencies/weights before rebuilding;
the removed caches mean the historical `-Offline` build requires prior dependency
installation and cache population. Clean-host release reproduction remains M8.

Final real owner knowledge packs and their content/licensing/review/gold remain
owner-supplied; included packs are testing fixtures only.
"""

RESTORE = """# Restore and build this current snapshot

This ZIP is not a preinstalled development environment. It keeps actual source,
tests, configuration and evidence while omitting weights, toolchains and caches.
Work in a separate writable copy and use NEW versioned output directories.
Do not regenerate or overwrite delivered experimental records.

## Model and template identities

The authoritative current identities, revision, sizes and licences are in
`product/config/toolchain.lock.json`. Match ALL recorded bytes/hashes before use.
The old root `toolchain.lock.json` is a preserved Week-1 reference, not a substitute
for the current product lock. Tokenizers, configs, the official template and model
licence texts are included; tensors and ONNX are omitted.

- LFM2.5: manually supplied `LFM2.5-2.6B-QAD-Q4_0.gguf`, 1593894944 bytes,
  SHA256 a247afd6414918eac8e520a9e6137dc271235461ecbe1180462221d5b8d40b03.
  Official repository: https://huggingface.co/LiquidAI/LFM2.5-2.6B-GGUF .
  Copy your existing exact file to the project root; filename alone is insufficient.
- Granite current revision c61e626a6255c490879d0af885078b61929d51f6:
  https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2/tree/c61e626a6255c490879d0af885078b61929d51f6 .
  Restore `models/v1.3/granite/onnx/model.onnx` (390004608 bytes,
  SHA256 68e592b160673d30250824c1116bc6ab33f70efb22b97c9e1d7ce1e69c1c9d70)
  and, for source-weight tooling, `model.safetensors` with the lock's exact hash.
  `scripts/v13_acquire_granite.py` documents pinned acquisition; it writes evidence
  under M0, so run it ONLY in a disposable reproduction copy, not over this archive.
- All detected omitted model/export/vocabulary fixtures have fresh hashes in
  `OMITTED_WEIGHTS_AND_SERIALIZED_FILES.json`. Historical MoR/SmolLM2/ExecuTorch
  acquisition/export commands and exact revisions are in
  `artifacts/full-documentation-2026-10-04/RESTORE_EXCLUDED_ARTIFACTS.md`.
  Some ggml-vocab GGUFs and third-party sample tensors were excluded conservatively
  as well; restore from the recorded upstream source revision if testing upstream.

The four Android local slots are described in `product/README.md` and
`docs/v1.3/M4_REPRODUCTION_AND_ACCEPTANCE.md`. Use the app's local-file import
controls for the exact GGUF, template, Granite ONNX and tokenizer. No model is
downloaded by extracting this ZIP. Public testing packs do not contain a signer.
Create your own private development signer in a reproduction workspace when needed;
the delivered accepted pack signatures remain verifiable with public keys.

## Toolchains and builds

Versions/flags are recorded in current product lock, the source build files,
`artifacts/week1/environment/android_tool_paths.json`, build-result JSONs and logs.
The recorded absolute Windows paths describe the original workstation. Reinstall
the corresponding Python/JDK/Gradle/Android SDK/NDK/CMake dependencies and update
host-specific paths in a reproduction copy. Dependencies are not embedded here.
Current pinned llama.cpp source revision is
19e28a27702117d8f2eb16b825b9a308111f67d9; included source is under vendor/llama.cpp.
`DEPENDENCY_REPOSITORIES.json` records exact available local upstream HEADs and
dirty-state counts. Re-fetch submodules as required by the original .gitmodules.

Original native build inputs/options/commands and hashes are in the detailed
M4 log, `artifacts/v1.3/m4/chat-and-repair-0001` and the source CMake files.
CPU builds precede optional backend optimization. Preserve pinned native hashes
and fail-closed checks; a newly compiled binary is not automatically the accepted
one. The current tested native libraries are also present inside the supplied APK.

Install Python requirements in a new `.venv-pack` using `requirements-pack.txt`
and the version inventories recorded with the tests. Current source tests live in
`tests` and `product/tests`; pytest output must go to a NEW temporary/result path.
Historical scripts can be workstation-specific; do not claim clean-host acceptance
from this source snapshot. M8 clean-host/nondebug release acceptance remains open.

After installing/populating dependencies and restoring local assets, the recorded
Android helper is `scripts/v13_build_android.ps1 -RunDirectory <NEW-IN-WORKSPACE>
-Variant debug`. Its `-Offline` switch works only with populated Gradle/Maven/SDK
caches. `-EmulatorNative` is debug-only opt-in; default builds are ARM64.
The included build-0120 APKs are the exact accepted primary debug pair. The
current source additionally contains a later report-preserving policy-test wrapper;
read dated source-at-build-start maps for exact tested-source identity.

Do not uninstall/clear an existing user's app to bypass signing-certificate
migration. No radios, fonts, security controls or device privileges need changing
for archive inspection. Physical reproductions require their own data-preservation
baseline; do not weaken historical 50/51-file guards and relabel the result.
"""

VERIFY = '''"""Verify the extracted delivery payload; no dependencies or network required."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
manifest=root/'DELIVERY_MANIFEST.json'
expected=(root/'SHA256SUMS.txt').read_text(encoding='utf-8').split()[0]
assert hashlib.sha256(manifest.read_bytes()).hexdigest()==expected,'Manifest mismatch'
rows=json.loads(manifest.read_text(encoding='utf-8'))['files']
for i,row in enumerate(rows):
    path=root/row['path']
    assert path.resolve().is_relative_to(root.resolve()),row['path']
    assert path.is_file() and path.stat().st_size==row['bytes'],row['path']
    with path.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256'],row['path']
print('PASS:',len(rows),'payload members; SHA256 and sizes verified')
'''


def package():
    started = time.perf_counter()
    if ARCHIVE.exists() or ARCHIVE.with_suffix(".zip.partial").exists():
        raise RuntimeError("Refusing to overwrite a delivery; choose a new versioned name")
    inventory = json.loads((OUT / "inventory.json").read_text(encoding="utf-8"))
    if inventory["scan_errors"]:
        raise RuntimeError("Resolve inventory scan errors before packaging")
    historical = history_check()
    selected = {row["path"] for row in inventory["selected"]}
    for name, digest in zip(APK_NAMES, APK_HASHES):
        if sha(ROOT / name) != digest:
            raise RuntimeError("Accepted APK changed: " + name)
        with zipfile.ZipFile(ROOT / name) as apk:
            assert not any(Path(n).suffix.lower() in WEIGHTS for n in apk.namelist()), name
        selected.add(name)
    excluded = [row for row in inventory["excluded_files"] if row["path"] not in selected]
    omitted_payloads = []
    for row in excluded:
        if row["reason"] == "model_weight_or_serialized_export":
            print("Hashing omitted payload " + row["path"], flush=True)
            omitted_payloads.append({**row, "sha256": sha(ROOT / row["path"])})
    write_json("OMITTED_WEIGHTS_AND_SERIALIZED_FILES.json", {"freshly_hashed": True, "files": omitted_payloads,
        "note": "Includes conservative omission of upstream vocabulary GGUF/sample tensors and binary serializations; explicitly pruned private/toolchain/temp trees not inventoried."})
    write_json("EXCLUSIONS.json", {"files": excluded, "directories_not_descended": inventory["excluded_directories"],
        "retained_apks": list(APK_NAMES), "rules": "See the delivered packaging script and START_HERE.md; no model weights, private signing custody or dependency environments are supplied."})
    repositories = []
    for rel in ("vendor/llama.cpp", "vendor/executorch", "vendor/flash-attn", "reference/mor/official"):
        path = ROOT / rel
        if not (path / ".git").exists():
            repositories.append({"path": rel, "head": None, "tracked_dirty_entries": None,
                "note": "Source directory has no independent Git metadata; do not accidentally report the parent project HEAD as this dependency revision. Consult original environment/acquisition records."})
            continue
        cmd = ["git", "-c", f"safe.directory={path.as_posix()}", "-C", str(path)]
        head = subprocess.check_output(cmd + ["rev-parse", "HEAD"]).decode().strip()
        status = subprocess.check_output(cmd + ["status", "--porcelain", "--untracked-files=no"])
        repositories.append({"path": rel, "head": head, "tracked_dirty_entries": len(status.splitlines())})
    write_json("DEPENDENCY_REPOSITORIES.json", {"repositories": repositories,
        "scope": "Included current source; model/serialized fixtures and generated dependencies intentionally omitted. Git internals/submodule stores not supplied."})
    status = git("status", "--porcelain=v1", "--untracked-files=no").decode("utf-8", errors="replace").splitlines()
    write_json("WORKTREE_SNAPSHOT.json", {"head": git("rev-parse", "HEAD").decode().strip(),
        "branch": git("branch", "--show-current").decode().strip(), "tracked_worktree_status": status,
        "snapshot": "CURRENT_WORKTREE_NOT_CLEAN_COMMIT", "historical_guard": historical,
        "unfinished_source": ["product/packrag/builder_contracts.py"],
        "new_inference_or_device_tests_during_packaging": False})
    (OUT / "RESTORE_AND_BUILD.md").write_text(RESTORE, encoding="utf-8")
    (OUT / "VERIFY_EXTRACTED.py").write_text(VERIFY, encoding="utf-8")
    combined = ("# FULL DOCUMENTATION — current handoff\n\nSnapshot: 15 October 2026, Africa/Casablanca.\n\n"
        "M4 accepted; M5–M8 unfinished. Read START_HERE.md, STATUS.md and PLAN.md first.\n"
        "This compilation retains the recorded chronology; older dated claims are historical,\n"
        "not claims about the latest product. It documents the recorded work, including failures;\n"
        "it is not a reconstructed transcript of unlogged commands. Original files remain unchanged.\n\n"
        "## Part 1 — original full documentation\n\n" + (ROOT / "FULL DOCUMENTATION.md").read_text(encoding="utf-8")
        + "\n\n## Part 2 — subsequent v1.3 working documentation\n\n"
        + (ROOT / "docs/v1.3/FULL_DOCUMENTATION_WORKING.md").read_text(encoding="utf-8")
        + "\n\n## Part 3 — detailed M4 implementation log\n\n"
        + (ROOT / "docs/v1.3/M4_IMPLEMENTATION_LOG.md").read_text(encoding="utf-8"))
    (OUT / "FULL DOCUMENTATION.md").write_text(combined, encoding="utf-8")
    steps = """# Packaging steps and interpretation limits

1. Read the current STATUS/PLAN, current M4 acceptance/reproduction record,
   original packaging/restoration instructions, public-checkpoint selection
   rules, product README, asset lock and build helper. No product was changed.
2. Inventory the current workspace without following links/reparse points. The
   first exploratory scan encountered access-restricted test temporary trees;
   they were excluded explicitly with other temporary/build/private trees, then
   the inventory was repeated and completed with zero scan errors. No ACL was
   changed, no inaccessible evidence was claimed inspected, and no originals were
   removed. Current source/docs and public evidence were selected, not Git HEAD
   alone, so unfinished source and post-checkpoint docs remain visible.
   An initial packaging preparation stopped before creating a ZIP because a
   dependency directory without Git metadata caused Git to search its parent
   repository. The helper was corrected to record that dependency's revision as
   unavailable instead of substituting the parent HEAD. No global Git trust
   setting was changed and no product/evidence file was modified.
3. Exclude weights/serialized exports, downloaded toolchains/environments,
   caches, prior ZIPs and redundant binaries. Keep exactly the accepted primary
   build-0120 app/test pair, verify their recorded SHA256 and check APK members
   for omitted model formats. Keep original reports and source-at-build maps.
4. Re-hash all detected omitted model/serialized files and record size/SHA256;
   retain pinned restoration/build instructions. Do not enumerate private custody
   or omitted toolchain/temp internals. Keep public verification keys and signed
   test packs; never include signing seeds or private keystores.
5. Verify all frozen historical-guard files against their original SHA256 before
   packaging. Generate a current-state guide, worktree/dependency identity,
   exclusions ledger and consolidated full documentation. Original documentation,
   experimental logs and failure outputs are copied byte-for-byte, not rewritten.
6. Write a standard ZIP using DEFLATE level 9, preserving logical source paths
   beneath PackRAG/. Inventory every delivered payload's exact bytes and SHA256
   while streaming. Add DELIVERY_MANIFEST.json and its SHA256SUMS.txt. Reject any
   duplicate, unsafe path or accidentally included weight/private-custody member.
7. Re-read EVERY ZIP member and verify SHA256, byte length and stream CRC; verify
   extracted-style manifest verification in an isolated fresh folder. Check all
   selected current source bytes still match the snapshot and recheck historical
   guard. Require strictly less than 500000000 bytes, then finalize the filename
   and write external ZIP SHA256 and PACKAGE_VERIFICATION.json.

No new pytest, device, model or benchmark run is needed for packaging unchanged
product source. Archive integrity is not new runtime acceptance. Later worktree
source is explicitly distinguished from dated accepted build/test source. Git
history itself is not bundled; accepted commit identities and original source
capsules/manifests/reports remain. Temporary test-created files may appear as
missing in tracked status; no successful test or source identity is inferred
from them. The packaging pass does not check the old optional emulator's current
state, alter the phone, reset user data, change radios or promote its timeout.

The latest request is for ONE ZIP below 500 MB; this supersedes the earlier
three-piece delivery preference for this handoff. Final owner packs are excluded.
"""
    (OUT / "PACKAGING_STEPS.md").write_text(steps, encoding="utf-8")
    (OUT / "START_HERE.md").write_text(START, encoding="utf-8")
    for path in OUT.iterdir():
        if path.is_file() and path.name != "inventory.json":
            selected.add(path.relative_to(ROOT).as_posix())
    # Also expose the starting guide at archive root without modifying the repository README.
    paths = [(rel, ROOT / rel) for rel in sorted(selected)]
    paths.append(("START_HERE.md", OUT / "START_HERE.md"))
    assert len({name for name, _ in paths}) == len(paths)
    partial = ARCHIVE.with_suffix(".zip.partial")
    entries = []
    print(f"Writing {len(paths)} files with DEFLATE level 9", flush=True)
    with zipfile.ZipFile(partial, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        for i, (name, path) in enumerate(paths):
            assert not name.startswith("/") and ".." not in Path(name).parts
            assert not (PRUNE - {"delivery-2026-10-15"}).intersection(Path(name).parts)
            assert path.suffix.lower() not in WEIGHTS | SECRET
            assert not linked(path)
            before = path.stat()
            digest = hashlib.sha256()
            size = 0
            info = zipfile.ZipInfo.from_file(path, "PackRAG/" + name)
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | (0o755 if path.suffix == ".sh" else 0o644)) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            info._compresslevel = 9
            with path.open("rb") as src, archive.open(info, "w", force_zip64=True) as dest:
                while block := src.read(1024 * 1024):
                    digest.update(block)
                    size += len(block)
                    dest.write(block)
            after = path.stat()
            assert before.st_size == size == after.st_size and before.st_mtime_ns == after.st_mtime_ns, name
            entries.append({"path": name, "bytes": size, "sha256": digest.hexdigest()})
            if i % 2000 == 0:
                print(f"Written {i}/{len(paths)}", flush=True)
        manifest = {"snapshot_date": "2026-10-15 Africa/Casablanca", "full_project_complete": False,
            "models_and_exports_excluded": True, "files": entries,
            "self_note": "Manifest and SHA256SUMS excluded from payload self-hashes; SHA256SUMS authenticates manifest. External ZIP digest covers everything."}
        write_json("DELIVERY_MANIFEST.json", manifest)
        sums = sha(OUT / "DELIVERY_MANIFEST.json") + "  DELIVERY_MANIFEST.json\n"
        (OUT / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
        for name in ("DELIVERY_MANIFEST.json", "SHA256SUMS.txt"):
            archive.write(OUT / name, "PackRAG/" + name)
    assert partial.stat().st_size < LIMIT, "ZIP exceeds strict 500 MB limit"
    expected = {"PackRAG/" + row["path"]: row for row in entries}
    for name in ("DELIVERY_MANIFEST.json", "SHA256SUMS.txt"):
        expected["PackRAG/" + name] = {"sha256": sha(OUT / name), "bytes": (OUT / name).stat().st_size}
    print("Verifying all archive SHA256, lengths and CRCs", flush=True)
    with zipfile.ZipFile(partial) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) == len(expected) and set(names) == set(expected)
        for i, (name, row) in enumerate(expected.items()):
            with archive.open(name) as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            assert archive.getinfo(name).file_size == row["bytes"] and digest == row["sha256"], name
            if i % 3000 == 0:
                print(f"Verified {i}/{len(expected)}", flush=True)
    for name, path in paths:
        row = expected["PackRAG/" + name]
        assert path.stat().st_size == row["bytes"] and sha(path) == row["sha256"], name
    assert history_check() == historical
    partial.rename(ARCHIVE)
    digest = sha(ARCHIVE)
    ARCHIVE.with_suffix(".zip.sha256").write_text(digest + "  " + ARCHIVE.name + "\n", encoding="ascii")
    verification = {"status": "PASS_ALL_ARCHIVE_MEMBERS_SHA256_SIZE_CRC", "archive": str(ARCHIVE),
        "bytes": ARCHIVE.stat().st_size, "MB_decimal": ARCHIVE.stat().st_size / 1_000_000,
        "MiB": ARCHIVE.stat().st_size / 1_048_576, "limit_bytes": LIMIT,
        "strictly_below_limit": ARCHIVE.stat().st_size < LIMIT, "sha256": digest,
        "members": len(expected), "payload_files": len(entries), "historical_guard": historical,
        "current_source_still_matches": True, "new_runtime_tests": False,
        "extracted_verification": "PENDING_SEPARATE_FRESH_EXTRACTION_CHECK",
        "elapsed_seconds": time.perf_counter() - started}
    write_json("PACKAGE_VERIFICATION.json", verification)
    print(json.dumps(verification, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["inventory", "package"])
    args = parser.parse_args()
    scan() if args.action == "inventory" else package()
