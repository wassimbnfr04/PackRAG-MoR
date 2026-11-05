"""Download and pin isolated official LFM3 comparison assets, never product pins."""
import hashlib
import json
from pathlib import Path
import time
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/improvements/lfm3-2026-10-28-0001'
WEIGHTS = ROOT / 'models/comparison/lfm3-1.7b'
RUNTIME = ROOT / 'vendor/comparison/llama-b11960'
MODEL_REV = 'b3f2ae5d73cd3c91bf40e8ba752c648aa05dffdf'
BASE_REV = '40ebe0aa6662c9d40389c2f5d565b6a2c6aebacd'
FILE = 'LFM3-1.7B-QAD-Q4_0.gguf'
MODEL_SHA = '43a7d09a0e9cba91b63eb7052488b9564569bddfd65754d2e426465e572a7452'
MODEL_SIZE = 1049615680


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def get(url):
    with urllib.request.urlopen(url, timeout=90) as response:
        return response.read()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def download(url, target, expected_size, expected_sha):
    if target.exists():
        if target.stat().st_size == expected_size and digest(target) == expected_sha:
            print('Already verified', target.name, flush=True)
            return
        raise RuntimeError('Existing final asset differs: ' + str(target))
    partial = target.with_suffix(target.suffix + '.partial')
    for attempt in range(4):
        offset = partial.stat().st_size if partial.exists() else 0
        request = urllib.request.Request(url + ('&' if '?' in url else '?') + 'download=true&time=' + str(time.time_ns()),
            headers={'Range': f'bytes={offset}-'} if offset else {})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                if offset and (response.status != 206 or not response.headers.get('Content-Range', '').startswith(f'bytes {offset}-')):
                    raise RuntimeError('Server did not honor resume offset')
                mode = 'ab' if offset else 'wb'
                with partial.open(mode) as stream:
                    report = offset
                    while block := response.read(8 * 1024 * 1024):
                        stream.write(block)
                        if stream.tell() > expected_size:
                            raise RuntimeError('Unexpected asset length')
                        if stream.tell() - report >= 64 * 1024 * 1024:
                            report = stream.tell()
                            print(target.name, report, '/', expected_size, flush=True)
            if partial.stat().st_size != expected_size or digest(partial) != expected_sha:
                raise RuntimeError('Downloaded asset size/hash mismatch')
            partial.replace(target)
            print('Verified', target.name, expected_size, expected_sha, flush=True)
            return
        except (OSError, TimeoutError) as error:
            print('Transport attempt', attempt + 1, type(error).__name__, str(error)[:200], flush=True)
            if attempt == 3:
                raise
    raise RuntimeError('Download incomplete')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WEIGHTS.mkdir(parents=True, exist_ok=True)
    RUNTIME.mkdir(parents=True, exist_ok=True)
    official = OUT / 'official-base-files'
    official.mkdir(exist_ok=True)
    hashes = {}
    for filename in ('README.md', 'chat_template.jinja', 'tokenizer_config.json', 'config.json', 'generation_config.json'):
        path = official / filename
        data = get(f'https://huggingface.co/LiquidAI/LFM3-1.7B/resolve/{BASE_REV}/{filename}')
        if path.exists() and path.read_bytes() != data:
            raise RuntimeError('Frozen official metadata changed')
        path.write_bytes(data)
        hashes[filename] = digest(path)
    release = json.loads(get('https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b11960'))
    assets = [a for a in release['assets'] if 'win-cpu-x64' in a['name'] and a['name'].endswith('.zip')]
    if len(assets) != 1:
        raise RuntimeError('Ambiguous CPU artifact: ' + str([a['name'] for a in release['assets'] if 'win' in a['name']]))
    asset = assets[0]
    archive = RUNTIME / asset['name']
    sha = asset['digest'].removeprefix('sha256:')
    write(OUT / 'download-plan.json', dict(model_repository='LiquidAI/LFM3-1.7B-GGUF', model_revision=MODEL_REV,
        model_file=FILE, model_bytes=MODEL_SIZE, model_sha256=MODEL_SHA, official_base_revision=BASE_REV,
        official_files=hashes, runtime_release=release['tag_name'], runtime_target=release['target_commitish'],
        runtime_asset=asset, owner_authorization='2026-10-28: test LFM3 first for completeness and Arabic',
        product_model_or_runtime_changed=False))
    download(asset['browser_download_url'], archive, asset['size'], sha)
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            target = (RUNTIME / member.filename).resolve()
            if not target.is_relative_to(RUNTIME.resolve()):
                raise RuntimeError('Unsafe runtime archive member')
        bundle.extractall(RUNTIME)
    download(f'https://huggingface.co/LiquidAI/LFM3-1.7B-GGUF/resolve/{MODEL_REV}/{FILE}',
        WEIGHTS / FILE, MODEL_SIZE, MODEL_SHA)
    binaries = list(RUNTIME.rglob('llama-server.exe'))
    if len(binaries) != 1:
        raise RuntimeError('Ambiguous server binary')
    write(OUT / 'assets-verified.json', dict(model= str(WEIGHTS / FILE), model_sha256=MODEL_SHA,
        model_bytes=MODEL_SIZE, binary=str(binaries[0]), binary_sha256=digest(binaries[0]),
        runtime_files={p.relative_to(RUNTIME).as_posix(): digest(p) for p in RUNTIME.rglob('*') if p.is_file() and p != archive},
        official_base_revision=BASE_REV, model_revision=MODEL_REV))


if __name__ == '__main__':
    main()
