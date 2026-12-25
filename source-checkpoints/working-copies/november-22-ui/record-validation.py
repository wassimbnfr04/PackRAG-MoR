import hashlib
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile


copy = Path(sys.argv[1])
workspace = Path(sys.argv[2])
demo = workspace / "PackRAG-Demo-FR-2026-11-15"
out = copy / "artifacts/ui-validation-0001"
if len(sys.argv) > 3:
    out = out / sys.argv[3]
app = copy / "PackRAG.apk"
test = copy / "product/android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk"
tools = workspace / "vendor/android-sdk/build-tools/37.0.0"


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(name, data):
    (out / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


original = json.loads((copy / "ANDROID_BASELINE.json").read_text(encoding="utf-8-sig"))
changed = []
for file in original:
    relative = file["path"]
    expected = file["sha256"]
    assert sha(demo / relative) == expected, relative
    if sha(copy / relative) != expected:
        changed.append(relative)

counts = dict(tests=0, failures=0, errors=0, skipped=0)
for result in (copy / "product/android").glob("*/build/test-results/testDebugUnitTest/TEST-*.xml"):
    suite = ET.parse(result).getroot()
    for key in counts:
        counts[key] += int(suite.get(key, 0))
assert counts == dict(tests=110, failures=0, errors=0, skipped=0), counts

with ZipFile(app) as current, ZipFile(demo / "artifacts/s24-2026-11-17-0001/run-0006/PackRAG-S24-CPU6.apk") as baseline:
    names = [
        name
        for name in baseline.namelist()
        if name.endswith("libpackrag_jni.so") or name.startswith("assets/generation-profile-")
        or name == "assets/toolchain.lock.json"
    ]
    preserved = {}
    for name in names:
        data = current.read(name)
        assert data == baseline.read(name), name
        preserved[name] = hashlib.sha256(data).hexdigest()
    assert all(not name.lower().endswith((".gguf", ".onnx")) for name in current.namelist())

badging = subprocess.check_output([str(tools / "aapt2.exe"), "dump", "badging", str(app)], encoding="utf-8")
assert "name='org.packrag.product.ui'" in badging
assert "application-label:'PackRAG'" in badging
assert "android.permission.INTERNET" not in badging
(out / "apk-badging.txt").write_text(badging, encoding="utf-8")

write_json("build-verification.json", {
    "apk": {"path": "PackRAG.apk", "bytes": app.stat().st_size, "sha256": sha(app),
            "package": "org.packrag.product.ui", "internet_permission": False},
    "instrumentation_apk_sha256": sha(test),
    "host_test_results": counts,
    "original_Android_inputs_verified": len(original),
    "modified_Android_inputs_in_the_copy": changed,
    "preserved_apk_components": preserved,
    "reference": str(demo),
    "included_demo_pack_sha256": sha(copy / "export/labour-code-L3-android-dev-0001.kpack"),
})
print(f"Verified {counts['tests']} host tests and {len(original)} original inputs. APK {app.stat().st_size:,} bytes.")
