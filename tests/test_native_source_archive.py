import hashlib
import json
import pytest
from scripts.native_source_identity import verify


def fixture(root):
    vendor=root/'vendor/llama.cpp';vendor.mkdir(parents=True)
    (vendor/'CMakeLists.txt').write_bytes(b'pinned native source')
    config=root/'product/config';config.mkdir(parents=True)
    manifest=dict(schema_version=1,commit='a'*40,files={'CMakeLists.txt':hashlib.sha256(b'pinned native source').hexdigest()})
    path=config/'llama-source-archive.json';path.write_text(json.dumps(manifest))
    return vendor,path,manifest


def test_archive_verification_works_without_git_and_binds_every_file(tmp_path):
    vendor,_,_=fixture(tmp_path)
    assert verify(tmp_path,'a'*40)['verification_basis']=='ARCHIVE_ALL_FILES_HASH_VERIFIED'
    (vendor/'extra.cpp').write_text('unexpected')
    with pytest.raises(ValueError,match='Unexpected or missing'):
        verify(tmp_path,'a'*40)


def test_archive_rejects_modified_native_source_and_wrong_commit(tmp_path):
    vendor,_,_=fixture(tmp_path)
    with pytest.raises(ValueError,match='identity'):
        verify(tmp_path,'b'*40)
    (vendor/'CMakeLists.txt').write_text('altered')
    with pytest.raises(ValueError,match='hash mismatch'):
        verify(tmp_path,'a'*40)


def test_archive_manifest_cannot_reference_parent_directory(tmp_path):
    _,path,row=fixture(tmp_path)
    row['files']={'../../outside': 'a'*64};path.write_text(json.dumps(row))
    with pytest.raises(ValueError,match='Unsafe'):
        verify(tmp_path,'a'*40)
