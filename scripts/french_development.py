"""Nine-article local development fixture, preserving the owner's source files.

This is not the owner's final pack builder or a legal consolidation service.
No download, corpus expansion, translation or invented semantic annotation.
"""
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import numpy as np
from nacl.signing import SigningKey
from kpack_builder.core import canonical,key_id,make_kdx,sha
from product.packrag.config import embedding_profile,file_sha
from product.packrag.embedding import document_input
from product.packrag.normalization import normalize
from scripts.m5_synthetic_pack import write_v11_fixture

ARTICLES=(13,14,143,152,161,184,205,231,232)


def collect(source,output):
    """Snapshot only selected original files; verify before and after collection."""
    sums=json.loads((source/'SHA256SUMS.json').read_text(encoding='utf-8-sig'))
    metadata=json.loads((source/'articles.json').read_text(encoding='utf-8-sig'))
    by_number={row['number']:row for row in metadata}
    if len(by_number)!=len(metadata):raise ValueError('DUPLICATE_ARTICLE_NUMBER')
    rows=[];protected={}
    for number in ARTICLES:
        name=f'articles/article_{number:03d}.txt';path=source/name
        digest=file_sha(path)
        if sums.get(name)!=digest:raise ValueError('SOURCE_CHECKSUM_MISMATCH:'+name)
        raw=path.read_bytes();text=raw.decode('utf8');row=by_number[number]
        # Windows article files use CRLF while the JSON body uses LF. Compare
        # that transport convention only; retain original bytes for evidence.
        if text.replace('\r\n','\n')!=f'ARTICLE {number}\n\n'+row['text']+'\n':raise ValueError('ARTICLE_FILE_METADATA_MISMATCH:'+name)
        if sha(row['text'].encode('utf8'))!=row['text_sha256']:raise ValueError('ARTICLE_BODY_HASH_MISMATCH')
        protected[name]=digest
        rows.append(dict(number=number,id=f'fr-article-{number}',text=text,file_sha256=digest,
            body_sha256=row['text_sha256'],primary_source=row['primary_source'],
            comparison_pages=row['adala_comparison_pages'],status=row['status']))
    output.mkdir(parents=True,exist_ok=False)
    for name,digest in protected.items():
        target=output/'inputs'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,target)
        if file_sha(target)!=digest or file_sha(source/name)!=digest:raise ValueError('SOURCE_CHANGED_DURING_CAPTURE')
    for name in ('LIRE_MOI.txt','sources/reference.json'):
        target=output/'inputs'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,target)
        protected[name]=file_sha(source/name)
    manifest=dict(scope='LOCAL_DEVELOPMENT_NINE_ARTICLES_NOT_OWNER_FINAL_PACK',source_root=str(source),
        hashes=protected,metadata_file_sha256=file_sha(source/'articles.json'),
        checksum_manifest_sha256=file_sha(source/'SHA256SUMS.json'),rows=rows,
        edition='2011-10-26 reference consolidation, owner extraction 2026-10-26; not certified current law',
        legal_review='OWNER_EXTRACTION_METADATA_PLUS_ASSISTANT_DEVELOPMENT_CHECK_NOT_INDEPENDENT',
        caveat='French article231 uses moins de dix-huit ans; do not import earlier Arabic age expectations')
    (output/'source-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return manifest


def build(output,manifest,encoder):
    """Whole original articles, exact snapshots, real pinned Granite embeddings."""
    directory=output/'pack';directory.mkdir(parents=True,exist_ok=False)
    dbpath=directory/'knowledge.sqlite';vectors=[];ids=[];payloads={};representations=[]
    root=Path(__file__).resolve().parents[1]
    with closing(sqlite3.connect(dbpath)) as db,db:
        db.executescript((root/'kpack_builder/schema.sql').read_text(encoding='utf8'))
        for index,row in enumerate(manifest['rows']):
            text=row['text'];number=row['number'];identifier=row['id'];title='Code du travail, article '+str(number)
            snapshot=f'sources/article_{number:03d}.txt';raw=(output/'inputs/articles'/f'article_{number:03d}.txt').read_bytes()
            if sha(raw)!=row['file_sha256'] or raw.decode('utf8')!=text:raise ValueError('CAPTURE_CHANGED')
            payloads[snapshot]=raw;source='fr-source-'+str(number);ids.append(identifier)
            db.execute('INSERT INTO sources(source_id,title,publisher,retrieved_at,language,jurisdiction,canonical_uri,document_version,sha256_original,license,redistribution_allowed,source_type,snapshot_path,legal_status,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (source,title,'Owner-supplied Ma Loi extraction; Adala comparison recorded','2026-10-26','fr','MA',
                 row['primary_source'],manifest['edition'],row['file_sha256'],'Local development only; redistribution permission not asserted',
                 0,'legal-text-extraction',snapshot,'historical','Not an official consolidation or independent legal certification'))
            db.execute('INSERT INTO chunks(chunk_id,source_id,title,section,article,locator,canonical_text,search_text,text_sha256,page_start,page_end,character_start,character_end,dense_row) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (identifier,source,title,'Article '+str(number),str(number),'Article '+str(number),text,text,row['file_sha256'],
                 row['comparison_pages'][0],row['comparison_pages'][1],0,len(text),index))
            for alias in ('article '+str(number),'art. '+str(number)):
                db.execute('INSERT INTO aliases VALUES(?,?,?,?,?)',(alias,normalize(alias),'chunk',identifier,'article-reference'))
            encoded=document_input(title,'Article '+str(number),'',text)
            count=len(encoder.tokenizer.encode(encoded,add_special_tokens=True).ids)
            if count>embedding_profile()['max_input_length']:raise ValueError('COMPLETE_ARTICLE_EXCEEDS_EMBEDDING_CAP')
            vectors.append(encoder.encode(encoded));representations.append(dict(id=identifier,embedding_tokens=count,
                complete=True,source_sha256=row['file_sha256'],canonical_sha256=sha(text.encode('utf8'))))
        db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    profile=embedding_profile();signer=SigningKey.generate();public=bytes(signer.verify_key)
    pack_manifest=dict(schema_version='1.1',pack_id='org.packrag.development.french-law-small',name='DEVELOPMENT ONLY French nine-article fixture',
        version='0.1.0',release_timestamp='2026-10-27T00:00:00Z',publisher=dict(name='EPHEMERAL TEST SIGNER, NOT LEGAL PUBLISHER',key_id=key_id(public)),
        languages=['fr'],jurisdictions=['MA'],domain='law',freshness=dict(update_check_after='2027-01-01',stale_behavior='warn-and-continue'),
        embedding_profile=profile,compatible_retrieval_profile='mobile-v1',generator_compatibility=dict(core_api='1.1',preferred_generator_language='fr',neural_cache_required=False),
        counts=dict(sources=9,chunks=9,relations=0),calibration=dict(status='UNCALIBRATED',dataset_sha256=None,method='candidate-relevance-v1.3',
            min_agreed_dense_cosine=None,min_dense_only_cosine=None,precision=None,recall=None),
        build=dict(builder_version='french-development-fixture-1',normalizer_version='unicode15-mobile-v1',chunker_version='complete-owner-article-file-v1',
            source_manifest_sha256=sha(canonical(manifest))),files=[])
    payloads.update({'knowledge.sqlite':dbpath.read_bytes(),'dense.kdx':make_kdx(np.asarray(vectors,dtype=np.float32),profile,ids),
        'sources/source-manifest.json':canonical(manifest)})
    path=directory/'development-only.kpack';write_v11_fixture(path,pack_manifest,payloads,signer)
    (directory/'public-key.raw').write_bytes(public)
    (directory/'representations.json').write_text(json.dumps(representations,indent=2)+'\n',encoding='utf8')
    return path,public
