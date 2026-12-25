"""Native Windows fallback of the frozen host study; unchanged questions and policy.

WSL attempt 0001 failed before inference because virtualization was disabled.
This is a separately versioned host build/run, not a production lock change.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import threading
import time
import urllib.error
import urllib.request

from transformers.utils.chat_template_utils import _compile_jinja_template
from product.packrag.generation_policy import BASELINE
from scripts import run_expertise_host_20261018 as base

ROOT=base.ROOT
RUN=ROOT/'artifacts/evaluations/expertise-host-2026-10-18-0002'
BUILD=ROOT/'artifacts/evaluations/host-native-runtime-2026-10-18-0002'
BINARY=BUILD/'bin/llama-server.exe'
PORT=18742
OriginalBackend=base.LlamaBackend
original_protocol=base.protocol


class NativeBackend(OriginalBackend):
    def __init__(self):
        frozen=json.loads((RUN/'native-build-identity.json').read_text(encoding='utf-8'))
        assert base.digest(base.MODEL)==base.LOCK['generator']['sha256']
        assert base.digest(base.TEMPLATE)==base.LOCK['generator']['chat_template_sha256']
        assert base.digest(BINARY)==frozen['binary_sha256']
        self.url=f'http://127.0.0.1:{PORT}'
        self.http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self._mutex=threading.Lock();self.generation_policy=BASELINE
        self.template=_compile_jinja_template(base.TEMPLATE.read_text(encoding='utf-8'))
        self.metadata=dict(model_sha256=base.digest(base.MODEL),template_sha256=base.digest(base.TEMPLATE),runtime_binary_sha256=frozen['binary_sha256'],
            llama_cpp_commit=base.LOCK['generator']['llama_cpp_commit'],quantization='QAD-Q4_0',backend='llama.cpp-cpu-windows-research')


def native_protocol():
    return {**original_protocol(),'host':'Native Windows CPU, fallback for unavailable WSL',
        'backend_identity':'New static Windows build of unchanged pinned llama.cpp source; not Linux/Android binary equivalence',
        'native_build_directory':BUILD.relative_to(ROOT).as_posix()}


def verify_native_freeze():
    frozen=json.loads((RUN/'freeze-manifest.json').read_text(encoding='utf-8'))
    for n,h in frozen['files'].items():assert base.digest(RUN/n)==h,n
    for n,h in frozen['implementation'].items():assert base.digest(ROOT/n)==h,n
    identity=json.loads((RUN/'native-build-identity.json').read_text(encoding='utf-8'))
    assert base.digest(base.MODEL)==base.LOCK['generator']['sha256']
    assert base.digest(base.TEMPLATE)==base.LOCK['generator']['chat_template_sha256']
    assert base.digest(BINARY)==identity['binary_sha256']
    return frozen


def process_memory(pid):
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
    kernel=ctypes.windll.kernel32;psapi=ctypes.windll.psapi
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD]
    handle=kernel.OpenProcess(0x1010,False,pid)
    if not handle:return {'sample_unavailable':True}
    try:
        counters=Counters();counters.cb=ctypes.sizeof(counters)
        if not psapi.GetProcessMemoryInfo(handle,ctypes.byref(counters),counters.cb):return {'sample_unavailable':True}
        return dict(working_set_bytes=counters.WorkingSetSize,cumulative_peak_working_set_bytes=counters.PeakWorkingSetSize)
    finally:kernel.CloseHandle(handle)


def native_memory_sample():
    pid=int((RUN/'owned-server.pid').read_text().strip())
    return dict(python_encoder_process=process_memory(os.getpid()),native_generator_process=process_memory(pid),
        scope='Separate Windows process working sets/cumulative peaks; not simultaneous total system peak or phone memory')


@contextmanager
def native_server():
    http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:http.open(f'http://127.0.0.1:{PORT}/health',timeout=1).close()
    except (urllib.error.URLError,TimeoutError):pass
    else:raise RuntimeError('Native evaluation port already in use; not stopping unowned process')
    args=[str(BINARY),'-m',str(base.MODEL),'-c','3072','-t','8','-tb','8','-ngl','0','-np','1',
        '--host','127.0.0.1','--port',str(PORT),'--jinja','--chat-template-file',str(base.TEMPLATE),'--no-warmup','--perf']
    log=(RUN/'server.log').open('xb');started=time.perf_counter()
    process=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    (RUN/'owned-server.pid').write_text(str(process.pid),encoding='ascii')
    try:
        while time.perf_counter()-started<180:
            if process.poll() is not None:raise RuntimeError('Native server exited; inspect preserved server.log')
            try:
                with http.open(f'http://127.0.0.1:{PORT}/health',timeout=2) as response:ready=json.load(response)
                if ready.get('status')=='ok':break
            except (urllib.error.URLError,TimeoutError):time.sleep(.5)
        else:raise TimeoutError('Native server readiness timeout')
        base.write(RUN/'server-identity.json',dict(argv=args,host='Native Windows CPU',model_sha256=base.digest(base.MODEL),binary_sha256=base.digest(BINARY),
            template_sha256=base.digest(base.TEMPLATE),start_to_ready_ms=(time.perf_counter()-started)*1000,
            source_commit=base.LOCK['generator']['llama_cpp_commit'],production_linux_binary_pin_unchanged=True))
        yield NativeBackend()
    finally:
        if process.poll() is None:process.terminate()
        try:process.wait(timeout=15)
        except subprocess.TimeoutExpired:process.kill();process.wait(timeout=10)
        base.write(RUN/'server-stop.json',dict(pid=process.pid,returncode=process.returncode,scope='Only owned native Popen process stopped after evaluation/exception'))
        log.close()


def prepare_native():
    base.prepare()
    previous=ROOT/'artifacts/evaluations/expertise-host-2026-10-18-0001'
    for n in ('frozen-dataset.json','frozen-schedule.json'):assert base.digest(previous/n)==base.digest(RUN/n),n
    vendor=ROOT/'vendor/llama.cpp'
    command=['git','-c','safe.directory='+vendor.as_posix(),'-C',str(vendor)]
    commit=subprocess.check_output(command+['rev-parse','HEAD'],text=True).strip()
    dirty=subprocess.check_output(command+['status','--short'],text=True).strip()
    assert commit==base.LOCK['generator']['llama_cpp_commit'] and not dirty
    identity=dict(recorded_at=datetime.now(timezone.utc).isoformat(),binary_sha256=base.digest(BINARY),binary_bytes=BINARY.stat().st_size,
        source_commit=commit,source_clean=True,configure_arguments_sha256=base.digest(BUILD/'configure-arguments.json'),build_log_sha256=base.digest(BUILD/'build.log'),
        native_runtime_only='No production model/config/binary lock modified',failed_WSL_run_preserved=previous.relative_to(ROOT).as_posix(),
        failed_build='host-native-runtime-2026-10-18-0001: Windows API target missing; new build uses _WIN32_WINNT/WINVER=0x0A00')
    base.write(RUN/'native-build-identity.json',identity)
    manifest_path=RUN/'freeze-manifest.json';manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    manifest['implementation'][Path(__file__).resolve().relative_to(ROOT).as_posix()]=base.digest(Path(__file__).resolve())
    manifest['files']['native-build-identity.json']=base.digest(RUN/'native-build-identity.json')
    manifest['native_fallback_note']='Before any inference: exact same dataset/schedule/system/caps; separately pinned native host binary and wrapper.'
    manifest_path.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Windows fallback frozen; original dataset/schedule byte-identical',flush=True)


def main():
    base.RUN=RUN;base.BINARY=BINARY;base.PORT=PORT;base.protocol=native_protocol
    base.server=native_server;base.memory_sample=native_memory_sample;base.verify_freeze=verify_native_freeze
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','run','execute']);args=parser.parse_args()
    if args.action in ('prepare','execute'):prepare_native()
    if args.action in ('run','execute'):
        try:base.run()
        except Exception as error:
            if RUN.exists() and not (RUN/'execution-failure.json').exists():base.write(RUN/'execution-failure.json',dict(type=type(error).__name__,message=str(error),status='FAILED_NOT_SUCCESS'))
            raise


if __name__=='__main__':main()
