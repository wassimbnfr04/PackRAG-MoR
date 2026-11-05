import json, tempfile
from pathlib import Path
from unittest.mock import patch
from product.packrag.config import PROFILE, RuntimeContractError, file_sha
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
def french(category):
    return [r for r in cases if r['language']=='fr' and r['category']==category]
direct = french('direct')[::4][:6]
hard = french('compound') + french('exception')[::3][:4] + french('penalty')[:1]
unsupported = french('unanswerable')
partial = [
    dict(id='PART-01-fr', question="Quelle est la durée du congé de maternité, et quel montant exact me versera mon employeur si je ne vous donne aucun détail sur mon salaire ou mon contrat ?", required_articles=[152]),
    dict(id='PART-02-fr', question="Quel délai le code prévoit-il pour contester le licenciement devant le tribunal, et à quelle date expire mon délai si je ne vous donne pas la date de réception de la décision ?", required_articles=[65]),
]
cases = direct + hard + partial + unsupported
assert len(cases)==24 and len({r['id'] for r in cases})==24
real = {r['id'] for r in cases}
hard_ids = {r['id'] for r in hard}
(out/'frozen-cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2),encoding='utf8')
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
        for case in cases:
            if case['id'] not in real:
                continue
            query = Query(case['question'],'2026-11-03')
            pool, ambiguous = retrieve((pack,),query,encoder.encode(query.normalized),candidate_wise=True)
            if ambiguous or not pool:
                stream.write(json.dumps(dict(case=case['id'],state='AMBIGUOUS_OR_EMPTY'))+'\n')
                stream.flush()
                continue
            variants = [(4,1536,1200,256,1536)]
            if case['id'] in hard_ids:
                variants += [(6,2560,2100,512,1536),(6,2560,2100,512,3072)]
            previous_stop = None
            for k,prefill_cap,evidence_cap,reasoning_budget,output_cap in variants:
                if output_cap > 1536 and previous_stop != 'limit':
                    continue
                top = [replace(c,relevant=True) for c in pool[:k]]
                def fixed(items, *, chunk_cap,evidence_cap,prefill_cap,measure):
                    keys = tuple(item.key for item in items)
                    ev, pf = measure(keys)
                    while keys and (ev>evidence_cap or pf>prefill_cap):
                        keys = keys[:-1]
                        ev, pf = measure(keys)
                    assert keys and len(keys)<=chunk_cap
                    return SelectionPlan(keys,(),tuple(dict.fromkeys(i.source for i in items)))
                profile = dict(PROFILE,max_evidence_chunks=k,prefill_tokens_cap=prefill_cap,max_evidence_tokens_cap=evidence_cap)
                try:
                    with patch('product.packrag.prompt.PROFILE',profile), patch('product.packrag.prompt.select',fixed), patch('product.packrag.prompt.grounded_units',grounded_units):
                        prompt = prepare(query,(pack.identity,),top,backend,GROUNDED_CAPPED)
                    selected = list(prompt.evidence)
                    texts = [r.text for r in prompt.representations]
                    units = grounded_units(texts)
                    closing, = backend.tokenize('</think>',add_special=False)
                    for reasoning in (reasoning_budget,):
                        result = backend.request('/completion',dict(prompt=list(prompt.tokens),n_predict=output_cap,
                            stream=False,samplers=['temperature'],temperature=0,top_p=1,seed=0,
                            repeat_penalty=1,cache_prompt=False,return_tokens=True,grammar=grammar(units),
                            grammar_lazy=True,grammar_triggers=[dict(type=0,value='</think>',token=closing)],
                            reasoning_budget_tokens=reasoning,reasoning_budget_start_tag='<think>',
                            reasoning_budget_end_tags=['</think>'],reasoning_budget_message='',generation_prompt='<think>'))
                        previous_stop = result['stop_type']
                        ids = result['tokens']
                        part = ids.index(closing)+1 if closing in ids else None
                        assert len(ids)<=output_cap and (part is None or part<=reasoning+4)
                        content = result['content']
                        final = content.split('</think>',1)[1].strip() if content.count('</think>')==1 else None
                        verdict = validate_grounded(content,units,query.raw,truncated=result['truncated'] or result['stop_type']=='limit')
                        row = dict(case=case['id'],question=query.raw,k=k,reasoning_cap=reasoning,output_cap=output_cap,reasoning=part,emitted=len(ids),
                            prefill=len(prompt.tokens),evidence=prompt.evidence_tokens,articles=[int(c.chunk['article']) for c in selected],
                            required=case['required_articles'],sources=texts,final=final,state=verdict.state,reason=verdict.reason,
                            timings=result['timings'],stop=result['stop_type'])
                        stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                        stream.flush()
                        print(case['id'],k,reasoning,row['state'],len(ids),flush=True)
                except RuntimeContractError as error:
                    stream.write(json.dumps(dict(case=case['id'],k=k,reasoning_cap=reasoning_budget,output_cap=output_cap,state=str(error)))+'\n')
                    stream.flush()
                    print(case['id'],k,str(error),flush=True)
