import hashlib
import json
from pathlib import Path
import tempfile
import numpy as np
import pytest
from scripts.french_development import ARTICLES,collect,build
from product.packrag.packs import VerifiedPack
from product.packrag.representations import select_representation


def source_tree(root,crlf=False):
    (root/'articles').mkdir(parents=True);(root/'sources').mkdir()
    metadata=[];checksums={}
    for number in ARTICLES:
        body="Règle générale ; sauf conditions plus favorables."
        text=f'ARTICLE {number}\n\n{body}\n'
        raw=(text.replace('\n','\r\n') if crlf else text).encode('utf8');name=f'articles/article_{number:03d}.txt'
        (root/name).write_bytes(raw);checksums[name]=hashlib.sha256(raw).hexdigest()
        metadata.append(dict(number=number,text=body,text_sha256=hashlib.sha256(body.encode('utf8')).hexdigest(),
            primary_source=f'https://example.invalid/article/{number}',adala_comparison_pages=[1,1],status='test-body'))
    (root/'articles.json').write_text(json.dumps(metadata),encoding='utf8')
    (root/'SHA256SUMS.json').write_text(json.dumps(checksums),encoding='utf8')
    (root/'LIRE_MOI.txt').write_text('Fixture provenance',encoding='utf8')
    (root/'sources/reference.json').write_text('{}',encoding='utf8')
    return checksums


@pytest.mark.parametrize('crlf',[False,True])
def test_capture_preserves_original_files_and_qualifications(tmp_path,crlf):
    original=tmp_path/'owner';checksums=source_tree(original,crlf)
    output=tmp_path/'captured';manifest=collect(original,output)
    assert len(manifest['rows'])==9
    for name,digest in checksums.items():
        assert (output/'inputs'/name).read_bytes()==(original/name).read_bytes()
        assert hashlib.sha256((original/name).read_bytes()).hexdigest()==digest
    assert 'sauf conditions' in manifest['rows'][0]['text']
    with pytest.raises(FileExistsError):collect(original,output)


def test_changed_owner_file_is_rejected_before_capture(tmp_path):
    original=tmp_path/'owner';source_tree(original)
    (original/'articles/article_014.txt').write_text('silently changed',encoding='utf8')
    with pytest.raises(ValueError,match='SOURCE_CHECKSUM_MISMATCH'):collect(original,tmp_path/'captured')


def test_matching_file_checksum_does_not_hide_different_metadata_body(tmp_path):
    original=tmp_path/'owner';source_tree(original)
    path=original/'articles.json';data=json.loads(path.read_text(encoding='utf8'));data[0]['text']='different rule'
    path.write_text(json.dumps(data),encoding='utf8')
    with pytest.raises(ValueError,match='ARTICLE_FILE_METADATA_MISMATCH'):collect(original,tmp_path/'captured')


def test_french_pack_retains_source_identity_and_complete_canonical_rendering(tmp_path,monkeypatch):
    monkeypatch.setattr(tempfile,'tempdir',str(tmp_path))
    original=tmp_path/'owner';source_tree(original);output=tmp_path/'captured';manifest=collect(original,output)
    class Tokenizer:
        def encode(self,*a,**kw):return type('Encoded',(),dict(ids=[1,2]))()
    class Encoder:
        tokenizer=Tokenizer()
        def encode(self,text):return np.ones(384,dtype=np.float32)/np.sqrt(384)
    path,key=build(output,manifest,Encoder())
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        assert pack.manifest['schema_version']=='1.1' and pack.manifest['languages']==['fr']
        assert pack.manifest['calibration']['status']=='UNCALIBRATED'
        assert len(pack.chunks)==9
        for chunk in pack.chunks:
            rendering=select_representation(chunk,(),preferred_language='fr')
            assert rendering.text==next(r['text'] for r in manifest['rows'] if r['id']==chunk['chunk_id'])
            assert rendering.text_sha256==chunk['sha256_original']
            assert chunk['redistribution_allowed']==0 and chunk['source_type']!='synthetic'
