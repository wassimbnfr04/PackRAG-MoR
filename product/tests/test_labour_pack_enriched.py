"""Format/compatibility fixtures use deliberately synthetic constant vectors.

They are NEVER retrieval/model results. Actual model vectors are measured by the
separate real build/evaluation command and evidence report.
"""
import inspect
import json
from pathlib import Path
import shutil
import sqlite3
import zipfile
import numpy as np
import pytest
from nacl.signing import SigningKey
from kpack_builder.core import PackError,make_kdx
from product.packrag.archive import audit_archive as old_audit,safe_path as old_path
from product.packrag.config import embedding_profile
from product.packrag.validation import validate_product
from kpack_builder.labour.archive_v13 import audit_archive as new_audit,safe_path as new_path
from kpack_builder.labour.baseline import build_pack
from kpack_builder.labour.common import CorpusError,read_jsonl
from kpack_builder.labour.enriched import ROOT,build_layer,validate_rich,write_signed,json_payload


def test_new_transport_adds_only_fixed_search_path_and_preserves_parser():
    assert inspect.getsource(old_audit)==inspect.getsource(new_audit)
    new_path('search.kdx')
    with pytest.raises(PackError):old_path('search.kdx')
    for path in ('../search.kdx','other.kdx','sources/search.kdx','search.kdx/../x'):
        with pytest.raises(PackError):new_path(path)


@pytest.fixture(scope='module')
def built(tmp_path_factory):
    root=tmp_path_factory.mktemp('rich-format-fixture');p=root/'corpus';(p/'extracted').mkdir(parents=True);(p/'reports').mkdir()
    for f in (ROOT/'corpus/labour-code/extracted').glob('*.jsonl'):shutil.copyfile(f,p/'extracted'/f.name)
    shutil.copyfile(ROOT/'corpus/labour-code/reports/token_lengths.csv',p/'reports/token_lengths.csv')
    units=read_jsonl(p/'extracted/units.jsonl')
    class Encoder:
        def encode(self,text):
            vector=np.zeros(384,dtype='<f4');vector[0]=1;return vector
    for layer in ('L0','L1'):build_pack(p,p/'compiled/early-0002'/layer,units,Encoder(),layer)
    rows=read_jsonl(p/'extracted/search_vector_rows.jsonl');array=np.zeros((len(rows),384),dtype='<f4');array[:,0]=1
    out=p/'compiled/search-0001';out.mkdir(parents=True);(out/'search.kdx').write_bytes(make_kdx(array,embedding_profile(),[r['id'] for r in rows]))
    result=root/'L4';build_layer(p,result,'L4')
    return root,p,result


def test_enriched_and_old_projection_readers_stay_separate(built):
    root,p,result=built;key=(result/'public-key.raw').read_bytes()
    assert validate_rich(result/'layered-development.kpack',[key])['status']=='PASS'
    assert validate_product(result/'legacy-compatible.kpack',[key],developer_mode=True)['status']=='PASS'
    with pytest.raises(PackError):validate_product(result/'layered-development.kpack',[key],developer_mode=True)


def corrupt_and_resign(result,work,name,mutate):
    work.mkdir();db=work/'knowledge.sqlite';shutil.copyfile(result/'knowledge.sqlite',db)
    with sqlite3.connect(db) as conn:mutate(conn)
    with zipfile.ZipFile(result/'layered-development.kpack') as z:
        manifest=json.loads(z.read('manifest.json'));payloads={f['path']:z.read(f['path']) for f in manifest['files']}
    payloads['knowledge.sqlite']=db.read_bytes();path=work/name
    write_signed(path,manifest,payloads,SigningKey((ROOT/'tests/signature_vector/test_private_key').read_bytes()))
    return path


def test_authentic_but_altered_source_span_fails_binding(built,tmp_path):
    _,_,result=built
    def mutate(db):
        key,raw=db.execute('SELECT id,payload FROM units LIMIT 1').fetchone();u=json.loads(raw);u['canonical_text']+='changed'
        db.execute('UPDATE units SET payload=? WHERE id=?',(json_payload(u),key))
    path=corrupt_and_resign(result,tmp_path/'changed','bad.kpack',mutate)
    with pytest.raises(CorpusError,match='SOURCE_BINDING'):validate_rich(path,[(result/'public-key.raw').read_bytes()])


def test_authentic_unknown_object_is_not_accepted(built,tmp_path):
    _,_,result=built
    path=corrupt_and_resign(result,tmp_path/'object','bad.kpack',lambda db:db.execute('CREATE VIEW unexpected AS SELECT 1'))
    with pytest.raises(CorpusError,match='DB_OBJECTS'):validate_rich(path,[(result/'public-key.raw').read_bytes()])


def test_authentic_unknown_search_unit_is_rejected(built,tmp_path):
    _,_,result=built
    def mutate(db):
        key,raw=db.execute('SELECT vector_row,payload FROM search_vectors LIMIT 1').fetchone();u=json.loads(raw);u['unit_id']='unknown'
        db.execute('UPDATE search_vectors SET payload=? WHERE vector_row=?',(json_payload(u),key))
    path=corrupt_and_resign(result,tmp_path/'vector','bad.kpack',mutate)
    with pytest.raises(CorpusError,match='VECTOR_SOURCE'):validate_rich(path,[(result/'public-key.raw').read_bytes()])
