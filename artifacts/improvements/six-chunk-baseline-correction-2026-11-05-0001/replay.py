"""Replay the latest six-chunk, 6,000-context comparison without completions."""

import csv
import json
from pathlib import Path
import sys
import tempfile

from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query, retrieve


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLDER = HERE.parent/'multipart-retrieval-benchmark-2026-11-04-0001'
DATA = OLDER/'run-0002'
GPU = ROOT/'artifacts/labour-pack/host-gpu-model-comparison-2026-11-04-0001'
sys.path.insert(0,str(GPU))
sys.path.insert(0,str(OLDER))
import gpu_run
import matched_run
import benchmark

scope_path = HERE.parent/'evidence-contract-research-2026-11-04-0001/scope_probe.py'
sys.path.insert(0,str(scope_path.parent))
import scope_probe


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path, value):
    with path.open('x',encoding='utf8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def prefixes(rows, limit, dataset):
    if dataset=='labour' and limit == 6:
        return matched_run.evidence_prefixes(rows)
    def group_key(row):
        if dataset=='labour':
            return row['source_id']
        parent=row.get('parent_section_id')
        return (row['source_id'],parent) if parent else ('chunk',row['chunk_id'])
    result = [[]]
    for parent in dict.fromkeys(group_key(row) for row in rows):
        group = [row for row in rows if group_key(row)==parent]
        if len(result[-1])+len(group)>limit:
            break
        result.append(result[-1]+group)
    return result


def messages(question, rows, dataset):
    if dataset=='labour':
        return matched_run.messages(question,rows)
    evidence='\n\n'.join(f"[S{i}] {row['source_title']} — {row['locator']}\n{row['canonical_text']}"
                         for i,row in enumerate(rows,1))
    return [dict(role='system',content=gpu_run.SYSTEM),
            dict(role='user',content=f'Question:\n{question}\n\nEvidence:\n{evidence}')]


def pack(question, rows, dataset, client, limit=6):
    for selected in reversed(prefixes(rows,limit,dataset)):
        prompt=client.request('/apply-template',dict(messages=messages(question,selected,dataset)))['prompt']
        count=len(client.tokens(prompt,True))
        if count<=gpu_run.ASSETS['budget']['max_prefill']:
            from hashlib import sha256
            return dict(ids=[row['chunk_id'] for row in selected],prompt_tokens=count,
                        prompt_sha256=sha256(prompt.encode()).hexdigest(),
                        output_cap=gpu_run.CONTEXT-gpu_run.ASSETS['budget']['boundary_margin']-count,
                        evidence=[dict(id=row['chunk_id'],text=row['canonical_text']) for row in selected])
    raise RuntimeError('QUESTION_EXCEEDS_PREFILL')


def count(targets, values):
    return sum(bool(set(group).intersection(values)) for group in targets)


def main():
    run=HERE/'run-0002'
    run.mkdir()
    (run/'scratch').mkdir()
    tempfile.tempdir=str(run/'scratch')
    paths={
        'labour':(ROOT/'export/labour-code-L3-android-dev-0001.kpack',None),
        'repair':(ROOT/'artifacts/v1.3/m4/repair-skills-prepared-0001/repair-skills.kpack',
                  ROOT/'artifacts/v1.3/m4/repair-skills-prepared-0001/public-key.raw'),
        'software':(HERE.parent/'cross-domain-retrieval-2026-11-04-0001/run-0003/software-reference.kpack',
                    HERE.parent/'cross-domain-retrieval-2026-11-04-0001/run-0003/software-reference-public-key.raw'),
        'repair_stress':(DATA/'repair-stress.kpack',DATA/'repair-stress-public-key.raw'),
    }
    pinned=[Path(__file__),GPU/'gpu_run.py',GPU/'matched_run.py',GPU/'matched-plan.json',
            gpu_run.PREP/'assets.json',gpu_run.PREP/'system-prompt.txt',OLDER/'benchmark.py',scope_path]
    pinned += [path for pair in paths.values() for path in pair if path]
    pinned += [DATA/f'{name}-cases.json' for name in paths]
    frozen={str(path.relative_to(ROOT)):file_sha(path) for path in pinned}
    dump(run/'frozen.json',dict(inputs=frozen,context=6000,max_prefill=2400,max_chunks=6,
         boundary_margin=16,final_reserve=1024,completions=0,as_of='2026-11-04',
         selection='latest exact law article grouping; other fields explicit parent groups or singleton chunks; longest fitting prefix',
         four_chunk_arm='same template and 2400 prefill, four chunks',
         nonlaw_rendering='canonical title and locator instead of Article label'))
    history={row['case']:row for row in read(GPU/'matched-plan.json')}
    fixture=read(DATA/'frozen.json')['new_repair_sources']
    device_by_source={row['source']:row['device'] for row in fixture}
    encoder=GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    summary={}
    all_records=[]
    gpu_run.OUT=run
    with gpu_run.server('lfm25','tokenizer') as (client,directory):
        request=client.request
        endpoints={}

        def tokenizer_only(route,body=None,timeout=240):
            if route not in ('/apply-template','/tokenize'):
                raise RuntimeError('COMPLETION_FORBIDDEN')
            endpoints[route]=endpoints.get(route,0)+1
            return request(route,body,timeout)

        client.request=tokenizer_only
        for name,(path,key) in paths.items():
            records=[]
            with VerifiedPack(path,[key.read_bytes()] if key else [],developer_mode=True,
                              allow_unsigned_development=key is None) as verified:
                index=benchmark.term_index(verified)
                for case in read(DATA/f'{name}-cases.json'):
                    query=Query(case['question'],'2026-11-04')
                    vector=encoder.encode(query.normalized)
                    ranked,ambiguous=retrieve((verified,),query,vector,candidate_wise=True)
                    assert not ambiguous
                    assert [row.chunk['chunk_id'] for row in ranked]==case['stage_ids']['shortlist'],case['id']
                    rows=[row.chunk for row in ranked]
                    baseline=pack(query.raw,rows,name,client)
                    four=pack(query.raw,rows,name,client,4)
                    replay_match=None
                    if name=='labour':
                        original=history[case['id']]
                        expected=original['prompts']['lfm25']
                        assert baseline['ids']==[row['chunk_id'] for row in original['evidence']],case['id']
                        assert baseline['prompt_tokens']==expected['tokens'],case['id']
                        assert baseline['prompt_sha256']==expected['sha256'],case['id']
                        replay_match=True
                    order,parts=benchmark.coverage_order(query,ranked,index)
                    ordered={row.origin_key:row.chunk for row in ranked}
                    pilot=pack(query.raw,[ordered[key] for key in order],name,client) if order else baseline
                    arms=dict(six=baseline,four_same_prefill=four,selector_six=pilot)
                    if name=='repair_stress':
                        devices,state=scope_probe.identify(query.raw,set(device_by_source.values()))
                        allowed={row['chunk_id'] for row in verified.chunks if device_by_source[row['source_id']] in devices}
                        scoped,_=retrieve((scope_probe.ScopedPack(verified,allowed),),query,vector,candidate_wise=True) if allowed else ([],False)
                        arms['scoped_six']=pack(query.raw,[row.chunk for row in scoped],name,client)
                    targets=case['requirements']
                    record=dict(id=case['id'],cohort=name,question=query.raw,requirements=targets,
                                previous_four=case['stage_ids']['rank_prompt'],parts=parts,replay_match=replay_match,
                                arms=arms,counts={arm:count(targets,result['ids']) for arm,result in arms.items()},
                                recall4=case['counts']['top4']/len(targets) if targets else None,
                                recall6=count(targets,[row['chunk_id'] for row in rows[:6]])/len(targets) if targets else None)
                    if name=='repair_stress':
                        expected_devices={device_by_source[verified.by_id[key]['source_id']] for group in targets for key in group}
                        record['wrong_device']={arm:[key for key in result['ids']
                            if expected_devices and device_by_source[verified.by_id[key]['source_id']] not in expected_devices]
                            for arm,result in arms.items()}
                    records.append(record)
                dump(run/f'{name}-cases.json',records)
                supported=[row for row in records if row['requirements']]
                multiple=[row for row in supported if len(row['requirements'])>1]
                def complete(row,arm):
                    return row['counts'][arm]==len(row['requirements'])
                summary[name]=dict(questions=len(records),supported=len(supported),multiple=len(multiple),
                    recall4=sum(row['recall4'] for row in supported)/len(supported),
                    recall6=sum(row['recall6'] for row in supported)/len(supported),
                    complete={arm:sum(complete(row,arm) for row in supported) for arm in records[0]['arms']},
                    complete_multiple={arm:sum(complete(row,arm) for row in multiple) for arm in records[0]['arms']},
                    original_four_complete=sum(count(row['requirements'],row['previous_four'])==len(row['requirements']) for row in supported),
                    selector_gains=[row['id'] for row in supported if complete(row,'selector_six') and not complete(row,'six')],
                    selector_losses=[row['id'] for row in supported if complete(row,'six') and not complete(row,'selector_six')],
                    six_vs_four_gains=[row['id'] for row in supported if complete(row,'six') and not complete(row,'four_same_prefill')],
                    six_vs_four_losses=[row['id'] for row in supported if complete(row,'four_same_prefill') and not complete(row,'six')],
                    wrong_device={arm:sum(bool(row.get('wrong_device',{}).get(arm)) for row in supported) for arm in records[0]['arms']})
                all_records.extend(records)
                print(name,json.dumps(summary[name]),flush=True)
    assert all(file_sha(ROOT/name)==digest for name,digest in frozen.items())
    dump(run/'summary.json',dict(cohorts=summary,endpoints=endpoints,completions=0,
                              latest_law_prompts_reproduced=sum(row['replay_match'] is True for row in all_records)))
    with (run/'case-audit.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=('cohort','id','question','required','four_same_prefill','six','selector_six','scoped_six','prompt_tokens_six'))
        writer.writeheader()
        for row in all_records:
            writer.writerow(dict(cohort=row['cohort'],id=row['id'],question=row['question'],required=len(row['requirements']),
                **{arm:row['counts'].get(arm) for arm in ('four_same_prefill','six','selector_six','scoped_six')},
                prompt_tokens_six=row['arms']['six']['prompt_tokens']))


if __name__=='__main__':
    main()
