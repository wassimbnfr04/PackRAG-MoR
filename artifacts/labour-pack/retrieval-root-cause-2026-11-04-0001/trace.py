"""Reproduce frozen ranking and trace full branch ranks without generation."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

import numpy as np

from product.packrag.config import PROFILE
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.query_unicode import word_terms
from product.packrag.retrieval import Query, eligible, retrieve, retrieve_pack

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
RUN = OUT.with_name('host-gpu-model-comparison-2026-11-04-0001')
PREP = OUT.with_name('host-gpu-model-comparison-2026-11-04-prep-0001')
PACK = ROOT/'export/labour-code-L3-android-dev-0001.kpack'
STOP = set("a à au aux avec c ce ces cet cette d dans de des du elle en est et il j l la le les leur lui ma me mon n ne nos notre nous on ou par pas pour qu que quel quelle quelles quels qui s sa se ses si son sur t ta te tes ton tu un une vos votre vous y".split())
FR_PARAPHRASES = {
    'GPU-NEW-13-en': "Si un salarié payé à la semaine a travaillé au moins une semaine, quelle différence y a-t-il entre le préavis pendant la période d'essai sans faute grave et le préavis en cas de licenciement après l'essai sans faute grave ?",
    'GPU-NEW-17-en': "Pour un salarié ayant beaucoup d'ancienneté, quelle différence y a-t-il entre la prime d'ancienneté et les tranches d'ancienneté utilisées pour calculer l'indemnité de licenciement ?",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding='utf-8-sig') as stream:
        return [json.loads(line) for line in stream]


def dump(name, value):
    with (OUT/name).open('x',encoding='utf8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def sparse_ranking(pack, terms, allowed):
    if not terms:
        return []
    statement = (
        'SELECT c.chunk_id, bm25(chunks_fts) AS score FROM chunks_fts '
        'JOIN chunks c ON c.rowid=chunks_fts.rowid WHERE chunks_fts MATCH ? '
        'ORDER BY score ASC,c.chunk_id ASC'
    )
    expression = ' OR '.join(f'"{term}"' for term in terms)
    return [(key,score) for key,score in pack.db.execute(statement,(expression,)) if key in allowed]


def trace(pack, question, encoder):
    query = Query(question,'2026-11-04')
    vector = encoder.encode(query.normalized)
    terms = word_terms(query.normalized)
    allowed = [c for c in pack.chunks if eligible(c,query)]
    keys = {c['chunk_id'] for c in allowed}
    sparse = sparse_ranking(pack,terms,keys)
    filtered = sparse_ranking(pack,[t for t in terms if t not in STOP],keys)
    dense = sorted(((c['chunk_id'],float(np.dot(pack.vectors[c['dense_row']],vector))) for c in allowed),
                   key=lambda item:(-item[1],item[0]))
    union,_ = retrieve_pack(pack,query,vector,limit=False)
    fused,ambiguous = retrieve((pack,),query,vector,candidate_wise=True)
    filtered_sr = {key:i for i,(key,_) in enumerate(filtered[:PROFILE['sparse_candidate_k']],1)}
    dr = {key:i for i,(key,_) in enumerate(dense[:PROFILE['dense_candidate_k']],1)}
    exact = {c.chunk['chunk_id'] for c in union if c.exact}
    dense_score = dict(dense)
    def alternative_key(key):
        score = sum(1/(PROFILE['rrf_k']+r[key]) for r in (filtered_sr,dr) if key in r)
        return (key not in exact,-score,-dense_score[key],key)
    filtered_rrf = sorted(filtered_sr.keys() | dr.keys() | exact,key=alternative_key)
    ranks = {name:{key:(i,score) for i,(key,score) in enumerate(ranking,1)}
             for name,ranking in [('bm25',sparse),('dense',dense),('bm25_without_common_words',filtered),
                                  ('uncapped_rrf',[(c.chunk['chunk_id'],c.rrf) for c in union]),
                                  ('fused',[(c.chunk['chunk_id'],c.rrf) for c in fused]),
                                  ('rrf_without_common_words',[(key,None) for key in filtered_rrf])]}
    assert all((c.sparse_rank is None or ranks['bm25'][c.chunk['chunk_id']][0]==c.sparse_rank)
               and (c.dense_rank is None or ranks['dense'][c.chunk['chunk_id']][0]==c.dense_rank) for c in union)
    return dict(terms=terms,removed_common_words=[t for t in terms if t in STOP],eligible=len(keys),
                ambiguous=ambiguous,ranks=ranks,fused=fused,exact=sorted(exact))


def detail(pack, t, required, picked):
    return [dict(article=int(c['article']),chunk_id=c['chunk_id'],source_id=c['source_id'],
                 text_sha256=c['text_sha256'],canonical_text=c['canonical_text'],search_text=c['search_text'],
                 section=c['section'],selected=c['chunk_id'] in picked,exact=c['chunk_id'] in t['exact'],
                 **{name:dict(rank=hit[0],score=hit[1]) if (hit:=table.get(c['chunk_id'])) else None
                    for name,table in t['ranks'].items()})
            for c in pack.chunks if int(c['article']) in required]


def main():
    freeze=json.loads((PREP/'freeze.json').read_text(encoding='utf8'))
    assert sha(PACK)==freeze['pack_sha256'] and sha(PREP/'questions.jsonl')==freeze['question_manifest_sha256']
    history={r['case']:r for r in rows(RUN/'retrieval.jsonl')}
    plans={r['case']:r for r in json.loads((RUN/'matched-plan.json').read_text(encoding='utf8'))}
    tempfile.tempdir=str(OUT)
    encoder=GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    details=[]
    with VerifiedPack(PACK,[],developer_mode=True,allow_unsigned_development=True) as pack:
        with zipfile.ZipFile(PACK) as archive:
            archive_members=archive.namelist()
        dump('pack-inventory.json',dict(sha256=sha(PACK),members=archive_members,schema=pack.manifest['schema_version'],
             language_counts=Counter(c['language'] for c in pack.chunks),chunks=len(pack.chunks),
             articles=len({c['article'] for c in pack.chunks}),calibration=pack.manifest['calibration'],
             aliases=len(pack.aliases),sample_aliases=pack.aliases[:8],relations=len(pack.relations),
             profile={k:PROFILE[k] for k in ('sparse_candidate_k','dense_candidate_k','rrf_k','per_pack_fused_cap','cross_pack_pool_limit')}))
        for q in rows(PREP/'questions.jsonl'):
            case=q['id']; required=set(q['required_articles'])
            t=trace(pack,q['question'],encoder)
            candidates=t['fused']
            historical=history[case]
            assert [(c.chunk['chunk_id'],c.relevant) for c in candidates]==[(h['chunk_id'],h['relevant']) for h in historical['hits']],case
            assert t['ambiguous']==historical['ambiguous']
            plan=plans[case]
            selected={h['chunk_id'] for h in plan['evidence']}
            misses=required-{int(h['article']) for h in plan['evidence']}
            row=dict(case=case,question=q['question'],required=sorted(required),missing=sorted(misses),
                     terms=t['terms'],removed_common_words=t['removed_common_words'],eligible=t['eligible'],
                     fused_articles=[int(c.chunk['article']) for c in candidates],
                     selected_articles=[int(h['article']) for h in plan['evidence']],
                     prefill_max=max(p['tokens'] for p in plan['prompts'].values()),
                     required_chunks=detail(pack,t,required,selected))
            if misses:
                row['top_branches']={name:[int(pack.by_id[key]['article']) for key in list(t['ranks'][name])[:8]]
                                     for name in ('bm25','dense','uncapped_rrf','bm25_without_common_words','rrf_without_common_words')}
            if case in FR_PARAPHRASES:
                fr=FR_PARAPHRASES[case]; variant=trace(pack,fr,encoder)
                row['manual_french_paraphrase']=dict(question=fr,terms=variant['terms'],
                    fused_articles=[int(c.chunk['article']) for c in variant['fused']],
                    required_chunks=detail(pack,variant,required,set()))
            details.append(row)
    dump('rank-trace.json',details)
    print(f'Replayed {len(details)} frozen questions, with {sum(bool(row["missing"]) for row in details)} incomplete prompts.')


if __name__ == '__main__':
    main()
