"""Freeze actual host vectors and the existing 142-case six-chunk reference for Android.

No answer generation, corpus expansion, model download or changes to historical runs.
"""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query, retrieve

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'product/android/app/src/androidTest/assets/ranked-six-v1'
REFERENCE = ROOT / 'artifacts/improvements/six-chunk-baseline-correction-2026-11-05-0001/run-0002'
DATA = ROOT / 'artifacts/improvements/multipart-retrieval-benchmark-2026-11-04-0001/run-0002'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT/'reference.json').exists():
        raise FileExistsError('The frozen fixture already exists; choose a new version for another run')
    scratch=ROOT/'.cache/android-ranked-fixture'
    scratch.mkdir(parents=True,exist_ok=True)
    tempfile.tempdir=str(scratch)
    paths = {
        'labour': (ROOT/'export/labour-code-L3-android-dev-0001.kpack', None),
        'repair': (ROOT/'artifacts/v1.3/m4/repair-skills-prepared-0001/repair-skills.kpack', ROOT/'artifacts/v1.3/m4/repair-skills-prepared-0001/public-key.raw'),
        'software': (ROOT/'artifacts/improvements/cross-domain-retrieval-2026-11-04-0001/run-0003/software-reference.kpack', ROOT/'artifacts/improvements/cross-domain-retrieval-2026-11-04-0001/run-0003/software-reference-public-key.raw'),
        'repair_stress': (DATA/'repair-stress.kpack', DATA/'repair-stress-public-key.raw'),
    }
    encoder = GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    result = dict(schema_version=1, context=6144, prefill=2400, chunks=6, boundary_margin=16,
                  final_reserve=1024, as_of='2026-11-04', generated_answers=0, packs=[], cases=[])
    for name, (pack, key) in paths.items():
        shutil.copyfile(pack, OUT/f'{name}.kpack')
        if key:
            shutil.copyfile(key, OUT/f'{name}.raw')
        result['packs'].append(dict(name=name, signed=key is not None, sha256=hashlib.sha256(pack.read_bytes()).hexdigest()))
        source = {row['id']: row for row in read(DATA/f'{name}-cases.json')}
        with VerifiedPack(pack, [key.read_bytes()] if key else [], developer_mode=True,
                          allow_unsigned_development=key is None) as verified:
            for row in read(REFERENCE/f'{name}-cases.json'):
                query = Query(row['question'], result['as_of'])
                vector = encoder.encode(query.normalized)
                ranked, ambiguous = retrieve((verified,), query, vector, candidate_wise=True)
                assert not ambiguous
                ids = [item.chunk['chunk_id'] for item in ranked]
                assert ids == source[row['id']]['stage_ids']['shortlist'], row['id']
                golden = row['arms']['six']
                result['cases'].append(dict(id=row['id'], pack=name, question=row['question'],
                    query_vector=vector.tolist(), shortlist=ids, admitted=[item.relevant for item in ranked],
                    selected=golden['ids'], prompt_tokens=golden['prompt_tokens'],
                    prompt_sha256=golden['prompt_sha256'], output_cap=6144-16-golden['prompt_tokens']))
    (OUT/'reference.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(f"Frozen {len(result['cases'])} host cases; no generation calls.", flush=True)


if __name__ == '__main__':
    main()
