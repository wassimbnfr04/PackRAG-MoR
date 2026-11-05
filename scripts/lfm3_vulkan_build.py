"""Build an isolated Vulkan plugin from the SAME native commit; no product pins."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import urllib.request
from scripts.lfm3_prepare import ROOT

OUT=ROOT/'artifacts/improvements/lfm3-gpu-phone-2026-10-28-0001'
BASE=ROOT/'vendor/comparison'
SOURCE=BASE/'llama.cpp-8642541b255bfb5dc39cd351a178be09013a55d6'
DEPS=BASE/'vulkan-headers-pinned'
BUILD=BASE/'android-vulkan-build-0001'
STL='c++_static'
SDK=ROOT.parent/'vendor/android-sdk'
CMAKE=SDK/'cmake/3.31.1/bin/cmake.exe'
NINJA=SDK/'cmake/3.31.1/bin/ninja.exe'
NDK=SDK/'ndk/30.0.16248370'
HOST_BIN=ROOT.parent/'04_LFM25_26B_Candidate_Evidence/runtime/llvm-mingw-20260922-ucrt-x86_64/bin'
HEADERS=(('Vulkan-Headers','73814d006638aa00bd553215b054f0f02e457e22'),
    ('SPIRV-Headers','fbf86836a9b1966586faf7be7bb8a6440e156d62'))


def write(path,data):path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


def command(args,name,env):
    with (OUT/(name+'.log')).open('wb') as log:
        result=subprocess.run([str(a) for a in args],env=env,stdout=log,stderr=subprocess.STDOUT)
    write(OUT/(name+'-command.json'),dict(args=[str(a) for a in args],exit_code=result.returncode))
    if result.returncode:raise RuntimeError('Build step failed: '+name)


def main():
    OUT.mkdir(parents=True,exist_ok=True);DEPS.mkdir(parents=True,exist_ok=True)
    pins=[]
    for name,revision in HEADERS:
        archive=DEPS/(name+'-'+revision+'.tar.gz')
        if not archive.exists():
            with urllib.request.urlopen(f'https://codeload.github.com/KhronosGroup/{name}/tar.gz/{revision}',timeout=90) as src,archive.open('wb') as dst:
                while block:=src.read(4*1024*1024):dst.write(block)
        with tarfile.open(archive) as bundle:bundle.extractall(DEPS,filter='data')
        pins.append(dict(repository='KhronosGroup/'+name,revision=revision,archive_bytes=archive.stat().st_size,
            archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))
    archive=BASE/'llama-8642541b2-source.tar.gz'
    write(OUT/'source-identities.json',dict(llama_cpp_commit='8642541b255bfb5dc39cd351a178be09013a55d6',
        source_archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),headers=pins,upstream_source_edited=False))
    env=dict(os.environ);env['PATH']=str(HOST_BIN)+os.pathsep+str(CMAKE.parent)+os.pathsep+env.get('PATH','')
    c=HOST_BIN/'x86_64-w64-mingw32-clang.exe';cxx=HOST_BIN/'x86_64-w64-mingw32-clang++.exe'
    stage=DEPS/'install'
    for name,revision in HEADERS:
        source=DEPS/(name+'-'+revision);build=DEPS/(name+'-build')
        command([CMAKE,'-S',source,'-B',build,'-G','Ninja',f'-DCMAKE_MAKE_PROGRAM={NINJA}',
            f'-DCMAKE_C_COMPILER={c}',f'-DCMAKE_CXX_COMPILER={cxx}',f'-DCMAKE_INSTALL_PREFIX={stage}',
            '-DCMAKE_BUILD_TYPE=Release','-DBUILD_TESTING=OFF','-DSPIRV_HEADERS_ENABLE_TESTS=OFF',
            '-DSPIRV_HEADERS_ENABLE_EXAMPLES=OFF','-DVULKAN_HEADERS_ENABLE_TESTS=OFF'],name+'-configure',env)
        command([CMAKE,'--install',build],name+'-install',env)
    configs=list(stage.rglob('SPIRV-HeadersConfig.cmake'))
    if len(configs)!=1:raise RuntimeError('SPIR-V package installation ambiguous')
    toolchain=OUT/'host-toolchain.cmake'
    toolchain.write_text('set(CMAKE_SYSTEM_NAME Windows)\nset(CMAKE_C_COMPILER "'+c.as_posix()+'")\nset(CMAKE_CXX_COMPILER "'+cxx.as_posix()+'")\n',encoding='utf8')
    sysroot=NDK/'toolchains/llvm/prebuilt/windows-x86_64/sysroot'
    args=[CMAKE,'-S',SOURCE,'-B',BUILD,'-G','Ninja',f'-DCMAKE_MAKE_PROGRAM={NINJA}',
        f'-DCMAKE_TOOLCHAIN_FILE={NDK}/build/cmake/android.toolchain.cmake','-DANDROID_ABI=arm64-v8a',
        '-DANDROID_PLATFORM=android-28',f'-DANDROID_STL={STL}','-DCMAKE_BUILD_TYPE=Release',
        '-DGGML_VULKAN=ON','-DGGML_CPU=OFF','-DGGML_BACKEND_DL=ON','-DBUILD_SHARED_LIBS=ON',
        '-DGGML_NATIVE=OFF','-DGGML_OPENMP=OFF','-DGGML_LLAMAFILE=OFF','-DLLAMA_OPENSSL=OFF',
        '-DLLAMA_BUILD_TESTS=OFF','-DLLAMA_BUILD_EXAMPLES=OFF','-DLLAMA_BUILD_SERVER=OFF','-DLLAMA_CURL=OFF',
        f'-DVulkan_INCLUDE_DIR={stage}/include',f'-DVulkan_LIBRARY={sysroot}/usr/lib/aarch64-linux-android/28/libvulkan.so',
        f'-DVulkan_GLSLC_EXECUTABLE={NDK}/shader-tools/windows-x86_64/glslc.exe',
        f'-DSPIRV-Headers_DIR={configs[0].parent}',f'-DGGML_VULKAN_SHADERS_GEN_TOOLCHAIN={toolchain}']
    if STL=='c++_shared':args.append('-DCMAKE_MODULE_LINKER_FLAGS=-Wl,--no-undefined')
    command(args,'android-vulkan-configure',env)
    command([CMAKE,'--build',BUILD,'--target','ggml-vulkan','--parallel','8'],'android-vulkan-build',env)
    plugins=list(BUILD.rglob('libggml-vulkan.so'))
    if len(plugins)!=1:raise RuntimeError('Missing/ambiguous GPU plugin')
    with plugins[0].open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
    write(OUT/'plugin-verified.json',dict(path=str(plugins[0]),sha256=sha,bytes=plugins[0].stat().st_size,
        native_commit='8642541b255bfb5dc39cd351a178be09013a55d6',source_edited=False,
        purpose='EXPERIMENTAL_PLUGIN_NOT_APP_PROMOTION'))
    print('Vulkan plugin built',plugins[0],sha,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--shared',action='store_true');args=parser.parse_args()
    if args.shared:
        OUT=OUT/'shared-0002';BUILD=BASE/'android-vulkan-build-0002';STL='c++_shared'
    main()
