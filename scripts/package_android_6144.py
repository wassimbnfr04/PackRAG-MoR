"""Package the source-identified Android 6144 development build without model weights.

New output locations are mandatory. No deletion or historical evidence rewriting.
"""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from scripts.native_source_identity import verify as verify_native

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT/'artifacts/improvements/android-sync-6144-2026-11-05-0001'
STAGE = ROOT/'.cache/android-6144-distribution-0001'
ZIP = ROOT/'export/PackRAG-Android-6144-2026-11-05.zip'
TOP = 'PackRAG-Android-6144-2026-11-05'
SOURCE_ROOTS = ('product','scripts','tests','kpack_builder','desktop','docs')
BLOCKED = {'.git','.private','.cache','__pycache__','.pytest_cache','.gradle','.kotlin','.cxx','node_modules'}
EXTERNAL = {'.gguf','.safetensors','.onnx','.pt','.pth','.pte','.apk','.exe','.dll','.seed','.pem','.jks','.keystore','.p12','.pfx','.pyc'}


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def git(*args):
    return subprocess.check_output(['git','-c','safe.directory='+ROOT.as_posix(),*args],cwd=ROOT).decode('utf8')


def allowed(name):
    path=Path(name)
    if any(p.lower() in BLOCKED for p in path.parts):
        return False
    if name.endswith('local.properties') or name.startswith('.packrag.local'):
        return False
    if path.suffix.lower() in EXTERNAL:
        return False
    if path.parts[0]=='product' and 'build' in path.parts:
        return False
    return True


def copy(source,destination):
    destination.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,destination)


def main():
    if STAGE.exists() or ZIP.exists():
        raise FileExistsError('Choose new versioned output locations; no overwrite')
    status=json.loads((RUN/'BUILD_STATUS.json').read_text())
    assert status['delivered_build']=='build-0004' and not status['source_drift']
    assert status['android_jvm_tests']['failures']==0
    STAGE.mkdir(parents=True)
    source=STAGE/'source'
    names={p for p in git('ls-files','-z').split('\0') if p and (ROOT/p).is_file() and allowed(p)}
    for base in SOURCE_ROOTS:
        for path in (ROOT/base).rglob('*'):
            if path.is_file():
                name=path.relative_to(ROOT).as_posix()
                if allowed(name):
                    names.add(name)
    # The legacy-compatible French pack is needed by the new manifest contract test.
    names.add('export/labour-code-L3-android-dev-0001.kpack')
    for name in sorted(names):
        copy(ROOT/name,source/name)
    native=json.loads((ROOT/'product/config/llama-source-archive.json').read_text())
    for name in native['files']:
        copy(ROOT/'vendor/llama.cpp'/name,source/'vendor/llama.cpp'/name)
    # Build-only tokenizer/config files are not model tensor weights.
    assets=json.loads((ROOT/'product/config/asset-downloads.json').read_text())['assets']
    for entry in assets:
        if not entry['path'].endswith(('.gguf','.onnx')):
            path=ROOT/entry['path']
            assert sha(path)==entry['sha256']
            copy(path,source/entry['path'])
    build=RUN/status['delivered_build']
    for old,new in [('app-debug.apk','PackRAG-Android-ranked-six-6144-development.apk'),
                    ('app-debug-androidTest.apk','PackRAG-Android-ranked-six-6144-tests.apk')]:
        assert sha(build/old)==status['apks'][old]['sha256']
        copy(build/old,STAGE/'build'/new)
    # Raw current build/test evidence; exclude duplicate APKs, scratch and model files.
    for path in RUN.rglob('*'):
        if not path.is_file():
            continue
        relative=path.relative_to(RUN)
        if path.suffix in ('.json','.xml','.log','.md','.txt') and not any(p in BLOCKED or p=='scratch' for p in relative.parts):
            copy(path,STAGE/'results'/relative)
    copy(RUN/'BUILD_STATUS.json',STAGE/'BUILD_STATUS.json')
    copy(ROOT/'docs/ANDROID_UPDATED_6144.md',STAGE/'README.md')
    identity=json.loads((build/'source-at-build-start.json').read_text(encoding='utf-8-sig'))
    missing=[name for name,expected in identity['files'].items() if not (source/name).is_file() or sha(source/name)!=expected]
    assert not missing,missing
    native_identity=verify_native(source,native['commit'])
    environment=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    environment.pop('PYTHONPATH',None)
    subprocess.run([sys.executable,'-B','-X','utf8',str(source/'scripts/bootstrap_packrag.py'),'native'],cwd=source,env=environment,check=True)
    current_android=[p for p in (ROOT/'product/android').rglob('*') if p.is_file() and allowed(p.relative_to(ROOT).as_posix())]
    assert all(sha(p)==sha(source/p.relative_to(ROOT)) for p in current_android)
    counts=Counter(p.suffix for p in current_android)
    audit=dict(status='COMPLETE_CURRENT_ANDROID_SOURCE_AND_BUILT_APKS_VERIFIED',
        current_android_files=len(current_android),kotlin=counts['.kt'],java=counts['.java'],cpp=counts['.cpp'],
        all_build_recorded_inputs=len(identity['files']),missing_or_changed_build_inputs=[],native_source=native_identity,
        native_source_files=len(native['files']),device_acceptance='PENDING_NOT_CLAIMED')
    (STAGE/'ARCHIVE_AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
    forbidden=re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{50,}|\bhf_[A-Za-z0-9]{30,}')
    files={}
    for path in sorted(STAGE.rglob('*')):
        if path.is_file():
            name=path.relative_to(STAGE).as_posix()
            if path.suffix in ('.md','.txt','.json','.py','.ps1','.log','.kt','.kts','.java','.cpp','.h','.html'):
                assert not forbidden.search(path.read_bytes()),'Credential-shaped data needs review: '+name
            files[name]=dict(bytes=path.stat().st_size,sha256=sha(path))
    manifest=dict(schema_version=1,archive=ZIP.name,source_base_commit=git('rev-parse','HEAD').strip(),
        local_android_port=True,files=files,count=len(files),uncompressed_bytes=sum(v['bytes'] for v in files.values()),
        model_tensor_weights=False,installed_toolchains=False,private_owner_signing_keys=False,
        upstream_vocabulary_test_fixtures=True)
    (STAGE/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (STAGE/'SHA256SUMS.txt').write_text(''.join(f"{row['sha256']}  {name}\n" for name,row in files.items()))
    ZIP.parent.mkdir(exist_ok=True)
    with ZipFile(ZIP,'x',compression=ZIP_DEFLATED,compresslevel=6,allowZip64=True) as archive:
        # Freeze archive membership as well as file hashes. A concurrent read-only
        # Python check must not inject new bytecode caches after manifest creation.
        for name in sorted([*files,'MANIFEST.json','SHA256SUMS.txt']):
            archive.write(STAGE/name,f'{TOP}/{name}')
    assert ZIP.stat().st_size<=500_000_000,'Requested 500 MB cap exceeded'
    with ZipFile(ZIP) as archive:
        assert archive.testzip() is None
        for name,row in files.items():
            with archive.open(f'{TOP}/{name}') as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256'],name
        assert len(archive.namelist())==len(files)+2
    result=dict(status='ZIP_CRC_AND_ALL_FILE_HASHES_PASS',path=str(ZIP),bytes=ZIP.stat().st_size,
        decimal_MB=round(ZIP.stat().st_size/1e6,2),MiB=round(ZIP.stat().st_size/1048576,2),
        sha256=sha(ZIP),files=len(files)+2,source_audit=audit)
    (RUN/'ZIP_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n')
    ZIP.with_suffix('.zip.sha256').write_text(result['sha256']+'  '+ZIP.name+'\n')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':
    main()
