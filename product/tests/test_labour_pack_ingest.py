import json
from pathlib import Path
import zipfile
import pytest
from kpack_builder.labour.common import CorpusError,sha_bytes,read_json,safe_relative
from kpack_builder.labour.ingest import validate_articles,verify_checksums,verify_archive,verify_article_file


def records():
    rows=[dict(number=n,text='Original article '+str(n)+'\nCondition.',status='maloi_body',supplements=[]) for n in range(1,590)]
    for row in rows:row['text_sha256']=sha_bytes(row['text'].encode('utf8'))
    rows[255].update(text=None,status='repealed_in_reference_edition',editorial_notice='Editorial repeal notice.')
    rows[277].update(status='supplemented_from_adala',supplements=[{'source':'Adala','operation':'append_missing_ending'}])
    return rows


def test_canonical_wording_and_editorial_notice_have_distinct_ownership():
    source=records();actual=validate_articles(source)
    assert actual[0]['canonical_text']==source[0]['text']
    assert actual[255]['canonical_text'] is None and actual[255]['kind']=='editorial_repeal_notice'
    assert actual[255]['editorial_notice']=='Editorial repeal notice.'
    assert all(r['verification_status']=='extracted_candidate' for r in actual)


@pytest.mark.parametrize('change,message',[
    (lambda rows:rows.pop(),'ARTICLE_COUNT'),
    (lambda rows:rows[1].update(number=1),'ARTICLE_NUMBERING'),
    (lambda rows:rows[0].update(text='silently corrected'),'ARTICLE_TEXT_HASH'),
    (lambda rows:rows[255].update(text='invented old law'),'ARTICLE_256'),
    (lambda rows:rows[277].update(supplements=[]),'ARTICLE_278'),
    (lambda rows:rows[10].update(supplements=[{'invented':True}]),'UNDECLARED_ARTICLE_SUPPLEMENT'),
])
def test_ingest_rejects_source_identity_or_documentation_changes(change,message):
    rows=records();change(rows)
    with pytest.raises(CorpusError,match=message):validate_articles(rows)


def test_checksum_verification_detects_modified_and_extra_files(tmp_path):
    body=b'original';(tmp_path/'article.txt').write_bytes(body)
    (tmp_path/'SHA256SUMS.json').write_text(json.dumps({'article.txt':sha_bytes(body)}))
    assert verify_checksums(tmp_path)['article.txt']==sha_bytes(body)
    (tmp_path/'article.txt').write_bytes(b'changed')
    with pytest.raises(CorpusError,match='HASH_MISMATCH'):verify_checksums(tmp_path)
    (tmp_path/'article.txt').write_bytes(body);(tmp_path/'extra.txt').write_bytes(b'x')
    with pytest.raises(CorpusError,match='UNDECLARED_OR_MISSING'):verify_checksums(tmp_path)


@pytest.mark.parametrize('name',['../outside','C:/outside','/absolute','a\\b','a/../b','a//b'])
def test_collection_paths_cannot_escape(name):
    with pytest.raises(CorpusError,match='UNSAFE'):safe_relative(name)


def test_duplicate_json_keys_are_not_silently_overwritten(tmp_path):
    path=tmp_path/'sums.json';path.write_text('{"a":1,"a":2}')
    with pytest.raises(CorpusError,match='DUPLICATE_JSON_KEY'):read_json(path)


def test_archive_and_directory_must_be_the_same_snapshot(tmp_path):
    path=tmp_path/'source.zip';body=b'canonical';sums={'article.txt':sha_bytes(body)};raw=json.dumps(sums).encode()
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('collection/article.txt',body);z.writestr('collection/SHA256SUMS.json',raw)
    verify_archive(path,sums,'collection',raw)
    with pytest.raises(CorpusError,match='ARCHIVE_COLLECTION_MISMATCH'):
        verify_archive(path,{'article.txt':'0'*64},'collection',raw)


def test_documented_editorial_note_is_checked_separately_without_rewriting_law():
    row=records()[31];row['editorial_note']='Documented note about an omitted repealed item.'
    original='ARTICLE 32\n\n'+row['text']+'\n\n[NOTE ÉDITORIALE]\n'+row['editorial_note']+'\n'
    verify_article_file(row,original)
    assert validate_articles(records())[31]['canonical_text']==row['text']
    with pytest.raises(CorpusError,match='BODY_MISMATCH'):verify_article_file(row,original+'Undocumented addition.')
