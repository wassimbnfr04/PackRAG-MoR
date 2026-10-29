"""Strict isolated schema1.3development transport + unchanged1.1projection.

The product reader remains strict and rejects1.3. Never enable this experimental
reader by accepting arbitrary extra SQLite tables in the old product validator.
"""
import argparse
from contextlib import closing,contextmanager
import copy
import json
from pathlib import Path
import shutil
import sqlite3
import stat
import tempfile
import zipfile
import numpy as np
from nacl.signing import SigningKey
from kpack_builder.core import PackError,canonical,make_kdx,sha,bounded_read,MAX_MANIFEST
from .archive_v13 import audit_archive
from product.packrag.config import embedding_profile
from product.packrag.database import TABLES,normalized_sql,validate_database
from product.packrag.kdx import inspect_kdx,verify_mapping
from product.packrag.manifest import validate_manifest
from product.packrag.validation import verify_raw_manifest,validate_product
from scripts.m5_synthetic_pack import write_v11_fixture
from .common import CorpusError,article_id,read_jsonl,sha_file,write_json
from .units import validate_units
from .cards import validate_cards
from .relations import validate_relations
from .lexicon import validate_entries
from .topics import validate_topics
from .rules import validate_rules
from .baseline import embedding_text

ROOT=Path(__file__).resolve().parents[2]
EXTRA=('instruments','editions','hierarchy_nodes','unit_versions','units','search_cards','search_vectors','typed_relations','lexicon','topics','topic_members','rule_cards')
LAYERS=('L0','L1','L2','L3','L4')
EDITION='MA-65-99:fr:2011-10-26'


def schema_sql():return (ROOT/'kpack_builder/schema.sql').read_text(encoding='utf8')+'\n'+Path(__file__).with_name('enriched.sql').read_text(encoding='utf8')


def require(ok,message):
    if not ok:raise CorpusError(message)


def json_payload(value):return canonical(value).decode('utf8')


def parse_payload(raw):
    from product.packrag.json_bounds import bounded_structure
    require(type(raw) is str and len(raw.encode())<=1024*1024,'RICH_RECORD_BOUNDS')
    bounded_structure(raw.encode())
    value=json.loads(raw)
    require(canonical(value).decode()==raw,'NONCANONICAL_RICH_PAYLOAD')
    return value


def legacy_manifest(manifest):
    result=copy.deepcopy(manifest);result.pop('layered',None);result['schema_version']='1.1'
    result['files']=[f for f in result['files'] if f['path']!='search.kdx']
    return result


def validate_rich_manifest(manifest):
    require(manifest.get('schema_version')=='1.3','RICH_SCHEMA_VERSION')
    rich=manifest.get('layered');fields={'layer','schema_sha256','counts','source_language','development_only','owner_verified','search_index'}
    require(type(rich) is dict and set(rich)==fields,'RICH_MANIFEST_FIELDS')
    require(rich['layer'] in LAYERS and rich['source_language']=='fr' and rich['development_only'] is True and rich['owner_verified'] is False,'RICH_SCOPE')
    require(rich['schema_sha256']==sha(schema_sql().encode()),'RICH_SCHEMA_PIN')
    require(type(rich['counts']) is dict and set(rich['counts'])==set(EXTRA) and all(type(v) is int and 0<=v<=100000 for v in rich['counts'].values()),'RICH_COUNTS')
    require(rich['search_index']=='search.kdx','RICH_SEARCH_INDEX_PATH')
    require({f['path'] for f in manifest['files']}=={'knowledge.sqlite','dense.kdx','search.kdx'} and len(manifest['files'])==3,'RICH_PAYLOAD_SET')
    extra=next(f for f in manifest['files'] if f['path']=='search.kdx')
    import re
    require(set(extra)=={'path','sha256','bytes','media_type','required'} and type(extra['bytes']) is int and 84<=extra['bytes']<=256*1024*1024 and
        type(extra['sha256']) is str and re.fullmatch('[0-9a-f]{64}',extra['sha256']) and extra['required'] is True and extra['media_type']=='application/octet-stream','RICH_SEARCH_FILE_METADATA')
    validate_manifest(legacy_manifest(manifest),embedding_profile(),True)


def project_database(source,destination):
    """Copy only the old tables into an exact old schema;never loosen its reader."""
    with closing(sqlite3.connect(source)) as src,closing(sqlite3.connect(destination)) as dst,dst:
        dst.executescript((ROOT/'kpack_builder/schema.sql').read_text(encoding='utf8'))
        for table in TABLES:
            names=[r[1] for r in src.execute('PRAGMA table_info('+table+')')]
            values=src.execute('SELECT '+','.join(names)+' FROM '+table).fetchall()
            dst.executemany('INSERT INTO '+table+'('+','.join(names)+') VALUES('+','.join('?' for _ in names)+')',values)
        dst.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")


def validate_rich_database(original,manifest):
    before=sha_file(original)
    with tempfile.TemporaryDirectory(prefix='labour-rich-db-') as tmp:
        tmp=Path(tmp);candidate=tmp/'copy.sqlite';shutil.copyfile(original,candidate)
        with closing(sqlite3.connect(candidate)) as db,closing(sqlite3.connect(':memory:')) as expected:
            db.execute('PRAGMA trusted_schema=OFF');expected.executescript(schema_sql())
            require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'RICH_DB_INTEGRITY')
            require(not db.execute('PRAGMA foreign_key_check').fetchall(),'RICH_DB_FOREIGN_KEYS')
            objects=lambda conn:conn.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
            actual=objects(db);want=objects(expected)
            require([(a,b) for a,b,_ in actual]==[(a,b) for a,b,_ in want],'RICH_DB_OBJECTS')
            for (kind,name,sql),(_,_,wanted) in zip(actual,want,strict=True):
                require(normalized_sql(sql)==normalized_sql(wanted),'RICH_DB_SQL:'+name)
                if kind=='table':
                    columns=expected.execute('PRAGMA table_info('+name+')').fetchall()
                    require(db.execute('PRAGMA table_info('+name+')').fetchall()==columns,'RICH_DB_COLUMNS')
                    for types in db.execute('SELECT '+','.join('typeof('+c[1]+')' for c in columns)+' FROM '+name):
                        for column,value in zip(columns,types,strict=True):
                            require(value=='null' or value in {'TEXT':('text',),'INTEGER':('integer',),'REAL':('real','integer'),'BLOB':('blob',),'':('text','integer','real','blob')}[column[2]],'RICH_DB_STORAGE')
            db.execute("INSERT INTO chunks_fts(chunks_fts,rank) VALUES('integrity-check',1)")
            for t in EXTRA:require(db.execute('SELECT count(*) FROM '+t).fetchone()[0]==manifest['layered']['counts'][t],'RICH_TABLE_COUNT:'+t)
            records={t:[parse_payload(r[0]) for r in db.execute('SELECT payload FROM '+t+' ORDER BY '+('vector_row' if t=='search_vectors' else 'id'))] for t in EXTRA if t!='topic_members'}
            articles=records['unit_versions'];units=records['units'];validate_units(units,articles)
            require(len(articles)==589 and len(units)==600 and all(a['language']=='fr' for a in articles),'RICH_FRENCH_COVERAGE')
            # Explicit columns must bind the exact canonical JSON record,not merely
            # coexist with a valid unrelated payload under another key.
            for table in EXTRA:
                if table=='topic_members':continue
                columns=[r[1] for r in db.execute('PRAGMA table_info('+table+')')]
                for values in db.execute('SELECT * FROM '+table):
                    row=dict(zip(columns,values,strict=True));payload=parse_payload(row['payload'])
                    require(row.get('id',row.get('vector_id'))==payload['id'],'RICH_COLUMN_PAYLOAD_ID')
            by_unit={u['id']:u for u in units};by_article={a['id']:a for a in articles}
            require([a['article'] for a in sorted(articles,key=lambda x:x['article'])]==list(range(1,590)),'RICH_ARTICLE_NUMBERING')
            for aid,edition,number in db.execute('SELECT id,edition_id,article FROM unit_versions'):
                require(edition==EDITION and number==by_article[aid]['article'] and aid==article_id(number),'RICH_ARTICLE_COLUMNS')
            require(db.execute('SELECT id,instrument_id,language FROM editions').fetchall()==[(EDITION,'MA-65-99','fr')],'RICH_EDITION_COLUMNS')
            hier={h['id']:h for h in records['hierarchy_nodes']}
            for hid,parent,edition in db.execute('SELECT id,parent_id,edition_id FROM hierarchy_nodes'):
                h=hier[hid];require(parent==h['parent_id'] and edition==EDITION,'RICH_HIERARCHY_COLUMNS')
            for u in units:
                require(u['hierarchy_path'] and all(h in hier and hier[h]['first_article']<=u['article']<=hier[h]['last_article'] for h in u['hierarchy_path']),'RICH_HIERARCHY_PATH')
            for uid,aid,cid in db.execute('SELECT id,article_id,chunk_id FROM units'):
                u=by_unit[uid];require(aid==u['article_id'] and cid==sha(uid.encode())[:24],'RICH_UNIT_MAPPING')
                chunk=db.execute('SELECT canonical_text,text_sha256,character_start,character_end FROM chunks WHERE chunk_id=?',(cid,)).fetchone()
                require(chunk==(u['canonical_text'],u['text_sha256'],u['source_start'],u['source_end']),'RICH_CANONICAL_PARITY')
            level=LAYERS.index(manifest['layered']['layer'])
            if level>=2:validate_cards(records['search_cards'],units)
            else:require(not records['search_cards'],'UNDECLARED_CARD_LAYER')
            card_ids={c['id']:c for c in records['search_cards']}
            for cid,uid in db.execute('SELECT id,unit_id FROM search_cards'):require(card_ids[cid]['unit_id']==uid,'RICH_CARD_COLUMNS')
            if level>=3:validate_entries(records['lexicon'],articles)
            else:require(not records['lexicon'],'UNDECLARED_LEXICON_LAYER')
            if level>=4:
                validate_relations(records['typed_relations'],articles);validate_topics(records['topics'],articles);validate_rules(records['rule_cards'],articles)
                rels={r['id']:r for r in records['typed_relations']}
                for rid,source,target in db.execute('SELECT id,from_article_id,target_article_id FROM typed_relations'):
                    r=rels[rid];require(source==r['from_id'] and target==(article_id(r['to_article']) if r['target_kind']=='same_instrument_article' else None),'RICH_RELATION_COLUMNS')
                for t in records['topics']:
                    want_members={(article_id(n),role) for role in ('core','related') for n in t[role+'_articles']}
                    got=set(db.execute('SELECT article_id,role FROM topic_members WHERE topic_id=?',(t['id'],)))
                    require(got==want_members,'TOPIC_MEMBER_PAYLOAD_BINDING')
                rules={r['id']:r for r in records['rule_cards']}
                for rid,aid in db.execute('SELECT id,article_id FROM rule_cards'):require(rules[rid]['source_id']==aid,'RICH_RULE_COLUMNS')
            else:require(not any(records[t] for t in ('typed_relations','topics','rule_cards')),'UNDECLARED_RELATION_TOPIC_LAYER')
            vectors=records['search_vectors'];require([r['row'] for r in vectors]==list(range(len(vectors))),'RICH_VECTOR_ROWS')
            cards_by_unit={c['unit_id']:c for c in records['search_cards']}
            for row in vectors:
                u=by_unit.get(row['unit_id']);require(u is not None and row['article']==u['article'] and row['source_text_sha256']==u['text_sha256'],'RICH_VECTOR_SOURCE')
                require(row['input_sha256']==sha(row['input_text'].encode()) and type(row['granite_tokens']) is int and 1<=row['granite_tokens']<=512,'RICH_VECTOR_INPUT')
                if row['kind']=='unit':require(row['input_text']==embedding_text(u,'L0' if level==0 else 'L1'),'RICH_UNIT_EMBEDDING_INPUT')
                elif row['kind']=='question':
                    card=cards_by_unit.get(u['id']);q=next((q for q in card['questions'] if q['id']==row['origin_id']),None) if card else None
                    require(q is not None and row['input_text']==q['text'],'RICH_QUESTION_VECTOR_BINDING')
                elif row['kind']=='summary':
                    from product.packrag.embedding import document_input
                    card=cards_by_unit.get(u['id'])
                    require(card is not None and row['origin_id']==card['id'] and row['input_text']==document_input('Code du travail',f"Article {u['article']}",u['breadcrumb'],card['summary_fr']),'RICH_SUMMARY_VECTOR_BINDING')
                else:raise CorpusError('UNKNOWN_SEARCH_VECTOR_KIND')
            vector_columns=db.execute('SELECT vector_row,vector_id,unit_id,kind FROM search_vectors ORDER BY vector_row').fetchall()
            require(vector_columns==[(r['row'],r['id'],r['unit_id'],r['kind']) for r in vectors],'RICH_VECTOR_COLUMN_BINDING')
            mapping=[r[0] for r in db.execute('SELECT chunk_id FROM chunks ORDER BY dense_row')]
        projection=tmp/'legacy.sqlite';project_database(original,projection)
        require(validate_database(projection,legacy_manifest(manifest),developer_mode=True)==mapping,'LEGACY_PROJECTION_MAPPING')
        require(sha_file(original)==before,'RICH_SIGNED_DB_MUTATED')
        return mapping,[r['id'] for r in vectors]


def authenticate_extract(path,pinned,stage):
    transport=audit_archive(path)
    with zipfile.ZipFile(path) as z:
        require([(i.filename,i.CRC,i.compress_size,i.file_size,i.header_offset) for i in z.infolist()]==[(r['name'],r['crc'],r['compressed'],r['size'],r['local']) for r in transport],'RICH_ZIP_INTERPRETATION')
        raw=bounded_read(z,'manifest.json',MAX_MANIFEST);manifest=verify_raw_manifest(raw,bounded_read(z,'manifest.sig',64),pinned)
        validate_rich_manifest(manifest)
        require(set(z.namelist())=={'manifest.json','manifest.sig'}|{f['path'] for f in manifest['files']},'RICH_ZIP_FILES')
        for f in manifest['files']:
            data=bounded_read(z,f['path'],f['bytes']);require(len(data)==f['bytes'] and sha(data)==f['sha256'],'RICH_PAYLOAD_HASH')
            target=stage/f['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    ids,search_ids=validate_rich_database(stage/'knowledge.sqlite',manifest)
    profile=embedding_profile();verify_mapping(inspect_kdx(stage/'dense.kdx',profile,len(ids)),ids)
    verify_mapping(inspect_kdx(stage/'search.kdx',profile,len(search_ids)),search_ids)
    # Canonical search-unit rows are exactly the authenticated primary vectors.
    primary=np.memmap(stage/'dense.kdx',dtype='<f4',mode='r',offset=84,shape=(len(ids),384))
    search=np.memmap(stage/'search.kdx',dtype='<f4',mode='r',offset=84,shape=(len(search_ids),384))
    with closing(sqlite3.connect(stage/'knowledge.sqlite')) as db:
        for row,dense_row in db.execute("SELECT v.vector_row,c.dense_row FROM search_vectors v JOIN units u ON u.id=v.unit_id JOIN chunks c ON c.chunk_id=u.chunk_id WHERE v.kind='unit'"):
            require(np.array_equal(search[row],primary[dense_row]),'RICH_CANONICAL_VECTOR_PARITY')
    primary._mmap.close();search._mmap.close()
    return manifest


@contextmanager
def open_rich(path,pinned):
    with tempfile.TemporaryDirectory(prefix='labour-rich-verified-') as tmp:
        stage=Path(tmp);snapshot=stage/'transport.kpack'
        with Path(path).open('rb') as source,snapshot.open('xb') as dest:
            total=0
            while data:=source.read(1024*1024):
                total+=len(data);require(total<=513*1024*1024,'RICH_TRANSPORT_BOUND');dest.write(data)
        manifest=authenticate_extract(snapshot,pinned,stage)
        db=sqlite3.connect((stage/'knowledge.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True);db.row_factory=sqlite3.Row
        db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
        primary=np.memmap(stage/'dense.kdx',dtype='<f4',mode='r',offset=84,shape=(manifest['counts']['chunks'],384))
        search=np.memmap(stage/'search.kdx',dtype='<f4',mode='r',offset=84,shape=(manifest['layered']['counts']['search_vectors'],384))
        try:yield dict(manifest=manifest,db=db,primary=primary,search=search)
        finally:db.close();primary._mmap.close();search._mmap.close()


def validate_rich(path,pinned):
    with open_rich(path,pinned) as view:return dict(status='PASS',manifest=view['manifest'],sha256=sha_file(path),bytes=Path(path).stat().st_size)


def write_signed(path,manifest,payloads,signer):
    manifest['files']=[dict(path=n,sha256=sha(data),bytes=len(data),media_type='application/vnd.sqlite3' if n.endswith('.sqlite') else 'application/octet-stream',required=True) for n,data in sorted(payloads.items())]
    raw=canonical(manifest);files=dict(payloads,**{'manifest.json':raw,'manifest.sig':signer.sign(raw).signature})
    with Path(path).open('xb') as f,zipfile.ZipFile(f,'w') as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(info,data)


def build_layer(workspace,out,layer):
    p=Path(workspace);out=Path(out);out.mkdir(exist_ok=False,parents=True);level=LAYERS.index(layer);base=p/f'compiled/early-0002/{"L0" if level==0 else "L1"}'
    signer=SigningKey((ROOT/'tests/signature_vector/test_private_key').read_bytes());key=bytes(signer.verify_key)
    audit=validate_product(base/'labour-development.kpack',[key],developer_mode=True)
    with zipfile.ZipFile(base/'labour-development.kpack') as z:db_bytes=z.read('knowledge.sqlite');dense=z.read('dense.kdx')
    legacy=out/'knowledge-compat.sqlite';legacy.write_bytes(db_bytes)
    units=read_jsonl(p/'extracted/units.jsonl');cards=read_jsonl(p/'extracted/search_cards.jsonl');card_by_unit={c['unit_id']:c for c in cards}
    if level>=2:
        with closing(sqlite3.connect(legacy)) as db,db:
            for u in units:db.execute('UPDATE chunks SET search_text=? WHERE chunk_id=?',(card_by_unit[u['id']]['search_text'],sha(u['id'].encode())[:24]))
            db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    manifest=copy.deepcopy(audit['manifest']);manifest.update(pack_id='org.packrag.dev.labour.'+layer.lower(),name='DEVELOPMENT French-source Labour '+layer)
    manifest['build']['builder_version']='labour-enriched-and-projection-1'
    compat=out/'legacy-compatible.kpack';write_v11_fixture(compat,copy.deepcopy(manifest),{'knowledge.sqlite':legacy.read_bytes(),'dense.kdx':dense},signer)
    db_path=out/'knowledge.sqlite';shutil.copyfile(legacy,db_path)
    articles=read_jsonl(p/'extracted/articles_fr.jsonl');hierarchy=read_jsonl(p/'extracted/hierarchy.jsonl')
    if level>=2:
        vector_rows=read_jsonl(p/'extracted/search_vector_rows.jsonl');search=(p/'compiled/search-0001/search.kdx').read_bytes()
    else:
        inputs=read_jsonl(base/'vector-inputs.jsonl');array=np.frombuffer(dense,dtype='<f4',offset=84).reshape(len(units),384);vector_rows=[]
        for u,i in zip(units,inputs,strict=True):
            vector_rows.append(dict(id='search:'+sha(('unit:'+u['id']).encode())[:24],row=len(vector_rows),unit_id=u['id'],article=u['article'],kind='unit',origin_id=u['id'],
                input_text=i['embedding_input'],input_sha256=i['sha256'],granite_tokens=1,source_text_sha256=u['text_sha256'],source_language='fr',search_only=False))
        # Exact measured lengths,not a fabricated placeholder count.
        import csv
        with (p/'reports/token_lengths.csv').open(encoding='utf8') as f:lengths={r['unit_id']:r for r in csv.DictReader(f)}
        for row in vector_rows:row['granite_tokens']=int(lengths[row['unit_id']]['granite_canonical' if level==0 else 'granite_breadcrumb'])
        search=make_kdx(array,embedding_profile(),[r['id'] for r in vector_rows])
    def insert(db,table,columns,values):db.execute('INSERT INTO '+table+'('+','.join(columns)+') VALUES('+','.join('?' for _ in columns)+')',values)
    with closing(sqlite3.connect(db_path)) as db,db:
        db.executescript(Path(__file__).with_name('enriched.sql').read_text(encoding='utf8'))
        insert(db,'instruments',['id','payload'],['MA-65-99',json_payload(dict(id='MA-65-99',name='Code du travail Maroc',verification_status='extracted_candidate'))])
        insert(db,'editions',['id','instrument_id','language','payload'],[EDITION,'MA-65-99','fr',json_payload(dict(id=EDITION,language='fr',reference_date='2011-10-26',note='Owner collection;preserved MaLoi/Adala divergences;not certified current law.'))])
        for h in hierarchy:insert(db,'hierarchy_nodes',['id','parent_id','edition_id','payload'],[h['id'],h['parent_id'],EDITION,json_payload(h)])
        for a in articles:insert(db,'unit_versions',['id','edition_id','article','payload'],[a['id'],EDITION,a['article'],json_payload(a)])
        for u in units:insert(db,'units',['id','article_id','chunk_id','payload'],[u['id'],u['article_id'],sha(u['id'].encode())[:24],json_payload(u)])
        if level>=2:
            for c in cards:insert(db,'search_cards',['id','unit_id','payload'],[c['id'],c['unit_id'],json_payload(c)])
        for v in vector_rows:insert(db,'search_vectors',['vector_row','vector_id','unit_id','kind','payload'],[v['row'],v['id'],v['unit_id'],v['kind'],json_payload(v)])
        if level>=3:
            for r in read_jsonl(p/'extracted/lexicon.jsonl'):insert(db,'lexicon',['id','payload'],[r['id'],json_payload(r)])
        if level>=4:
            for r in read_jsonl(p/'extracted/relations_candidates.jsonl'):
                if r['language']=='fr':insert(db,'typed_relations',['id','from_article_id','target_article_id','payload'],[r['id'],r['from_id'],article_id(r['to_article']) if r['target_kind']=='same_instrument_article' else None,json_payload(r)])
            for t in read_jsonl(p/'extracted/topics.jsonl'):
                insert(db,'topics',['id','payload'],[t['id'],json_payload(t)])
                for role in ('core','related'):
                    for n in t[role+'_articles']:insert(db,'topic_members',['topic_id','article_id','role'],[t['id'],article_id(n),role])
            for r in read_jsonl(p/'extracted/rule_cards.jsonl'):insert(db,'rule_cards',['id','article_id','payload'],[r['id'],r['source_id'],json_payload(r)])
        counts={t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in EXTRA}
    manifest.update(schema_version='1.3',layered=dict(layer=layer,schema_sha256=sha(schema_sql().encode()),counts=counts,source_language='fr',development_only=True,owner_verified=False,search_index='search.kdx'))
    rich=out/'layered-development.kpack';write_signed(rich,manifest,{'knowledge.sqlite':db_path.read_bytes(),'dense.kdx':dense,'search.kdx':search},signer)
    result=validate_rich(rich,[key]);result.update(layer=layer,compat_sha256=sha_file(compat),compat_bytes=compat.stat().st_size)
    (out/'public-key.raw').write_bytes(key);write_json(out/'build.json',result);return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--layers',nargs='+',default=list(LAYERS),choices=LAYERS)
    a=p.parse_args();a.out.mkdir(exist_ok=False,parents=True);(a.out/'runtime-temp').mkdir();tempfile.tempdir=str((a.out/'runtime-temp').resolve())
    results=[]
    for layer in a.layers:results.append(build_layer(a.workspace,a.out/layer,layer));print(layer,'validated bytes',results[-1]['bytes'],flush=True)
    write_json(a.out/'builds.json',results)


if __name__=='__main__':main()
