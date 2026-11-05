import json, zipfile, tempfile
from pathlib import Path
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.grounded_policy import GROUNDED_CAPPED as QUOTES
from product.packrag.packs import SessionRegistry, VerifiedPack
from product.packrag.runtime import PackRAG
from product.packrag.admission import AdmissionProfile
from product.packrag.retrieval import Query
from scripts.m5_host_runtime import host_server
from kpack_builder.core import canonical
out=Path('artifacts/labour-pack/host-coverage-2026-11-03-0001')
tempfile.tempdir=str(out.resolve())
assets=Path.cwd().parent
src=Path('export/labour-code-L3-android-dev-0001.kpack')
pack_path=src
rows = [json.loads(line) for line in Path('corpus/labour-code/evaluation/dev-0002/dev.jsonl').read_text(encoding='utf8').splitlines()]
cases = [(r['id'],r['question'],r['required_articles']) for r in rows if r['language']=='fr']
generation_cases = {'DEV-051-fr','DEV-049-fr','DEV-053-fr','DEV-055-fr'}
from dataclasses import replace
class Probe:
    def __init__(self, backend, generate):
        self.backend=backend
        self.enabled=generate
    def __getattr__(self,name):
        return getattr(self.backend,name)
    def generate(self,prompt):
        if self.enabled:
            return self.backend.generate(prompt)
        from product.packrag.generator_api import Generated
        return Generated('private</think>INSUFFICIENT_EVIDENCE',False,(),{})

(out/'inputs.json').write_text(json.dumps(dict(cases=cases,pack_sha256=file_sha(pack_path),source_sha256=file_sha(src),profile=QUOTES.profile_id,profiles=['v2','v3'],generation_cases=sorted(generation_cases)),ensure_ascii=False,indent=2),encoding='utf8')
with VerifiedPack(pack_path,[],developer_mode=True,allow_unsigned_development=True) as pack:
    print('Pack validated',len(pack.chunks),flush=True)
    registry=SessionRegistry()
    registry.activate(pack)
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    with host_server(assets,out,policy=QUOTES) as backend, (out/'records.jsonl').open('x',encoding='utf8') as results:
        for revision in ('v2','v3'):
            for label,question,required in cases:
                backend.last_final=None
                backend.last_prompt=None
                profile=AdmissionProfile('development-coverage-context-'+revision)
                rag=PackRAG(registry,encoder,Probe(backend,revision=='v3' and label in generation_cases),QUOTES,admission_profile=profile,allow_development_context=True)
                record=rag.answer(Query(question,'2026-11-03'))
                record.update(revision=revision,case=label,required_articles=required,final_only=backend.last_final,generated=backend.last_prompt is not None)
                for row in record['selected']:
                    chunk=pack.by_id[row['chunk_id']]
                    row.update(article=chunk['article'],canonical_text=chunk['canonical_text'])
                record['pool_articles']=[pack.by_id[c['chunk_id']]['article'] for c in record.get('development_context',{}).get('retrieval_pool',[])]
                for row in record['candidates']:
                    row['article']=pack.by_id[row['chunk_id']]['article']
                results.write(json.dumps(record,ensure_ascii=False)+'\n')
                results.flush()
                print(revision,label,record['state'],[(r['article'],r['id']) for r in record['selected']],flush=True)
    
    
    
    
