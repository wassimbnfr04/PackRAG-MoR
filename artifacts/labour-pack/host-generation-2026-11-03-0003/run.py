import json, zipfile, tempfile
from pathlib import Path
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.generation_policy import QUOTES
from product.packrag.packs import SessionRegistry, VerifiedPack
from product.packrag.runtime import PackRAG
from product.packrag.admission import AdmissionProfile
from product.packrag.retrieval import Query
from scripts.m5_host_runtime import host_server
from kpack_builder.core import canonical
out=Path('artifacts/labour-pack/host-generation-2026-11-03-0003')
tempfile.tempdir=str(out.resolve())
assets=Path.cwd().parent
src=Path('export/labour-code-L3-android-dev-0001.kpack')
pack_path=out/'labour-code-l3-schema-1.0.kpack'
with zipfile.ZipFile(src) as original, zipfile.ZipFile(pack_path,'x') as target:
    manifest=json.loads(original.read('manifest.json'))
    manifest.update(schema_version='1.0',version='0.1.1',generator_compatibility=dict(core_api='1.x',preferred_generator_language='en',neural_cache_required=False))
    for name in original.namelist():
        target.writestr(name,canonical(manifest) if name=='manifest.json' else original.read(name))
cases=[('explicit','Selon l’article 152, quelle est la durée du congé de maternité ?',[152]),
       ('natural','Après combien de temps dans la même entreprise un salarié en CDI a-t-il droit à l’indemnité de licenciement ?',[52]),
       ('compound','Quelles sont la condition d’ancienneté et les tranches du barème de l’indemnité de licenciement en CDI ?',[52,53]),
       ('unsupported','Quel est le code Wi-Fi du bâtiment du ministère ? ',[])]
(out/'inputs.json').write_text(json.dumps(dict(cases=cases,pack_sha256=file_sha(pack_path),source_sha256=file_sha(src),profile=QUOTES.profile_id,admission='FOCUSED'),ensure_ascii=False,indent=2),encoding='utf8')
with VerifiedPack(pack_path,[],developer_mode=True,allow_unsigned_development=True) as pack:
    print('Pack validated',len(pack.chunks),flush=True)
    registry=SessionRegistry()
    registry.activate(pack)
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    with host_server(assets,out,policy=QUOTES) as backend, (out/'records.jsonl').open('x',encoding='utf8') as results:
        rag=PackRAG(registry,encoder,backend,QUOTES,admission_profile=AdmissionProfile.FOCUSED)
        for label,question,required in cases:
            backend.last_final=None
            backend.last_prompt=None
            record=rag.answer(Query(question,'2026-11-03'))
            record.update(case=label,required_articles=required,final_only=backend.last_final,generated=backend.last_prompt is not None)
            for row in record['selected']:
                chunk=pack.by_id[row['chunk_id']]
                row.update(article=chunk['article'],canonical_text=chunk['canonical_text'])
            for row in record['candidates']:
                row['article']=pack.by_id[row['chunk_id']]['article']
            results.write(json.dumps(record,ensure_ascii=False)+'\n')
            results.flush()
            print(label,record['state'],[(r['article'],r['id']) for r in record['selected']],flush=True)

