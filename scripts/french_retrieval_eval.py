"""Actual French retrieval, with separately labelled context and answer support."""
import argparse
import json
from pathlib import Path
import shutil
import time
import numpy as np
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query,retrieve
from scripts.improvement_retrieval_eval import measures,aggregate


def run(assets,fixture,output):
    root=Path(__file__).resolve().parents[1];source=root/'product/tests/fixtures/french-natural-development-2026-10-27.json'
    data=json.loads(source.read_text(encoding='utf8'));cases=data['cases']
    if len(cases)!=18 or sum(c['pilot'] for c in cases)!=4:raise ValueError('FRENCH_SCOPE_CHANGED')
    output.mkdir(parents=True,exist_ok=False)
    def write(name,value):(output/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    paths=[source,Path(__file__),fixture/'source-manifest.json',fixture/'pack/development-only.kpack',fixture/'pack/public-key.raw']
    paths+=list((root/'product/packrag').rglob('*.py'))+list((root/'kpack_builder').glob('*.py'))
    paths+=[root/'scripts/french_development.py',root/'scripts/improvement_retrieval_eval.py']
    protected={}
    for path in paths:
        name=path.relative_to(root);target=output/'source-capsule'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target);protected[name.as_posix()]=file_sha(path)
    write('frozen-before-embedding.json',dict(cases=cases,protected=protected,labels=data['judgements'],
        source_fixture=fixture.relative_to(root).as_posix(),model_calls=0,context_top_k=3,
        admission='Current legacy and focused candidate-wise gates; no threshold change',
        caveat='Topical context does not establish claim answerability; all sources are UNCALI development data'))
    encoder=GraniteEncoder(assets/'models/v1.3/granite');vectors=[];rows=[]
    with VerifiedPack(fixture/'pack/development-only.kpack',[(fixture/'pack/public-key.raw').read_bytes()],developer_mode=True) as pack:
        for case in cases:
            query=Query(case['question'],'2011-10-26','MA');started=time.perf_counter();vector=encoder.encode(query.normalized)
            embedding_ms=(time.perf_counter()-started)*1000;vectors.append(vector)
            started=time.perf_counter();pool,ambiguous=retrieve((pack,),query,vector,candidate_wise=True)
            retrieval_ms=(time.perf_counter()-started)*1000
            if ambiguous or any(c.exact for c in pool):raise ValueError('NATURAL_QUERY_BECAME_EXACT_OR_AMBIGUOUS')
            trace=[dict(chunk_id=c.chunk['chunk_id'],article=c.chunk['article'],text=c.chunk['canonical_text'],
                dense_cosine=c.dense_cosine,dense_rank=c.dense_rank,sparse_rank=c.sparse_rank,fused_rank=c.final_rank,relevant=c.relevant) for c in pool]
            ranked=[c.chunk['article'] for c in pool];admitted=[c.chunk['article'] for c in pool if c.relevant]
            required=case['required_articles'];topical=set(case['context_articles']);admitted_set=set(admitted)
            metric=measures(ranked,required,required,admitted)
            rows.append(dict(**case,candidates=trace,admitted_articles=admitted,embedding_ms=embedding_ms,retrieval_ms=retrieval_ms,
                answer_support_metrics=metric,context_tp=len(topical&admitted_set),context_fp=len(admitted_set-topical),
                context_fn=len(topical-admitted_set),topical_context_at_3=bool(set(ranked[:3])&topical) if topical else None,
                pilot_required_covered_at_3=set(required)<=set(ranked[:3]) if case['pilot'] else None))
    write('records.json',rows);np.savez_compressed(output/'actual-query-vectors.npz',vectors=np.stack(vectors))
    if any(file_sha(root/name)!=digest for name,digest in protected.items()):raise RuntimeError('FROZEN_SOURCE_CHANGED')
    write('summary.json',dict(status='FRENCH_RANKING_MEASURED_NOT_PROFILE_PROMOTION',questions=18,native_generator_calls=0,
        source_articles=9,source_chunks=9,answer_bearing_support=aggregate([r['answer_support_metrics'] for r in rows]),
        context_tp=sum(r['context_tp'] for r in rows),context_fp=sum(r['context_fp'] for r in rows),context_fn=sum(r['context_fn'] for r in rows),
        pilot_context_gate=all(r['pilot_required_covered_at_3'] for r in rows if r['pilot']),
        admission_unchanged=True,phone_performance_measured=False,
        note='UNCALI rejects natural query admission. Ranked-context generation, if separately run, is an explicit diagnostic bypass, not an integrated product acceptance.'))
    print('French ranking measured:',len(rows),'questions; pilot source coverage at3:',all(r['pilot_required_covered_at_3'] for r in rows if r['pilot']),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--fixture',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();run(a.assets_root.resolve(),a.fixture.resolve(),a.out.resolve())
