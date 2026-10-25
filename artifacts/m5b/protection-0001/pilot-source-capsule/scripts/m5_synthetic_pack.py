"""Small data-only signed synthetic fixtures; never owner release knowledge packs."""
from contextlib import closing
from pathlib import Path
import sqlite3
import stat
import zipfile
import numpy as np
from nacl.signing import SigningKey
from kpack_builder.core import canonical, key_id, make_kdx, sha, write_archive
from product.packrag.config import embedding_profile
from product.packrag.embedding import document_input
from product.packrag.normalization import normalize
from product.packrag.manifest import validate_manifest
from product.packrag.validation import validate_product

ROOT = Path(__file__).resolve().parents[1]


def write_v11_fixture(path, manifest, payloads, signer):
    """Explicit new-schema fixture writer; legacy builder remains v1.0-only.

    Reuses canonical signing/KDX and the identical deterministic ZIP transport,
    then runs the full product signature, manifest, DB and mapping validator.
    """
    manifest['files'] = [dict(path=p, sha256=sha(b), bytes=len(b),
        media_type='application/vnd.sqlite3' if p.endswith('.sqlite') else 'application/octet-stream', required=True)
        for p, b in sorted(payloads.items())]
    validate_manifest(manifest, embedding_profile(), True)
    raw = canonical(manifest)
    files = dict(payloads, **{'manifest.json':raw, 'manifest.sig':signer.sign(raw).signature})
    with path.open('xb') as target, zipfile.ZipFile(target, 'w') as archive:
        for name, data in sorted(files.items()):
            info=zipfile.ZipInfo(name, date_time=(1980,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED
            info.create_system=3; info.external_attr=(stat.S_IFREG | 0o644) << 16
            archive.writestr(info, data)
    validate_product(path, [bytes(signer.verify_key)], developer_mode=True)


def build_pack(directory, rows, encoder, *, language='en', schema='1.1', name='grounded-synthetic'):
    directory.mkdir(parents=True, exist_ok=False)
    signer = SigningKey.generate()  # Public verification key saved, private seed never saved.
    public = bytes(signer.verify_key)
    originals = {}
    for row in rows:
        originals.setdefault(row.get('source', row['id']), []).append(row['text'])
    source_hashes = {source: sha('\n'.join(texts).encode('utf8')) for source, texts in originals.items()}
    ids, vectors, sources = [], [], set()
    db_path = directory / 'knowledge.sqlite'
    with closing(sqlite3.connect(db_path)) as db, db:
        db.executescript((ROOT / 'kpack_builder/schema.sql').read_text(encoding='utf8'))
        for i, row in enumerate(rows):
            source = row.get('source', row['id']); text = row['text']; title = row['title']
            if source not in sources:
                db.execute('INSERT INTO sources(source_id,title,publisher,retrieved_at,language,sha256_original,license,redistribution_allowed,source_type,legal_status) VALUES(?,?,?,?,?,?,?,?,?,?)',
                    (source, title, 'PackRAG SYNTHETIC development only', '2026-10-24', language,
                     source_hashes[source], 'CC0-1.0', 1, 'synthetic', 'n/a'))
                sources.add(source)
            text_hash = sha(text.encode('utf8')); locator = row.get('locator', row['id'])
            chunk_id = sha((source + locator + text_hash).encode('utf8'))[:24]
            ids.append(chunk_id)
            db.execute('INSERT INTO chunks(chunk_id,source_id,parent_section_id,title,section,article,locator,canonical_text,search_text,text_sha256,character_start,character_end,effective_until_excl,dense_row) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (chunk_id, source, row.get('parent'), title, locator, row.get('article'), locator, text, text,
                 text_hash, row.get('start'), row.get('end'), row.get('until'), i))
            for alias in row.get('aliases', ()):
                db.execute('INSERT OR IGNORE INTO aliases VALUES(?,?,?,?,?)',
                    (alias, normalize(alias), 'source', source, 'synthetic-equipment'))
            vectors.append(encoder.encode(document_input(title, locator, '', text)))
        db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    profile = embedding_profile()
    manifest = dict(schema_version=schema, pack_id='org.packrag.m5.' + name, name='SYNTHETIC ' + name,
        version='0.1.0', release_timestamp='2026-10-24T00:00:00Z',
        publisher=dict(name='EPHEMERAL DEVELOPMENT TEST ONLY', key_id=key_id(public)),
        languages=[language], jurisdictions=[], domain='repair',
        freshness=dict(update_check_after='2027-01-01', stale_behavior='warn-and-continue'), embedding_profile=profile,
        compatible_retrieval_profile='mobile-v1', generator_compatibility=dict(core_api='1.x' if schema=='1.0' else '1.1',
            preferred_generator_language=language, neural_cache_required=False),
        counts=dict(sources=len(sources), chunks=len(rows), relations=0),
        calibration=dict(status='UNCALIBRATED', dataset_sha256=None, method='candidate-relevance-v1.3',
            min_agreed_dense_cosine=None, min_dense_only_cosine=None, precision=None, recall=None),
        build=dict(builder_version='m5a-synthetic-1', normalizer_version='1.0.0', chunker_version='synthetic-explicit-parents-1',
            source_manifest_sha256=sha(canonical(rows))), files=[])
    path = directory / 'synthetic.kpack'
    writer = write_archive if schema == '1.0' else write_v11_fixture
    writer(path, manifest, {'knowledge.sqlite': db_path.read_bytes(),
        'dense.kdx': make_kdx(np.asarray(vectors, dtype=np.float32), profile, ids)}, signer)
    (directory / 'public-key.raw').write_bytes(public)
    return path, public, ids
