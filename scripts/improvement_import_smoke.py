"""Exactly one actual-model import smoke; separate from historical quality ledgers."""
import argparse
import json
from pathlib import Path
from product.packrag.config import LOCK, file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.developer_pack import build
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.runtime import PackRAG
from product.packrag.retrieval import Query
from product.packrag.generation_policy import QUOTES
from scripts.developer_import import prepare
from scripts.m5_host_runtime import host_server


def run(assets, output):
    output.mkdir(parents=True, exist_ok=False)
    question='What must I do before inspecting Cobalt-Q?'
    source='Disconnect Cobalt-Q from power before inspection.'
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    built=build(output/'fixture', [dict(id='repair',title='Cobalt-Q synthetic test manual',
        locator='inspection prerequisite',text=source,aliases=['Cobalt-Q'])], encoder)
    report=prepare(built['path'],output/'unsigned.kpack')
    calls=0
    frozen=dict(question=question,canonical_source=source,synthetic_content=True,
        actual_embeddings=True,actual_generation=True,model=LOCK['generator'],
        generation_profile=QUOTES.profile_id,import_audit=report,
        script_sha256=file_sha(Path(__file__)),purpose='Import integration; not domain expertise or model quality promotion')
    (output/'frozen.json').write_text(json.dumps(frozen,indent=2),encoding='utf8')
    with host_server(assets,output,policy=QUOTES) as backend, VerifiedPack(output/'unsigned.kpack',[],
            developer_mode=True,allow_unsigned_development=True) as pack:
        original=backend.request
        def request(endpoint,body=None):
            nonlocal calls
            if endpoint=='/completion':
                if calls:raise RuntimeError('Single-call smoke budget exceeded')
                calls+=1
                (output/'completion-request.json').write_text(json.dumps(dict(
                    native_calls=calls,generated_cap=body['n_predict'],prompt_tokens=len(body['prompt']),
                    temperature=body['temperature'],grammar_lazy=body.get('grammar_lazy')),
                    indent=2),encoding='utf8')
            return original(endpoint,body)
        backend.request=request
        registry=SessionRegistry();registry.activate(pack)
        result=PackRAG(registry,encoder,backend,QUOTES).answer(Query(question,'2026-10-27'))
        result.update(native_model_calls=calls,publisher_authenticated=False,
            import_trust_basis=pack.audit['trust_basis'],actual_final_only=backend.last_final,
            scope='One synthetic host integration case; no Android inference or independent quality approval')
        (output/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
        print(json.dumps({k:result.get(k) for k in ('state','answer','native_model_calls','publisher_authenticated')},ensure_ascii=False),flush=True)
        if calls!=1 or result['state']!='ANSWER_ACCEPTED':raise RuntimeError('Actual-model smoke did not produce an accepted answer; inspect saved result without automatic retry')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();run(args.assets_root.resolve(),args.out.resolve())
