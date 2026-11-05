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
real = {'DEV-049-fr','DEV-051-fr','DEV-053-fr','DEV-055-fr'}
(out/'inputs.json').write_text(json.dumps(dict(pack=file_sha(pack_path),cases=file_sha(cases_path),generation_cases=sorted(real))),encoding='utf8')
with VerifiedPack(pack_path, [], developer_mode=True, allow_unsigned_development=True) as pack:
    encoder = GraniteEncoder(assets/'models/v1.3/granite')
    with host_server(assets,out,policy=GROUNDED_CAPPED) as backend, (out/'records.jsonl').open('x',encoding='utf8') as stream:
        for case in cases:
            if case['language'] != 'fr':
                continue
            query = Query(case['question'],'2026-11-03')
            pool, ambiguous = retrieve((pack,),query,encoder.encode(query.normalized),candidate_wise=True)
            top = pool[:4]
            record = dict(case=case['id'],question=query.raw,required=case['required_articles'],
                          top=[int(c.chunk['article']) for c in top], selected=[],generated=False)
            def fixed_order(items, *, chunk_cap,evidence_cap,prefill_cap,measure):
                keys = tuple(item.key for item in items)
                evidence,prefill = measure(keys)
                record.update(evidence_tokens=evidence,prefill_tokens=prefill)
                if len(keys)>chunk_cap or evidence>evidence_cap or prefill>prefill_cap:
                    raise RuntimeContractError('TOP4_OVER_BUDGET')
                return SelectionPlan(keys,(),tuple(dict.fromkeys(item.source for item in items)))
            try:
                if ambiguous or not top:
                    raise RuntimeContractError('AMBIGUOUS_OR_EMPTY')
                # Admission and ranking are bypassed for this diagnostic only.
                # Keep source validation and parent handling, and refuse any
                # expansion that would change the exact four retrieved chunks.
                from dataclasses import replace
                top = [replace(c,relevant=True) for c in top]
                with patch('product.packrag.prompt.select',fixed_order):
                    prompt = prepare(query,(pack.identity,),top,backend,GROUNDED_CAPPED)
                if tuple(c.origin_key for c in prompt.evidence)!=tuple(c.origin_key for c in top):
                    raise RuntimeContractError('PARENT_EXPANSION_CHANGED_CONTEXT')
                record['selected'] = record['top']
                record['state'] = 'PROMPT_READY'
                if case['id'] in real:
                    result = backend.generate(prompt)
                    texts = [r.text for r in prompt.representations]
                    verdict = validate_grounded(result.buffer,grounded_units(texts),query.raw,truncated=result.truncated)
                    record.update(generated=True, state=verdict.state, reason=verdict.reason, final=backend.last_final,
                                  sources=texts,timings=result.timings)
            except RuntimeContractError as exc:
                record['state'] = str(exc)
            stream.write(json.dumps(record,ensure_ascii=False)+'\n')
            stream.flush()
            if case['id'] in real:
                print(case['id'],record['top'],record['state'],flush=True)
