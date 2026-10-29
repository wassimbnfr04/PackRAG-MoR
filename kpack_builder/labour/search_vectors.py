"""Offline search-only vectors;every row resolves back to canonical French units."""
import argparse
from pathlib import Path
import time
import zipfile
import numpy as np
from kpack_builder.core import make_kdx,sha
from product.packrag.config import embedding_profile
from product.packrag.embedding import GraniteEncoder,document_input
from product.packrag.kdx import inspect_kdx,verify_mapping
from product.packrag.validation import validate_product
from .common import CorpusError,read_jsonl,sha_file,write_json,write_jsonl
from .baseline import embedding_text
from .cards import validate_cards


def build(workspace,run):
    root=Path(__file__).resolve().parents[2];p=Path(workspace);run=Path(run);run.mkdir(exist_ok=False,parents=True)
    import tempfile
    (run/'runtime-temp').mkdir();tempfile.tempdir=str((run/'runtime-temp').resolve())
    out=p/'compiled/search-0001';out.mkdir(exist_ok=False,parents=True);start=time.perf_counter()
    units=read_jsonl(p/'extracted/units.jsonl');cards=read_jsonl(p/'extracted/search_cards.jsonl');validate_cards(cards,units)
    base=p/'compiled/early-0002/L1';profile=embedding_profile();key=(base/'public-key.raw').read_bytes()
    validate_product(base/'labour-development.kpack',[key],developer_mode=True)
    old=np.load(base/'vectors.npy',allow_pickle=False);base_ids=[sha(u['id'].encode())[:24] for u in units]
    with zipfile.ZipFile(base/'labour-development.kpack') as z:
        if z.read('dense.kdx')!=make_kdx(old,profile,base_ids):raise CorpusError('BASE_VECTOR_SNAPSHOT_MISMATCH')
    encoder=GraniteEncoder(root.parent/'models/v1.3/granite');vectors=[];rows=[];cache={};calls=0
    def append(u,kind,origin,text,vector=None):
        nonlocal calls
        digest=sha(text.encode());length=len(encoder.tokenizer.encode(text,add_special_tokens=True).ids)
        if length>512:raise CorpusError('SEARCH_VECTOR_INPUT_EXCEEDS512:'+origin)
        if vector is None:
            if digest not in cache:cache[digest]=encoder.encode(text);calls+=1
            vector=cache[digest]
        vector=np.asarray(vector,dtype='<f4')
        if vector.shape!=(384,) or not np.isfinite(vector).all() or abs(float(np.linalg.norm(vector))-1)>.01:raise CorpusError('SEARCH_VECTOR_NORM')
        vid='search:'+sha((kind+':'+origin).encode())[:24]
        rows.append(dict(id=vid,row=len(rows),unit_id=u['id'],article=u['article'],kind=kind,origin_id=origin,
            input_sha256=digest,input_text=text,granite_tokens=length,source_text_sha256=u['text_sha256'],
            source_language='fr',search_only=kind!='unit',model_profile_sha256=sha(__import__('kpack_builder.core',fromlist=['canonical']).canonical(profile))))
        vectors.append(vector)
    for i,(u,c) in enumerate(zip(units,cards,strict=True)):
        append(u,'unit',u['id'],embedding_text(u,'L1'),old[i])
        append(u,'summary',c['id'],document_input('Code du travail',f"Article {u['article']}",u['breadcrumb'],c['summary_fr']))
        for q in c['questions']:append(u,'question',q['id'],q['text'])
        if (i+1)%100==0:print('Indexed cards',i+1,'rows',len(rows),'encoder calls',calls,flush=True)
    ids=[r['id'] for r in rows]
    if len(set(ids))!=len(ids):raise CorpusError('DUPLICATE_SEARCH_VECTOR_ID')
    array=np.asarray(vectors,dtype='<f4');np.save(out/'vectors.npy',array,allow_pickle=False)
    (out/'search.kdx').write_bytes(make_kdx(array,profile,ids))
    mapping_hash=inspect_kdx(out/'search.kdx',profile,len(rows));verify_mapping(mapping_hash,ids)
    write_jsonl(p/'extracted/search_vector_rows.jsonl',rows)
    write_json(p/'reports/search-vectors.json',dict(status='PASS_ACTUAL_PINNED_ENCODER_AND_KDX_MAPPING',rows=len(rows),canonical_unit_rows=len(units),
        summary_rows=len(cards),question_rows=sum(len(c['questions']) for c in cards),new_encoder_calls=calls,identical_input_cache_reuses=len(rows)-len(units)-calls,
        vector_bytes=(out/'search.kdx').stat().st_size,sha256=sha_file(out/'search.kdx'),max_granite_tokens=max(r['granite_tokens'] for r in rows),
        seconds=time.perf_counter()-start,native_completions=0,source_language='fr',arabic_source_corpus_used=False,
        limitations=['Extra vectors are search aids,not new evidence','Generic question templates can add noise','Canonical-article dedup required before fusion/metrics',
        'No query-time model or reranker added','Cache reuses exact input+same verified encoder;no semantic approximation']))
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--run',type=Path,required=True)
    a=p.parse_args();print('Search vectors:',len(build(a.workspace,a.run)))


if __name__=='__main__':main()
