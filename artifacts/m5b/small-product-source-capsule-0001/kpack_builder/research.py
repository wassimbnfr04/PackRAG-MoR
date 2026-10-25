"""Explicit host schema1.2 development writer; legacy writer unchanged.

Signs data using the existing canonical/Ed25519/KDX transport and runs complete
product validation. Private development keys are ephemeral and never persisted.
Long embedding inputs use exhaustive disjoint windows and normalized mean
vectors; canonical article text remains complete. This is not prefix truncation.
"""
from contextlib import closing
from pathlib import Path
import json
import sqlite3
import stat
import zipfile
import numpy as np
from nacl.signing import SigningKey

from .core import canonical,key_id,make_kdx,sha
from product.packrag.config import embedding_profile
from product.packrag.embedding import document_input
from product.packrag.lang import ar
from product.packrag.normalization import normalize
from product.packrag.retrieval_m5b import RetrievalPolicy,dense_text
from product.packrag.manifest import validate_manifest
from product.packrag.validation import validate_product

ROOT=Path(__file__).resolve().parents[1]


def write_archive(path,manifest,payloads,signer):
    def media(name):
        return 'application/vnd.sqlite3' if name.endswith('.sqlite') else 'application/json' if name.endswith('.json') else 'application/pdf' if name.endswith('.pdf') else 'application/octet-stream'
    manifest['files']=[dict(path=n,sha256=sha(b),bytes=len(b),media_type=media(n),required=True) for n,b in sorted(payloads.items())]
    validate_manifest(manifest,embedding_profile(),True)
    raw=canonical(manifest)
    files=dict(payloads,**{'manifest.json':raw,'manifest.sig':signer.sign(raw).signature})
    with path.open('xb') as target,zipfile.ZipFile(target,'w') as archive:
        for name,body in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16
            archive.writestr(info,body)
    validate_product(path,[bytes(signer.verify_key)],developer_mode=True)


def windows(text,render,tokenizer,maximum=512):
    """Complete character coverage, word boundaries where possible, no clipping."""
    result=[];start=0
    while start<len(text):
        lo,hi=start+1,len(text)
        if len(tokenizer.encode(render(text[start:lo]),add_special_tokens=True).ids)>maximum:
            raise ValueError('EMBEDDING_HEADER_TOO_LONG')
        end=lo
        while lo<=hi:
            middle=(lo+hi)//2
            if len(tokenizer.encode(render(text[start:middle]),add_special_tokens=True).ids)<=maximum:
                end=middle;lo=middle+1
            else:
                hi=middle-1
        if end<len(text):
            boundary=text.rfind(' ',start,end)
            if boundary>start:
                end=boundary+1
        count=len(tokenizer.encode(render(text[start:end]),add_special_tokens=True).ids)
        # BPE length need not be monotonic; the final selected span is checked.
        if count>maximum:
            raise ValueError('EMBEDDING_WINDOW_TOO_LONG')
        result.append(dict(start=start,end=end,tokens=count));start=end
    return result


def build_pack(directory,rows,sources,encoder,*,pack_id,domain='law',normalizer_id='ar-norm-v1',calibration=None,payloads=None):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    policy=RetrievalPolicy(normalizer_id)
    profile=embedding_profile();signer=SigningKey.generate();public=bytes(signer.verify_key)
    dbpath=directory/'knowledge.sqlite';ids=[];vectors=[];representations=[]
    with closing(sqlite3.connect(dbpath)) as db,db:
        db.executescript((ROOT/'kpack_builder/schema.sql').read_text(encoding='utf8'))
        for source in sources:
            fields=tuple(source)
            db.execute('INSERT INTO sources('+','.join(fields)+') VALUES('+','.join('?' for _ in fields)+')',tuple(source[k] for k in fields))
            for alias in source.get('instrument_aliases',[]):
                raise ValueError('Instrument aliases must be supplied separately in row data')
        for index,row in enumerate(rows):
            text=row['text'];identifier=row['id'];ids.append(identifier)
            title=row.get('title','');section=row.get('section','');header=row.get('context_header','')
            render=lambda body:dense_text(document_input(title,section,header,body),policy)
            spans=windows(text,render,encoder.tokenizer,profile['max_input_length'])
            encoded=[encoder.encode(render(text[w['start']:w['end']])) for w in spans]
            weights=np.array([w['end']-w['start'] for w in spans],dtype=np.float32)
            vector=np.average(encoded,axis=0,weights=weights).astype(np.float32)
            norm=np.linalg.norm(vector)
            if not np.isfinite(norm) or norm<=0:
                raise ValueError('INVALID_POOLED_ARTICLE_VECTOR')
            vectors.append(vector/norm)
            representations.append(dict(id=identifier,article=row.get('article'),canonical_sha256=sha(text.encode('utf8')),
                embedding_windows=spans,aggregation='character-weighted-mean-then-L2',canonical_characters=len(text)))
            db.execute('INSERT INTO chunks(chunk_id,source_id,parent_section_id,title,section,article,locator,canonical_text,search_text,text_sha256,page_start,page_end,character_start,character_end,dense_row) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (identifier,row['source_id'],row.get('parent'),title,section,row.get('article'),row['locator'],text,
                 ar.search_text(text,morphology=policy.morphology),sha(text.encode('utf8')),row.get('page_start'),row.get('page_end'),row.get('start'),row.get('end'),index))
            for alias in row.get('instrument_aliases',()):
                db.execute('INSERT OR IGNORE INTO aliases VALUES(?,?,?,?,?)',(alias,normalize(alias),'source',row['source_id'],'instrument'))
        db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    cal=dict(status='UNCALIBRATED',dataset_sha256=None,method='candidate-relevance-m5b-v1',min_agreed_dense_cosine=None,
             min_dense_only_cosine=None,precision=None,recall=None,fit_dataset_sha256=None,validation_dataset_sha256=None,parameters=None,judgements=None)
    if calibration is not None:
        if calibration['status']!='DEVELOPMENT_CALIBRATED':
            raise ValueError('NO_ACCEPTED_DEVELOPMENT_CALIBRATION')
        t=calibration['parameters']['min_dense_cosine']
        cal.update(status='DEVELOPMENT_CALIBRATED',dataset_sha256=calibration['fit_dataset_sha256'],
            min_agreed_dense_cosine=t,min_dense_only_cosine=t,precision=calibration['fit']['precision'],recall=calibration['fit']['recall'],
            fit_dataset_sha256=calibration['fit_dataset_sha256'],validation_dataset_sha256=calibration['validation_dataset_sha256'],
            parameters=calibration['parameters'],judgements='DEVELOPMENT_NOT_INDEPENDENT')
    manifest=dict(schema_version='1.2',pack_id=pack_id,name='DEVELOPMENT ONLY '+pack_id,version='0.1.0',release_timestamp='2026-10-25T00:00:00Z',
        publisher=dict(name='PackRAG ephemeral development signer, not source publisher',key_id=key_id(public)),languages=['ar'],jurisdictions=['MA'],domain=domain,
        freshness=dict(update_check_after='2027-01-01',stale_behavior='warn-and-continue'),embedding_profile=profile,compatible_retrieval_profile='m5b-ar-v1',
        retrieval=dict(language='ar',normalizer_id=normalizer_id,instrument_scope='source-original-sha256'),
        generator_compatibility=dict(core_api='1.2-host-research',preferred_generator_language='ar',neural_cache_required=False),counts=dict(sources=len(sources),chunks=len(rows),relations=0),calibration=cal,
        build=dict(builder_version='m5b-research-1',normalizer_version=normalizer_id,chunker_version='explicit-source-offsets-v1',source_manifest_sha256=sha(canonical(rows))),files=[])
    data=dict(payloads or {})
    data.update({'knowledge.sqlite':dbpath.read_bytes(),'dense.kdx':make_kdx(np.asarray(vectors,dtype=np.float32),profile,ids),
                 'sources/representations.json':canonical(representations)})
    if calibration is not None:
        data['sources/calibration-report.json']=canonical(calibration)
    path=directory/'development.kpack';write_archive(path,manifest,data,signer)
    (directory/'public-key.raw').write_bytes(public)
    (directory/'representations.json').write_bytes(canonical(representations))
    return path,public,representations
