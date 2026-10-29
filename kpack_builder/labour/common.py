"""Small deterministic I/O/provenance primitives shared by offline phases."""
import hashlib
import json
from pathlib import Path,PurePosixPath


class CorpusError(ValueError):pass


def sha_bytes(data):return hashlib.sha256(data).hexdigest()


def sha_file(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def _pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise CorpusError('DUPLICATE_JSON_KEY:'+key)
        result[key]=value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=_pairs,
        parse_constant=lambda value:(_ for _ in ()).throw(CorpusError('NONFINITE_JSON:'+value)))


def read_jsonl(path):
    return [json.loads(line,object_pairs_hook=_pairs) for line in Path(path).read_text(encoding='utf8').splitlines() if line.strip()]


def write_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8',newline='\n') as out:out.write(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+'\n')


def write_jsonl(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8',newline='\n') as out:
        for row in rows:out.write(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')


def safe_relative(name):
    if (type(name) is not str or not name or '\\' in name or ':' in name or
        any(ord(c)<32 for c in name) or name.startswith('/') or
        any(p in ('','.','..') for p in name.split('/'))):raise CorpusError('UNSAFE_COLLECTION_PATH')
    return PurePosixPath(name)


def article_id(number,language='fr',edition='2011-10-26'):
    return f'MA-65-99:{language}:{edition}:art{number}'
