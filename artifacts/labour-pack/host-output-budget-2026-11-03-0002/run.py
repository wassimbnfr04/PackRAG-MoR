import json, tempfile
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_policy import grounded_units
from product.packrag.grounded_v2 import GROUNDED_V2, validate
from product.packrag.packs import SessionRegistry, VerifiedPack
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import AR_RETRIEVAL
from product.packrag.runtime import PackRAG
from product.packrag.generator_api import Generated
from scripts import m5_host_runtime as host

out = Path(__file__).resolve().parent
tempfile.tempdir = str(out)
assets = Path.cwd().parent
data = json.loads(Path('artifacts/m5b/small-product-questions-0001/dataset.json').read_text(encoding='utf8'))
case = next(r for r in data['cases'] if r['id']=='P07')
old = next(r for r in map(json.loads,Path('artifacts/m5b/small-product-run-0001/records.jsonl').read_text(encoding='utf8').splitlines())
           if r['case']=='P07' and r.get('result'))
spawn = host.subprocess.Popen
def start(argv, **kwargs):
    argv = list(argv)
    argv[argv.index('-c')+1] = '6144'
    (out/'actual-server-command.json').write_text(json.dumps(argv),encoding='utf8')
    return spawn(argv, **kwargs)

with VerifiedPack(Path(data['pack_path']),[Path(data['public_key_path']).read_bytes()],developer_mode=True) as pack:
    registry = SessionRegistry()
    registry.activate(pack)
    encoder = GraniteEncoder(assets/'models/v1.3/granite')
    with patch('scripts.m5_host_runtime.subprocess.Popen', start), host.host_server(assets,out,policy=GROUNDED_V2) as backend:
        captured = []
        def capture(prompt):
            captured.append(prompt)
            return Generated('private</think>INSUFFICIENT_EVIDENCE',False,(),{})
        query = Query(case['question'],'2021-02-09','MA')
        with patch.object(backend,'generate',capture):
            result = PackRAG(registry,encoder,backend,GROUNDED_V2,retrieval_policy=AR_RETRIEVAL).answer(query)
        prompt, = captured
        sources = [r.text for r in prompt.representations]
        assert sources == [r['text'] for r in old['selected_evidence']]
        request = backend.request
        cap = 1536
        def completion(endpoint, body=None):
            if endpoint=='/completion':
                body = dict(body,n_predict=cap)
                assert len(body['prompt']) + cap < 6144
            return request(endpoint,body)
        backend.request = completion
        row = dict(case='P07',question=query.raw,sources=sources,prefill=len(prompt.tokens),
                   prompt_sha256=sha256(json.dumps(prompt.tokens).encode()).hexdigest(),trials=[])
        for cap in (1536,4096):
            generated = backend.generate(prompt)
            verdict = validate(generated.buffer,grounded_units(sources),query.raw,truncated=generated.truncated,policy=GROUNDED_V2)
            row['trials'].append(dict(cap=cap,state=verdict.state,reason=verdict.reason,
                                      final=backend.last_final,timings=generated.timings))
            (out/'P07.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf8')
            print(cap,verdict.state,len(generated.emitted_tokens),flush=True)
