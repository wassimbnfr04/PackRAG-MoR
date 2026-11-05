import argparse
import hashlib
import json
from pathlib import Path
import tempfile

from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query, retrieve

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT/'export/labour-code-L3-android-dev-0001.kpack'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description='Freeze automatic evidence after benchmark approval.')
    parser.add_argument('--approved-run', required=True, type=Path)
    args = parser.parse_args()
    frozen = json.loads((HERE/'freeze.json').read_text(encoding='utf8'))
    questions = HERE/'questions.jsonl'
    if digest(questions)!=frozen['question_manifest_sha256'] or digest(PACK)!=frozen['pack_sha256']:
        raise ValueError('Frozen benchmark inputs changed')
    output = args.approved_run.resolve()
    output.mkdir(parents=True, exist_ok=False)
    tempfile.tempdir = str(output)
    encoder = GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    with VerifiedPack(PACK,[],developer_mode=True,allow_unsigned_development=True) as pack, (output/'retrieval.jsonl').open('x',encoding='utf8') as stream:
        for line in questions.read_text(encoding='utf8').splitlines():
            row = json.loads(line)
            query = Query(row['question'],'2026-11-04')
            candidates, ambiguous = retrieve((pack,),query,encoder.encode(query.normalized),candidate_wise=True)
            hits = []
            for candidate in candidates:
                chunk = candidate.chunk
                hits.append(dict(chunk_id=chunk['chunk_id'],article=chunk['article'],
                                 source_id=chunk['source_id'],text_sha256=chunk['text_sha256'],
                                 canonical_text=chunk['canonical_text'],exact=candidate.exact,
                                 relevant=candidate.relevant,rank=candidate.final_rank))
            stream.write(json.dumps(dict(case=row['id'],question=row['question'],ambiguous=ambiguous,hits=hits),
                                    ensure_ascii=False)+'\n')
            stream.flush()

if __name__=='__main__':
    main()
