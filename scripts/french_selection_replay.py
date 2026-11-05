"""Replay recorded real French query vectors through actual retrieval/selection.

Seen development material, not a held-out evaluation or a native model call.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from product.packrag.admission import development_context
from product.packrag.config import file_sha
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query,retrieve


def run(output):
    root=Path(__file__).resolve().parents[1]
    previous=root/'artifacts/improvements/french-retrieval-2026-10-27-0001'
    fixture=root/'artifacts/improvements/french-source-2026-10-27-0001/local-0002'
    frozen=json.loads((previous/'frozen-before-embedding.json').read_text(encoding='utf8'))
    case_file=root/'product/tests/fixtures/french-natural-development-2026-10-27.json'
    if file_sha(case_file)!=frozen['protected'][case_file.relative_to(root).as_posix()]:raise ValueError('FRENCH_CASES_CHANGED')
    cases=frozen['cases'];vectors=np.load(previous/'actual-query-vectors.npz')['vectors']
    if vectors.shape!=(18,384):raise ValueError('RECORDED_VECTOR_SCOPE_CHANGED')
    output.mkdir(parents=True,exist_ok=False)
    paths=[Path(__file__),root/'product/packrag/admission.py',root/'product/packrag/retrieval.py',case_file,
        previous/'actual-query-vectors.npz',fixture/'pack/development-only.kpack',fixture/'pack/public-key.raw']
    before={p.relative_to(root).as_posix():file_sha(p) for p in paths}
    (output/'frozen.json').write_text(json.dumps(dict(protected=before,profiles=dict(broad=None,focused=.025),
        scope='Seen development replay after observed contamination failure; no independent/held-out claim',
        native_calls=0),indent=2)+'\n',encoding='utf8')
    records=[]
    with VerifiedPack(fixture/'pack/development-only.kpack',[(fixture/'pack/public-key.raw').read_bytes()],developer_mode=True) as pack:
        for case,vector in zip(cases,vectors,strict=True):
            query=Query(case['question'],'2011-10-26','MA');candidates,ambiguous=retrieve((pack,),query,vector,candidate_wise=True)
            if ambiguous:raise ValueError('UNEXPECTED_AMBIGUITY')
            for label,margin in (('broad',None),('focused',.025)):
                context,required,diagnostic=development_context(candidates,query,dense_margin=margin)
                articles={c.chunk['article'] for c in context};topic=set(case['context_articles'])
                records.append(dict(case=case['id'],profile=label,supported=case['supported'],
                    scope_articles=sorted(articles),root_keys=diagnostic['roots'],required_companions=diagnostic['required_companions'],
                    required_covered=set(case['required_articles'])<=articles if case['supported'] else None,
                    context_hits=len(articles&topic),context_extras=len(articles-topic),
                    out_of_topic=not bool(topic),out_of_topic_context_admitted=bool(articles) if not topic else None))
    summary={}
    for label in ('broad','focused'):
        selected=[r for r in records if r['profile']==label];positive=[r for r in selected if r['supported']]
        hits=sum(r['context_hits'] for r in positive);extra=sum(r['context_extras'] for r in positive)
        summary[label]=dict(supported_questions=len(positive),supported_required_covered=sum(r['required_covered'] for r in positive),
            supported_scope_articles=hits+extra,supported_context_hits=hits,supported_context_precision=hits/(hits+extra) if hits+extra else None,
            out_of_topic_context_admitted_questions=sum(bool(r['out_of_topic_context_admitted']) for r in selected))
    if any(file_sha(root/name)!=digest for name,digest in before.items()):raise ValueError('REPLAY_INPUT_CHANGED')
    (output/'records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (output/'summary.json').write_text(json.dumps(dict(profiles=summary,measures='Pre-token-budget context scope, not actual final prompt/answer quality',
        native_calls=0,promotion=False,remaining='Relative score filtering does not establish absolute relevance or answerability'),indent=2)+'\n',encoding='utf8')
    print(json.dumps(summary),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.out.resolve())
