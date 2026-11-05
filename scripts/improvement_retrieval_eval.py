"""Frozen natural MSA retrieval/admission measurement. Zero generator calls."""
import argparse
import json
from pathlib import Path
import shutil
import time
import numpy as np
from product.packrag.calibration import admits,fit
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.evidence_structure import load,closure
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import retrieve,dense_text,features,AR_RETRIEVAL

KS=(1,3,5,10)


def measures(ranked,roots,required,admitted):
    """Answer-bearing roots, required companions and admission are distinct."""
    if len(ranked)!=len(set(ranked)) or not set(admitted)<=set(ranked):raise ValueError('INVALID_RANKING')
    if not set(roots)<=set(required):raise ValueError('MISSING_ROOT_IN_REQUIRED')
    roots,required,admitted=map(set,(roots,required,admitted))
    return dict(root_recall={str(k):len(set(ranked[:k])&roots)/len(roots) if roots else None for k in KS},
        complete_required_at_k={str(k):required<=set(ranked[:k]) if roots else None for k in KS},
        admission_tp=len(admitted&required),admission_fp=len(admitted-required),
        admission_fn=len(required-admitted),supported=bool(roots),
        complete_required_admitted=required<=admitted if roots else None,
        unsupported_false_admission=bool(admitted) if not roots else None)


def aggregate(rows):
    supported=[r for r in rows if r['supported']];negative=[r for r in rows if not r['supported']]
    tp=sum(r['admission_tp'] for r in rows);fp=sum(r['admission_fp'] for r in rows);fn=sum(r['admission_fn'] for r in rows)
    return dict(questions=len(rows),supported_questions=len(supported),unsupported_questions=len(negative),
        macro_root_recall_at_k={str(k):sum(r['root_recall'][str(k)] for r in supported)/len(supported) if supported else None for k in KS},
        complete_required_queries_at_k={str(k):sum(r['complete_required_at_k'][str(k)] for r in supported) for k in KS},
        admission_tp=tp,admission_fp=fp,admission_fn=fn,candidate_admission_precision=tp/(tp+fp) if tp+fp else None,
        candidate_admission_recall=tp/(tp+fn) if tp+fn else None,
        complete_required_queries_admitted=sum(r['complete_required_admitted'] for r in supported),
        unsupported_false_admission_queries=sum(r['unsupported_false_admission'] for r in negative))


def run(assets,output):
    root=Path(__file__).resolve().parents[1]
    fixture=root/'product/tests/fixtures/natural-retrieval-msa-2026-10-27.json'
    inputs=root/'artifacts/answer-quality/inputs-0003'
    data=json.loads(fixture.read_text(encoding='utf8'))
    cases=data['cases']
    if len(cases)!=18 or len({r['id'] for r in cases})!=18:raise RuntimeError('SCOPE_CHANGED')
    output.mkdir(parents=True,exist_ok=False)
    protected={}
    paths=[fixture,inputs/'annotated.kpack',inputs/'public-key.raw',Path(__file__)]+list((root/'product/packrag').rglob('*.py'))
    paths+=list((root/'kpack_builder').glob('*.py'))+list((root/'product/config').glob('*.json'))
    for p in paths:
        name=p.relative_to(root);target=output/'source-capsule'/name
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);protected[name.as_posix()]=file_sha(p)
    def write(name,value):
        (output/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    write('frozen-before-embedding.json',dict(protected=protected,cases=cases,encoder_threads=4,
        query_profile=dict(normalizer=AR_RETRIEVAL.normalizer_id,method=AR_RETRIEVAL.method),
        source_based_labels=data['judgements'],context=dict(as_of='2021-02-09',jurisdiction='MA'),
        model_calls=0,measurement='Ranking/admission only; no semantic-generation claim',
        projected_fit_only=True,fit_target_precision=data['fit_target_precision']))
    started=time.perf_counter();encoder=GraniteEncoder(assets/'models/v1.3/granite')
    setup_ms=(time.perf_counter()-started)*1000
    rows=[];vectors=[];fitting=[];validation=[]
    with VerifiedPack(inputs/'annotated.kpack',[(inputs/'public-key.raw').read_bytes()],developer_mode=True) as pack:
        if len(pack.chunks)!=11 or len({c['article'] for c in pack.chunks})!=9:raise RuntimeError('CORPUS_CHANGED')
        units=load(pack)
        for case in cases:
            roots={units[k].chunk_id for k in case['roots']}
            required={u.chunk_id for key in case['roots'] for u in closure(key,units)}
            text=dense_text(case['question']);start=time.perf_counter();vector=encoder.encode(text)
            embedding_ms=(time.perf_counter()-start)*1000;vectors.append(vector)
            start=time.perf_counter();candidates,ambiguous=retrieve((pack,),Query(case['question'],'2021-02-09','MA'),vector)
            retrieval_ms=(time.perf_counter()-start)*1000
            if ambiguous or any(c.exact for c in candidates):raise RuntimeError('NATURAL_QUERY_SCOPE_OR_REFERENCE_CHANGED')
            trace=[dict(chunk_id=c.chunk['chunk_id'],text=c.chunk['canonical_text'],**features(c,case['question'],AR_RETRIEVAL),
                fused_rank=c.final_rank,admitted=c.relevant,gold=c.chunk['chunk_id'] in required) for c in candidates]
            ranked=[c.chunk['chunk_id'] for c in candidates];admitted=[c.chunk['chunk_id'] for c in candidates if c.relevant]
            row=dict(**case,root_chunks=sorted(roots),required_chunks=sorted(required),query_encoder_text=text,
                embedding_ms=embedding_ms,retrieval_ms=retrieval_ms,candidates=trace,
                metrics=measures(ranked,roots,required,admitted))
            rows.append(row)
            calibration_case=dict(id=case['id'],group=case['group'],question=case['question'],candidates=trace)
            (fitting if case['split']=='fit' else validation).append(calibration_case)
    write('records.json',rows);np.savez_compressed(output/'actual-query-vectors.npz',vectors=np.stack(vectors))
    training=dict(role='DEVELOPMENT_FIT',author=data['judgements'],cases=fitting)
    testing=dict(role='DEVELOPMENT_VALIDATION',author=data['judgements'],cases=validation)
    write('fit.json',training);write('validation.json',testing)
    report=fit(training,testing,target_precision=data['fit_target_precision']);write('projected-calibration.json',report)
    projected=[]
    if report.get('parameters'):
        for row in rows:
            predicted=[c['chunk_id'] for c in row['candidates'] if admits(c,report['parameters'])]
            projected.append(dict(id=row['id'],split=row['split'],metrics=measures(
                [c['chunk_id'] for c in row['candidates']],row['root_chunks'],row['required_chunks'],predicted),admitted=predicted))
        write('projected-admission.json',projected)
    if any(file_sha(root/name)!=digest for name,digest in protected.items()):raise RuntimeError('FROZEN_INPUT_CHANGED')
    write('summary.json',dict(status='MEASURED_NOT_PROMOTED',actual_generator_calls=0,encoder_setup_ms=setup_ms,
        current={s:aggregate([r['metrics'] for r in rows if r['split']==s]) for s in ('fit','validation')},
        projected={s:aggregate([r['metrics'] for r in projected if r['split']==s]) for s in ('fit','validation')} if projected else {},
        source_pack_sha256=file_sha(inputs/'annotated.kpack'),actual_pack_calibration_unchanged=True,
        projected_not_installed=True,limitations=['Small assistant-labelled development questions, familiar articles',
            'No independent legal review or held-out corpus','No generator, Android, phone performance or semantic answer evaluation',
            'Companion closure is measured, not automatically admitted/recovered']))
    print('Measured',len(rows),'questions; no generator calls, no profile promotion',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();run(a.assets_root.resolve(),a.out.resolve())
