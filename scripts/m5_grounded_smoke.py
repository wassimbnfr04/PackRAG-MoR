"""Actual pinned-weight host walking smoke; synthetic knowledge, no Android."""
import argparse
import json
from pathlib import Path
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.developer_pack import build
from product.packrag.packs import VerifiedPack, SessionRegistry
from product.packrag.retrieval import Query
from product.packrag.runtime import PackRAG
from product.packrag.grounded_policy import GROUNDED, GROUNDED_OFF, GROUNDED_CAPPED
from scripts.m5_host_runtime import host_server
from scripts.m5_synthetic_pack import build_pack


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--assets-root', required=True, type=Path)
    parser.add_argument('--run', required=True, type=Path)
    parser.add_argument('--language', choices=['en','ar'], default='en')
    parser.add_argument('--reasoning', choices=['default','off','256'], default='default')
    args = parser.parse_args()
    run = args.run.resolve(); run.mkdir(parents=True, exist_ok=False)
    encoder = GraniteEncoder(args.assets_root / 'models/v1.3/granite')
    cases = [dict(id='isolating', title='Cobalt-Q sensor inspection', locator='isolation',
        text='Before inspecting the Cobalt-Q sensor, disconnect power and wait 12 minutes before opening the cover.',
        aliases=['Cobalt-Q'])]
    question = 'For a Cobalt-Q sensor inspection, what must I do before opening the cover?'
    if args.language == 'ar':
        cases=[dict(id='isolation',title='حساس مرجان',locator='فصل الطاقة',
            text='قبل فحص حساس مرجان، افصل الطاقة وانتظر ١٢ دقيقة قبل فتح الغطاء.',aliases=['مرجان'])]
        path,public,_=build_pack(run/'synthetic-pack',cases,encoder,language='ar')
        built={'path':path,'public_key':public}
        question='لفحص حساس مرجان، ماذا يجب أن أفعل قبل فتح الغطاء؟'
    else:
        built = build(run / 'synthetic-pack', cases, encoder)
    policy={'default':GROUNDED,'off':GROUNDED_OFF,'256':GROUNDED_CAPPED}[args.reasoning]
    with host_server(args.assets_root.resolve(), run, policy) as backend, VerifiedPack(built['path'], [built['public_key']], developer_mode=True) as pack:
        registry = SessionRegistry(); registry.activate(pack)
        result = PackRAG(registry, encoder, backend, policy).answer(Query(question, '2026-10-24'))
        record = dict(purpose='SYNTHETIC_ACTUAL_MODEL_WALKING_SMOKE_NOT_EXPERT_ACCURACY',
            script_sha256=file_sha(Path(__file__)), result=result, final_only=backend.last_final)
        (run / 'result.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(json.dumps(dict(state=result['state'], final_only=backend.last_final, timings=result['timings']), ensure_ascii=False), flush=True)
        if result['state'] != 'ANSWER_ACCEPTED':
            raise SystemExit('Walking smoke failed; preserve result and repair before dependent work')


if __name__ == '__main__':
    main()
