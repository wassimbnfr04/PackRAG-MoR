"""Capture a bounded product Android/build-script identity at test start."""
import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from product.packrag.config import file_sha

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    assert output.is_relative_to(ROOT) and not output.exists()
    files = [path for path in (ROOT / "product/android").rglob("*") if path.is_file()
             and not any(part in {"build", ".gradle", ".kotlin", ".cxx"} for part in path.relative_to(ROOT / "product/android").parts)
             and path.name != "local.properties"]
    files += list((ROOT / "product/config").glob("*.json"))
    files += [ROOT / "scripts/v13_build_android.ps1", Path(__file__).resolve()]
    record = {"recorded_utc": datetime.now(timezone.utc).isoformat(), "scope": "ANDROID_PRODUCT_AND_BUILD_CONFIG_AT_BUILD_START",
              "files": {str(path.relative_to(ROOT)).replace("\\", "/"): file_sha(path) for path in sorted(files)}}
    vendor = ROOT / "vendor/llama.cpp"
    git = ["git", "-c", "safe.directory=" + vendor.as_posix(), "-C", str(vendor)]
    commit = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(git + ["status", "--short"], text=True).strip()
    lock = json.loads((ROOT / "product/config/toolchain.lock.json").read_text(encoding="utf-8"))
    assert commit == lock["generator"]["llama_cpp_commit"] and not dirty, "Pinned native runtime must be clean"
    record["native_vendor"] = {"commit": commit, "working_tree_clean": not dirty}
    output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
