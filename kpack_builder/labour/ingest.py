"""Verify the owner's collection before creating any derived canonical records."""
import argparse
from collections import Counter
import math
from pathlib import Path
import re
import shutil
import statistics
import zipfile

from .common import CorpusError,article_id,read_json,safe_relative,sha_bytes,sha_file,write_json,write_jsonl

FR_PDF_SHA='91c67dd23c5a2d9aa01c997542ed547b4077135c2528baf74e2a385ea5dfc8f3'
EDITION='2011-10-26'


def verify_checksums(source):
    source=Path(source).resolve();manifest=read_json(source/'SHA256SUMS.json')
    if type(manifest) is not dict or not manifest:raise CorpusError('INVALID_CHECKSUM_MANIFEST')
    for name,expected in manifest.items():
        safe_relative(name)
        if type(expected) is not str or not re.fullmatch('[0-9a-f]{64}',expected):raise CorpusError('INVALID_SOURCE_HASH:'+name)
        path=source/name
        if path.is_symlink() or not path.resolve().is_relative_to(source):raise CorpusError('SOURCE_PATH_ESCAPES_COLLECTION')
        if not path.is_file() or sha_file(path)!=expected:raise CorpusError('COLLECTION_HASH_MISMATCH:'+name)
    actual={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file()}
    if actual!=set(manifest)|{'SHA256SUMS.json'}:raise CorpusError('UNDECLARED_OR_MISSING_COLLECTION_FILE')
    return manifest


def verify_archive(archive,manifest,collection_name,manifest_bytes):
    """Compare archived bytes without extracting untrusted paths into a tree."""
    expected=set(manifest)|{'SHA256SUMS.json'}
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist();names=[i.filename for i in entries]
        if len(set(names))!=len(names):raise CorpusError('DUPLICATE_COLLECTION_ZIP_ENTRY')
        seen=set()
        for info in entries:
            safe_relative(info.filename)
            prefix=collection_name+'/'
            if not info.filename.startswith(prefix) or info.is_dir():raise CorpusError('COLLECTION_ARCHIVE_LAYOUT')
            name=info.filename[len(prefix):];safe_relative(name)
            if name not in expected or info.file_size>128*1024*1024:raise CorpusError('UNDECLARED_OR_OVERSIZE_COLLECTION_ENTRY')
            data=z.read(info)
            digest=sha_bytes(manifest_bytes) if name=='SHA256SUMS.json' else manifest[name]
            if sha_bytes(data)!=digest:raise CorpusError('ARCHIVE_COLLECTION_MISMATCH:'+name)
            seen.add(name)
        if seen!=expected:raise CorpusError('INCOMPLETE_COLLECTION_ARCHIVE')


def validate_articles(rows):
    if type(rows) is not list or len(rows)!=589:raise CorpusError('ARTICLE_COUNT_MISMATCH')
    if [r.get('number') for r in rows]!=list(range(1,590)):raise CorpusError('ARTICLE_NUMBERING_MISMATCH')
    records=[]
    for row in rows:
        n=row['number'];text=row.get('text');status=row.get('status')
        if n==256:
            if text is not None or status!='repealed_in_reference_edition' or not row.get('editorial_notice'):
                raise CorpusError('ARTICLE_256_NOTICE_MISMATCH')
        else:
            if type(text) is not str or not text.strip() or status not in ('maloi_body','supplemented_from_adala'):
                raise CorpusError('ARTICLE_BODY_MISSING:'+str(n))
            if sha_bytes(text.encode('utf8'))!=row.get('text_sha256'):raise CorpusError('ARTICLE_TEXT_HASH_MISMATCH:'+str(n))
            if n==278:
                if status!='supplemented_from_adala' or not row.get('supplements'):raise CorpusError('ARTICLE_278_SUPPLEMENT_MISSING')
            elif status!='maloi_body' or row.get('supplements'):raise CorpusError('UNDECLARED_ARTICLE_SUPPLEMENT:'+str(n))
        notice=row.get('editorial_notice')
        records.append(dict(id=article_id(n),instrument_id='MA-65-99',language='fr',edition=EDITION,article=n,
            canonical_text=text,text_sha256=row.get('text_sha256'),kind='editorial_repeal_notice' if n==256 else 'statutory_article',
            editorial_notice=notice,notice_sha256=sha_bytes(notice.encode('utf8')) if notice else None,
            collection_status=status,verification_status='extracted_candidate',integrity_status='HASH_VERIFIED',
            machine_generated=False,source_record=row))
    return records


def verify_article_file(row,text):
    expected=row['text'] if row['text'] is not None else row['editorial_notice']
    # The owner's explicitly recorded note is separate from statutory wording.
    # Match it exactly rather than dropping arbitrary bracketed text/paragraphs.
    if row.get('editorial_note'):expected+='\n\n[NOTE ÉDITORIALE]\n'+row['editorial_note']
    body=text.split('\n\n',1)
    if len(body)!=2 or body[1].strip()!=expected.strip():raise CorpusError('ARTICLE_FILE_BODY_MISMATCH:'+str(row['number']))


def ingest(source,archive,workspace):
    source=Path(source).resolve();archive=Path(archive).resolve();workspace=Path(workspace).resolve()
    sums=verify_checksums(source)
    verify_archive(archive,sums,source.name,(source/'SHA256SUMS.json').read_bytes())
    if sha_file(source/'sources/adala_french_labour_code_2011.pdf')!=FR_PDF_SHA:raise CorpusError('FRENCH_REFERENCE_PIN_MISMATCH')
    rows=read_json(source/'articles.json');records=validate_articles(rows)
    # Article files include headers/CRLF; compare only their bodies with newline
    # equivalence. The canonical JSON string itself is never normalized or edited.
    for row in rows:
        original=(source/f"articles/article_{row['number']:03}.txt").read_text(encoding='utf8')
        verify_article_file(row,original)
    if workspace.exists():raise FileExistsError('Corpus workspace already exists; no overwrite: '+str(workspace))
    workspace.mkdir(parents=True)
    for name in ('raw','extracted','reports','compiled'):(workspace/name).mkdir()
    shutil.copyfile(archive,workspace/'raw'/archive.name)
    shutil.copyfile(source/'sources/adala_french_labour_code_2011.pdf',workspace/'raw/adala-fr-2011.pdf')
    write_json(workspace/'raw/collection-checksums.json',sums)
    write_jsonl(workspace/'extracted/articles_fr.jsonl',records)
    texts=[r['text'] for r in rows if r['text'] is not None]
    lengths=sorted(len(t.split()) for t in texts)
    keywords={'penalty_amende_de':r'\bamende\s+de\b','regulatory_delegation':r'voie\s+réglementaire',
        'collective_agreement':r'convention\s+collective','favourable':r'plus\s+favorable',
        'definition_marker':r"on entend par|est considér[ée]"}
    stats=dict(text_articles=len(texts),editorial_notices=1,total_words=sum(lengths),median_words=statistics.median(lengths),
        p90_words_nearest_rank=lengths[math.ceil(.9*len(lengths))-1],articles_over_250_words=[r['number'] for r in rows if r['text'] and len(r['text'].split())>250],
        max_words=max(lengths),max_article=max((r for r in rows if r['text']),key=lambda r:len(r['text'].split()))['number'],
        articles_with_explicit_numeric_reference=sum(bool(re.search(r'\barticles?\s+\d+',t,re.I)) for t in texts),
        explicit_reference_lead_occurrences=sum(len(re.findall(r'\barticles?\s+\d+',t,re.I)) for t in texts),
        marker_article_counts={key:sum(bool(re.search(pattern,t,re.I)) for t in texts) for key,pattern in keywords.items()})
    report=dict(status='PASS_INTEGRITY_NOT_LEGAL_CERTIFICATION',source_directory=str(source),archive=str(archive),
        archive_sha256=sha_file(archive),source_manifest_sha256=sha_file(source/'SHA256SUMS.json'),
        french_reference_sha256=FR_PDF_SHA,verified_payload_files=len(sums),article_records=589,edition=EDITION,
        source_hashes=sums,documented_divergences_preserved=[32,219,222,303,472],supplemented_article=278,
        owner_verified=False,current_law_claim=False,stats=stats)
    write_json(workspace/'reports/ingest.json',report)
    if verify_checksums(source)!=sums:raise CorpusError('OWNER_COLLECTION_CHANGED_DURING_INGEST')
    return report


def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--workspace',type=Path,required=True)
    args=p.parse_args();result=ingest(args.source,args.archive,args.workspace)
    print(result['status'],result['article_records'],'records;',result['verified_payload_files'],'hashes verified',flush=True)


if __name__=='__main__':main()
