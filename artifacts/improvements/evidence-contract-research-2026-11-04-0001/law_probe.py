"""Seen-case demonstration of one cross-reference versus a reviewed bundle."""

from dataclasses import replace
from pathlib import Path
import tempfile

from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.evidence import capture_origin
from product.packrag.grounded_policy import GROUNDED
from product.packrag.packs import VerifiedPack
from product.packrag.query_unicode import word_terms
from product.packrag.retrieval import Candidate, Query, eligible, retrieve
from scripts.m5_host_runtime import host_server
import numpy as np

from scope_probe import DAY, HERE, PRIOR, ROOT, complete, pack_ids, read, write


IDS = ('DEV-019-fr', 'DEV-050-fr', 'GPU-NEW-03-fr')
# Scope hints authored for this narrow example. The reference is within Article
# 37. Article 38 is a separate authored companion for the progressive workflow.
TRIGGER = 'audition'


def main():
    run = HERE/'law-run-0001'
    run.mkdir()
    (run/'scratch').mkdir()
    tempfile.tempdir = str(run/'scratch')
    pack_path = ROOT/'export/labour-code-L3-android-dev-0001.kpack'
    cases_path = PRIOR/'labour-cases.json'
    write(run/'frozen.json', dict(inputs={p.name:file_sha(p) for p in (pack_path,cases_path,Path(__file__),HERE/'scope_probe.py')},
                                 cases=IDS, trigger=TRIGGER, root='37', arms={'reference':['62'],'bundle':['38','62']}, completions=0))
    cases = {r['id']:r for r in read(cases_path)}
    encoder = GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    records = []
    with VerifiedPack(pack_path,[],developer_mode=True,allow_unsigned_development=True) as pack, host_server(ROOT.parent,run,policy=GROUNDED) as backend:
        request = backend.request

        def tokenize_only(endpoint, body=None):
            if endpoint not in ('/apply-template','/tokenize'):
                raise RuntimeError('COMPLETION_FORBIDDEN')
            return request(endpoint,body)

        backend.request = tokenize_only
        nodes = {row['article']:row for row in pack.chunks if row['article'] in ('37','38','62')}
        assert 'article 62' in nodes['37']['canonical_text'] and 'graduellement' in nodes['38']['canonical_text']
        for identity in IDS:
            case = cases[identity]
            query = Query(case['question'],DAY)
            vector = encoder.encode(query.normalized)
            ranked, ambiguous = retrieve((pack,),query,vector,candidate_wise=True)
            assert not ambiguous and [item.chunk['chunk_id'] for item in ranked] == case['stage_ids']['shortlist']
            baseline,state = pack_ids(pack,ranked,query,backend)
            assert baseline == case['stage_ids']['rank_prompt']
            root = next((item for item in ranked if item.chunk['chunk_id']==nodes['37']['chunk_id'] and item.chunk['chunk_id'] in baseline), None)
            fired = root is not None and TRIGGER in word_terms(query.normalized)
            contexts = dict(baseline=(baseline,state))
            for arm,articles in (('reference',('62',)),('bundle',('38','62'))):
                if not fired:
                    contexts[arm] = baseline,state
                    continue
                needed = [nodes[article] for article in articles]
                assert all(eligible(row,query) for row in needed)
                by_id = {item.chunk['chunk_id']:item for item in ranked}
                for row in needed:
                    key = row['chunk_id']
                    if key not in by_id:
                        fetched = Candidate(pack,row,False,None,None,float(np.dot(pack.vectors[row['dense_row']],vector)),0.,origins=(pack.identity,))
                        by_id[key] = replace(fetched,final_rank=len(by_id)+1,origin_records=(capture_origin(fetched),))
                required = {root.origin_key:tuple((row['sha256_original'],row['text_sha256']) for row in needed)}
                selected,status = pack_ids(pack,list(by_id.values()),query,backend,required)
                assert root.chunk['chunk_id'] not in selected or {row['chunk_id'] for row in needed}<=set(selected)
                contexts[arm] = selected,status
            records.append(dict(id=identity,question=query.raw,fired=fired,
                                arms={arm:dict(articles=[pack.by_id[k]['article'] for k in keys],state=status,
                                    complete=complete(case['requirements'],keys)) for arm,(keys,status) in contexts.items()}))
    write(run/'records.json',records)
    for record in records:
        print(record['id'],record['fired'],record['arms'])


if __name__=='__main__':
    main()
