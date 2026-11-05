import json, tempfile
from pathlib import Path
from unittest.mock import patch
from product.packrag.config import RuntimeContractError, file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_policy import GROUNDED_CAPPED, grounded_units
from product.packrag.grounded_validation import validate_grounded
from product.packrag.packs import VerifiedPack
from product.packrag.prompt import prepare
from product.packrag.retrieval import Query, retrieve
from product.packrag.selection import SelectionPlan
from scripts.m5_host_runtime import host_server

out = Path(__file__).resolve().parent
tempfile.tempdir = str(out)
assets = Path.cwd().parent
pack_path = Path('export/labour-code-L3-android-dev-0001.kpack')
cases_path = Path('corpus/labour-code/evaluation/dev-0002/dev.jsonl')
cases = [json.loads(line) for line in cases_path.read_text(encoding='utf8').splitlines()]
real = {'DEV-051-fr','DEV-053-fr'}
(out/'inputs.json').write_text(json.dumps(dict(pack=file_sha(pack_path),cases=file_sha(cases_path),generation_cases=sorted(real))),encoding='utf8')
with VerifiedPack(pack_path, [], developer_mode=True, allow_unsigned_development=True) as pack:
    encoder = GraniteEncoder(assets/'models/v1.3/granite')
    import scripts.m5_host_runtime as host_runtime
    spawn = host_runtime.subprocess.Popen
    def start_larger_server(argv, **kwargs):
        argv = list(argv)
        argv[argv.index('-c')+1] = '6144'
        (out/'actual-server-command.json').write_text(json.dumps(argv),encoding='utf8')
        return spawn(argv, **kwargs)
    with patch('scripts.m5_host_runtime.subprocess.Popen', start_larger_server), host_server(assets,out,policy=GROUNDED_CAPPED) as backend, (out/'records.jsonl').open('x',encoding='utf8') as stream:
        from dataclasses import replace
        import inspect
        from product.packrag import grounded_policy
        local = dict(vars(grounded_policy))
        for fn in (grounded_units, grounded_policy.grounded_grammar):
            source = inspect.getsource(fn).replace('len(texts) <= 4','len(texts) <= 6')
            source = source.replace('len(sources) > 4','len(sources) > 6')
            source = source.replace('range(1,len(sources)+1)','range(1,min(4,len(sources))+1)')
            exec(source, local)
        grounded_units = local['grounded_units']
        grammar = local['grounded_grammar']
        prior = out.parent/'host-joint-budget-2026-11-03-0001/records.jsonl'
        for line in prior.read_text(encoding='utf8').splitlines():
            stream.write(line+'\n')
        stream.flush()
        from product.packrag.config import PROFILE
        for case in cases:
            if case['id'] not in real:
                continue
            query = Query(case['question'],'2026-11-03')
            pool, ambiguous = retrieve((pack,),query,encoder.encode(query.normalized),candidate_wise=True)
            assert not ambiguous
            for k,prefill_cap,evidence_cap in ((4,1536,1200),(6,2560,2100)):
                if case['id']=='DEV-051-fr' and k==4:
                    continue
                top = [replace(c,relevant=True) for c in pool[:k]]
                def fixed(items, *, chunk_cap,evidence_cap,prefill_cap,measure):
                    keys = tuple(item.key for item in items)
                    ev, pf = measure(keys)
                    assert len(keys)<=chunk_cap and ev<=evidence_cap and pf<=prefill_cap,(ev,pf)
                    return SelectionPlan(keys,(),tuple(dict.fromkeys(i.source for i in items)))
                profile = dict(PROFILE,max_evidence_chunks=k,prefill_tokens_cap=prefill_cap,max_evidence_tokens_cap=evidence_cap)
                with patch('product.packrag.prompt.PROFILE',profile), patch('product.packrag.prompt.select',fixed), patch('product.packrag.prompt.grounded_units',grounded_units):
                    prompt = prepare(query,(pack.identity,),top,backend,GROUNDED_CAPPED)
                assert [c.origin_key for c in prompt.evidence]==[c.origin_key for c in top]
                texts = [r.text for r in prompt.representations]
                units = grounded_units(texts)
                closing, = backend.tokenize('</think>',add_special=False)
                for reasoning in (256,512,1024):
                    result = backend.request('/completion',dict(prompt=list(prompt.tokens),n_predict=1536,
                        stream=False,samplers=['temperature'],temperature=0,top_p=1,seed=0,
                        repeat_penalty=1,cache_prompt=False,return_tokens=True,grammar=grammar(units),
                        grammar_lazy=True,grammar_triggers=[dict(type=0,value='</think>',token=closing)],
                        reasoning_budget_tokens=reasoning,reasoning_budget_start_tag='<think>',
                        reasoning_budget_end_tags=['</think>'],reasoning_budget_message='',generation_prompt='<think>'))
                    ids = result['tokens']
                    part = ids.index(closing)+1 if closing in ids else None
                    assert len(ids)<=1536 and (part is None or part<=reasoning+4)
                    content = result['content']
                    final = content.split('</think>',1)[1].strip() if content.count('</think>')==1 else None
                    verdict = validate_grounded(content,units,query.raw,truncated=result['truncated'] or result['stop_type']=='limit')
                    row = dict(case=case['id'],question=query.raw,k=k,reasoning_cap=reasoning,reasoning=part,emitted=len(ids),
                        prefill=len(prompt.tokens),evidence=prompt.evidence_tokens,articles=[int(c.chunk['article']) for c in top],
                        required=case['required_articles'],sources=texts,final=final,state=verdict.state,reason=verdict.reason,
                        timings=result['timings'],stop=result['stop_type'])
                    stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                    stream.flush()
                    print(case['id'],k,reasoning,row['state'],len(ids),flush=True)

