"""Prepare only isolated native LFM3 phone assets; do not install/change the app."""
import json
from pathlib import Path
import subprocess
import tarfile
from scripts.lfm3_prepare import ROOT,OUT as ORIGINAL,download,digest

OUT=ROOT/'artifacts/improvements/lfm3-budget-phone-2026-10-28-0001'
LOCAL=ROOT/'vendor/comparison/llama-b11960-android'
REMOTE='/data/local/tmp/packrag-lfm3-budget-20261028'
SERIAL='R3CT908DHHR'
ADB=ROOT.parent/'vendor/android-sdk/platform-tools/adb.exe'


def adb(*args,timeout=300):
    result=subprocess.run([str(ADB),'-s',SERIAL,*args],capture_output=True,text=True,encoding='utf8',timeout=timeout)
    with (OUT/'adb-preparation.jsonl').open('a',encoding='utf8') as stream:
        stream.write(json.dumps(dict(args=args,code=result.returncode,stdout=result.stdout,stderr=result.stderr),ensure_ascii=False)+'\n')
    if result.returncode:raise RuntimeError('ADB preparation failed: '+result.stderr[:200])
    return result.stdout


def main():
    source=json.loads((OUT/'android-runtime-source.json').read_text())
    asset=source['assets'][0];LOCAL.mkdir(parents=True,exist_ok=True)
    archive=LOCAL/asset['name']
    download(asset['browser_download_url'],archive,asset['size'],asset['digest'].removeprefix('sha256:'))
    with tarfile.open(archive) as bundle:
        names=bundle.getnames()
        (OUT/'android-archive-files.json').write_text(json.dumps(names,indent=2),encoding='utf8')
        bundle.extractall(LOCAL,filter='data')
    servers=list(LOCAL.rglob('llama-server'))
    if len(servers)!=1:raise RuntimeError('Ambiguous Android server')
    server=servers[0]
    files=[server]+sorted(server.parent.glob('*.so'))
    model_pins=json.loads((ORIGINAL/'assets-verified.json').read_text())
    model=Path(model_pins['model'])
    adb('shell','mkdir','-p',REMOTE)
    for path in files:
        print('Push',path.name,path.stat().st_size,flush=True)
        adb('push',str(path),REMOTE+'/'+path.name)
    remote_model=REMOTE+'/'+model.name
    existing=adb('shell','ls','-l',REMOTE)
    if model.name not in existing:
        print('Push official LFM3 model',model.stat().st_size,flush=True)
        adb('push',str(model),remote_model,timeout=900)
    adb('shell','chmod','700',REMOTE+'/llama-server')
    actual=adb('shell','sha256sum',remote_model,timeout=90).split()[0]
    if actual!=model_pins['model_sha256']:raise RuntimeError('Phone model hash mismatch')
    identities={p.name:dict(bytes=p.stat().st_size,sha256=digest(p)) for p in files}
    for path in files:
        actual=adb('shell','sha256sum',REMOTE+'/'+path.name,timeout=60).split()[0]
        if actual!=identities[path.name]['sha256']:raise RuntimeError('Phone runtime hash mismatch')
    version=adb('shell',f'LD_LIBRARY_PATH={REMOTE}',REMOTE+'/llama-server','--version')
    (OUT/'phone-assets-verified.json').write_text(json.dumps(dict(serial=SERIAL,remote=REMOTE,
        remote_model=remote_model,model_sha256=model_pins['model_sha256'],runtime_files=identities,
        version=version,app_changed=False),indent=2),encoding='utf8')
    print('Phone model/runtime hashes VERIFIED',flush=True)


if __name__=='__main__':main()
