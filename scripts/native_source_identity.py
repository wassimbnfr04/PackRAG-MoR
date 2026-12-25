"""Verify pinned llama.cpp from Git or an explicitly manifested source ZIP."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess


def verify(root: Path, expected: str):
    path = root/'vendor/llama.cpp'
    if (path/'.git').exists():
        command = ['git', '-c', 'safe.directory='+path.resolve().as_posix(), '-C', str(path)]
        commit = subprocess.check_output(command+['rev-parse','HEAD'],text=True).strip()
        dirty = subprocess.check_output(command+['status','--porcelain'],text=True).strip()
        if commit != expected or dirty:
            raise ValueError('llama.cpp must be clean at '+expected)
        return dict(commit=commit, working_tree_clean=True, verification_basis='GIT_CLEAN_PINNED_COMMIT')
    manifest_path = root/'product/config/llama-source-archive.json'
    row = json.loads(manifest_path.read_text(encoding='utf8'))
    if row['commit'] != expected or row['schema_version'] != 1 or not row['files']:
        raise ValueError('Invalid native source archive identity')
    for name, expected_hash in row['files'].items():
        parts = PurePosixPath(name).parts
        if not parts or '..' in parts or name.startswith('/') or ':' in name or '\\' in name:
            raise ValueError('Unsafe native archive path')
        source = path.joinpath(*parts)
        if source.is_symlink() or not source.resolve().is_relative_to(path.resolve()):
            raise ValueError('Native archive path escaped source root')
        with source.open('rb') as stream:
            actual = hashlib.file_digest(stream,'sha256').hexdigest()
        if actual != expected_hash:
            raise ValueError('Native archive file hash mismatch: '+name)
    actual = {p.relative_to(path).as_posix() for p in path.rglob('*') if p.is_file()}
    if actual != set(row['files']):
        raise ValueError('Unexpected or missing native archive files')
    return dict(commit=expected, working_tree_clean=True, verification_basis='ARCHIVE_ALL_FILES_HASH_VERIFIED',
                archive_manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest())
