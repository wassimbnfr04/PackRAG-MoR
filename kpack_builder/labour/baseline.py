"""Early signed legacy-compatible full-corpus walking baseline, no generation."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import time
import numpy as np
from nacl.signing import SigningKey

from kpack_builder.core import canonical,key_id,make_kdx,sha
from product.packrag.config import embedding_profile
from product.packrag.embedding import GraniteEncoder,document_input
from product.packrag.normalization import normalize
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query,retrieve_pack
from scripts.m5_synthetic_pack import write_v11_fixture
from .common import CorpusError,read_jsonl,sha_file,write_json,write_jsonl
from .units import validate_units

ROOT=Path(__file__).resolve().parents[2]


def embedding_text(unit,layer):
    if layer not in ('L0','L1'):raise CorpusError('UNKNOWN_BASELINE_LAYER')
    return document_input('Code du travail',f"Article {unit['article']}",
        unit['breadcrumb'] if layer=='L1' else '',unit['canonical_text'])


def build_pack(workspace,directory,units,encoder,layer):
    directory=Path(directory);directory.mkdir(exist_ok=False,parents=True)
    # Public interoperability seed,already published as a TEST vector. Never read
    # publisher custody/private keys and never describe these packs as a release.
    signer=SigningKey((ROOT/'tests/signature_vector/test_private_key').read_bytes())
    articles={r['article']:r for r in read_jsonl(Path(workspace)/'extracted/articles_fr.jsonl')}
    validate_units(units,list(articles.values()))
    vectors=[];ids=[];mapping=[];sources=set();profile=embedding_profile();db_path=directory/'knowledge.sqlite'
    with closing(sqlite3.connect(db_path)) as db,db:
        db.executescript((ROOT/'kpack_builder/schema.sql').read_text(encoding='utf8'))
        for i,u in enumerate(units):
            a=articles[u['article']];sid=a['id'];cid=sha(u['id'].encode())[:24]
            if sid not in sources:
                db.execute('INSERT INTO sources(source_id,title,publisher,canonical_uri,retrieved_at,language,document_version,sha256_original,license,redistribution_allowed,source_type,legal_status,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (sid,f"Code du travail — Article {u['article']}",'Owner-collected Ma Loi / Adala reference',a['source_record'].get('primary_source'),
                    '2026-10-26','fr','2011-10-26 comparison edition',a['text_sha256'],'Redistribution permission NOT attested',0,'statute','historical',
                    'DEVELOPMENT ONLY. Preserved collection divergences;not legal currency certification.'))
                sources.add(sid)
            search=(u['breadcrumb']+'\n' if layer=='L1' else '')+u['canonical_text'];section=f"Article {u['article']}"
            db.execute('INSERT INTO chunks(chunk_id,source_id,parent_section_id,title,section,article,locator,canonical_text,search_text,text_sha256,page_start,page_end,character_start,character_end,dense_row) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (cid,sid,u['article_id'] if u['parts']>1 else None,'Code du travail',section,str(u['article']),u['id'],
                u['canonical_text'],search,u['text_sha256'],u['source_page_start'],u['source_page_end'],u['source_start'],u['source_end'],i))
            for alias in (f"article {u['article']}",f"article{u['article']}",f"المادة {u['article']}"):
                db.execute('INSERT OR IGNORE INTO aliases VALUES(?,?,?,?,?)',(alias,normalize(alias),'source',sid,'article-id'))
            encoded=embedding_text(u,layer);vectors.append(encoder.encode(encoded));ids.append(cid)
            mapping.append(dict(row=i,chunk_id=cid,unit_id=u['id'],article=u['article'],embedding_input=encoded,sha256=sha(encoded.encode())))
            if (i+1)%100==0:print(layer,'embedded',i+1,flush=True)
        db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    manifest=dict(schema_version='1.1',pack_id='org.packrag.dev.labour.'+layer.lower(),name='DEVELOPMENT Labour Code '+layer,
        version='0.1.0',release_timestamp='2026-10-29T00:00:00Z',publisher=dict(name='PUBLIC TEST KEY — NOT RELEASE',key_id=key_id(bytes(signer.verify_key))),
        languages=['fr'],jurisdictions=[],domain='labour-law-development',freshness=dict(update_check_after='2026-10-30',stale_behavior='warn-and-continue'),
        embedding_profile=profile,compatible_retrieval_profile='mobile-v1',
        generator_compatibility=dict(core_api='1.1',preferred_generator_language='fr',neural_cache_required=False),
        counts=dict(sources=len(sources),chunks=len(units),relations=0),
        calibration=dict(status='UNCALIBRATED',dataset_sha256=None,method='candidate-relevance-v1.3',min_agreed_dense_cosine=None,min_dense_only_cosine=None,precision=None,recall=None),
        build=dict(builder_version='labour-pack-early-1',normalizer_version='1.0.0',chunker_version='article-spans-1',source_manifest_sha256=sha_file(Path(workspace)/'extracted/articles_fr.jsonl')),files=[])
    array=np.asarray(vectors,dtype='<f4');np.save(directory/'vectors.npy',array,allow_pickle=False)
    write_jsonl(directory/'vector-inputs.jsonl',mapping)
    path=directory/'labour-development.kpack'
    write_v11_fixture(path,manifest,{'knowledge.sqlite':db_path.read_bytes(),'dense.kdx':make_kdx(array,profile,ids)},signer)
    (directory/'public-key.raw').write_bytes(bytes(signer.verify_key))
    write_json(directory/'build.json',dict(layer=layer,pack_sha256=sha_file(path),pack_bytes=path.stat().st_size,units=len(units),sources=len(sources),
        canonical_inputs_unchanged=True,model_profile=profile,development_test_key=True,release_ready=False))
    return path,bytes(signer.verify_key)


def unique_articles(items):
    result=[]
    for value in items:
        if value not in result:result.append(value)
    return result


def fuse_article_ranks(sparse,dense,exact=(),k=60):
    # Collapse physical/question hits before giving each article ONE vote per
    # channel. Repeated sibling chunks must not inflate article relevance.
    sparse=unique_articles(sparse);dense=unique_articles(dense);exact=set(exact)
    scores={n:sum(1/(k+ranks.index(n)+1) for ranks in (sparse,dense) if n in ranks) for n in set(sparse)|set(dense)|exact}
    return sorted(scores,key=lambda n:(n not in exact,-scores[n],n))


def ranked(pack,question,vector):
    from product.packrag.query_unicode import word_terms
    terms=word_terms(normalize(question));sparse=[]
    if terms:
        expression=' OR '.join('"'+t+'"' for t in terms)
        sparse=[int(r[0]) for r in pack.db.execute('SELECT c.article FROM chunks_fts JOIN chunks c ON c.rowid=chunks_fts.rowid WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts),c.chunk_id',(expression,))]
    scores=[(float(np.dot(pack.vectors[u['dense_row']],vector)),int(u['article']),u['chunk_id']) for u in pack.chunks]
    dense=[n for _,n,_ in sorted(scores,key=lambda x:(-x[0],x[2]))]
    # Exact aliases obey the existing product matcher,not a corpus-specific query
    # interpretation. Natural questions receive no fabricated article label.
    from product.packrag.retrieval import exact_ids
    exact,_=exact_ids(pack,Query(question,'2011-10-26'),set(pack.by_id))
    return fuse_article_ranks(unique_articles(sparse)[:24],unique_articles(dense)[:24],
        [int(pack.by_id[c]['article']) for c in exact])


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--build-id',default='early-0002')
    a=p.parse_args();a.run.mkdir(exist_ok=False,parents=True);(a.run/'runtime-temp').mkdir();tempfile.tempdir=str((a.run/'runtime-temp').resolve())
    units=read_jsonl(a.workspace/'extracted/units.jsonl');encoder=GraniteEncoder(ROOT.parent/'models/v1.3/granite');results=[]
    # Small real walking smoke first. Full frozen-set measurements come later;
    # smoke results cannot justify tuning the card templates to test questions.
    questions=[('maternity','Quelle est la durée du congé de maternité ?',152),('duration','Quelle est la durée normale du travail non agricole ?',184),
        ('penalty','article 278',278)]
    for layer in ('L0','L1'):
        start=time.perf_counter();path,key=build_pack(a.workspace,a.workspace/'compiled'/a.build_id/layer,units,encoder,layer)
        with VerifiedPack(path,[key],developer_mode=True) as pack:
            if len(pack.chunks)!=len(units):raise CorpusError('LEGACY_PACK_CHUNK_COVERAGE')
            for name,question,required in questions:
                vector=encoder.encode(question);order=ranked(pack,question,vector)
                product,_=retrieve_pack(pack,Query(question,'2011-10-26'),vector)
                results.append(dict(layer=layer,case=name,question=question,required=required,article_rank=order.index(required)+1 if required in order else None,
                    top8=order[:8],product_top8=unique_articles(int(c.chunk['article']) for c in product)[:8],
                    canonical_source_bound=all(sha(c.chunk['canonical_text'].encode())==c.chunk['text_sha256'] for c in product),native_completions=0))
        print(layer,'build+smoke seconds',round(time.perf_counter()-start,2),flush=True)
    write_json(a.run/'smoke.json',dict(status='PASS_SIGNED_LEGACY_LOAD_AND_RETRIEVAL_NOT_QUALITY_GATE',results=results,
        limitation='Smoke proves load/vector/source contracts,not adequate recall,admission or answer quality. Harness ranks article-deduplicated channels;product retains its original physical-unit RRF.'))


if __name__=='__main__':main()
