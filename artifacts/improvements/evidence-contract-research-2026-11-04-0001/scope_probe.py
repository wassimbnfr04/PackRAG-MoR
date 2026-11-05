"""Development replay using fictional device metadata and the real retriever."""

from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import re
import tempfile

from product.packrag.config import RuntimeContractError, file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.evidence import capture_origin
from product.packrag.grounded_policy import GROUNDED
from product.packrag.normalization import normalize
from product.packrag.packs import VerifiedPack
from product.packrag.prompt import prepare
from product.packrag.query_unicode import contains_alias
from product.packrag.retrieval import Candidate, Query, eligible, retrieve
from scripts.m5_host_runtime import host_server


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent/'multipart-retrieval-benchmark-2026-11-04-0001/run-0002'
DAY = '2026-11-04'
CONTROLS = {
    'SC-01': ('How do I verify the Vela P40R after service?', ['Vela P40R'], 'MATCHED'),
    'SC-02': ('How do I verify the Vela P40RX after service?', [], 'UNKNOWN'),
    'SC-03': ('What cartridge fits the Noro P41 alongside the Vela P40?', ['Vela P40'], 'MIXED_UNKNOWN'),
    'SC-04': ('How can I clean the P40 cover?', [], 'UNSPECIFIED'),
    'SC-05': ('For a Noro P40R and a Vela P40, show both startup checks.', ['Noro P40R','Vela P40'], 'MATCHED'),
    'SC-06': ('How do I clean a pump cover?', [], 'UNSPECIFIED'),
}
# This is the fictional catalog's explicit namespace declaration. It applies
# solely to this fixture and is not a generic model-number heuristic.
CATALOG_IDS = re.compile(r'\b(?:vela|noro) p[0-9]+[a-z]*\b')


class ScopedPack:
    def __init__(self, pack, allowed):
        self.pack = pack
        self.chunks = tuple(row for row in pack.chunks if row['chunk_id'] in allowed)

    def __getattr__(self, name):
        return getattr(self.pack, name)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def identify(question, catalog):
    normalized = normalize(question)
    known = sorted(device for device in catalog if contains_alias(normalized, normalize(device)))
    unknown = sorted(set(CATALOG_IDS.findall(normalized)) - {normalize(device) for device in known})
    if unknown:
        return known, 'MIXED_UNKNOWN' if known else 'UNKNOWN'
    return known, 'MATCHED' if known else 'UNSPECIFIED'


def pack_ids(pack, candidates, query, backend, required=None):
    if not candidates:
        return [], 'EMPTY'
    try:
        prompt = prepare(query, (pack.identity,), [replace(item,relevant=True) for item in candidates], backend,
                         GROUNDED, required_by_origin=required)
    except RuntimeContractError as error:
        return [], str(error)
    return [item.chunk['chunk_id'] for item in prompt.evidence], 'PACKED'


def companion_probe(pack, candidates, roots, links, query, backend):
    by_id = {item.chunk['chunk_id']:item for item in candidates}
    required = {}
    for root in roots:
        companion = links.get(root)
        if companion is None:
            continue
        row = pack.by_id[companion]
        assert eligible(row, query)
        if companion not in by_id:
            fetched = Candidate(pack,row,False,None,None,0.,0.,origins=(pack.identity,))
            by_id[companion] = replace(fetched, final_rank=len(by_id)+1, origin_records=(capture_origin(fetched),))
        required[by_id[root].origin_key] = ((row['sha256_original'],row['text_sha256']),)
    selected, state = pack_ids(pack, list(by_id.values()), query, backend, required)
    # The production packer protects mandatory bundles but may reject the
    # entire prompt rather than eject an earlier, optional selection.
    assert all(root not in selected or companion in selected for root,companion in links.items()
               if root in roots), selected
    return selected, state, len(required)


def complete(targets, ids):
    return all(set(group).intersection(ids) for group in targets)


def main():
    run = HERE/'run-0001'
    run.mkdir()
    scratch = run/'scratch'
    scratch.mkdir()
    tempfile.tempdir = str(scratch)
    prior = read(PRIOR/'repair_stress-cases.json')
    fixture = read(PRIOR/'frozen.json')['new_repair_sources']
    path = PRIOR/'repair-stress.kpack'
    key = PRIOR/'repair-stress-public-key.raw'
    inputs = [Path(__file__), path, key, PRIOR/'repair_stress-cases.json', PRIOR/'frozen.json']
    write(run/'frozen.json', dict(inputs={p.name:file_sha(p) for p in inputs}, controls=CONTROLS,
                                namespace=CATALOG_IDS.pattern, completions=0))
    encoder = GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    records = []
    with VerifiedPack(path,[key.read_bytes()],developer_mode=True) as pack, host_server(ROOT.parent,run,policy=GROUNDED) as backend:
        request = backend.request

        def tokenize_only(endpoint, body=None):
            if endpoint not in ('/apply-template','/tokenize'):
                raise RuntimeError('COMPLETION_FORBIDDEN')
            return request(endpoint,body)

        backend.request = tokenize_only
        lookup = {(row['source_id'],row['locator']):row['chunk_id'] for row in pack.chunks}
        device_by_id = {lookup[(row['source'],row['locator'])]:row['device'] for row in fixture}
        by_book = {(row['device'],row['locator']):lookup[(row['source'],row['locator'])] for row in fixture}
        catalog = set(device_by_id.values())
        links = {by_book[(device,'cartridge')]:by_book[(device,'isolate')] for device in catalog}
        for id_,(text,known,state) in CONTROLS.items():
            assert identify(text,catalog) == (known,state), id_
        for case in prior:
            query = Query(case['question'],DAY)
            vector = encoder.encode(query.normalized)
            original, ambiguous = retrieve((pack,),query,vector,candidate_wise=True)
            assert not ambiguous and [item.chunk['chunk_id'] for item in original] == case['stage_ids']['shortlist']
            baseline = case['stage_ids']['rank_prompt']
            devices,status = identify(query.raw,catalog)
            assert status != 'UNSPECIFIED', case['id']
            allowed = {key for key,device in device_by_id.items() if device in devices}
            post = [item for item in original if item.chunk['chunk_id'] in allowed]
            pre, ambiguous = retrieve((ScopedPack(pack,allowed),),query,vector,candidate_wise=True) if allowed else ([],False)
            assert not ambiguous
            post_ids,post_state = pack_ids(pack,post,query,backend)
            pre_ids,pre_state = pack_ids(pack,pre,query,backend)
            assert set(post_ids+pre_ids) <= allowed
            link_ids,link_state,link_count = companion_probe(pack,pre,pre_ids,links,query,backend)
            assert set(link_ids)<=allowed
            results = dict(baseline=baseline,postfilter=post_ids,prefilter=pre_ids,eager_links=link_ids)
            records.append(dict(id=case['id'],question=query.raw,kind=case['kind'],requirements=case['requirements'],
                                scope=devices,scope_state=status,results=results,post_state=post_state,
                                pre_state=pre_state,link_state=link_state,link_count=link_count,
                                wrong_scope={arm:sorted(set(device_by_id[k] for k in keys if k not in allowed))
                                             for arm,keys in results.items()}))
    arms = ('baseline','postfilter','prefilter','eager_links')
    supported = [row for row in records if row['requirements']]
    summary = {arm:dict(complete=sum(complete(row['requirements'],row['results'][arm]) for row in supported),
                        multiple=sum(complete(row['requirements'],row['results'][arm]) for row in supported if len(row['requirements'])>1),
                        wrong_scope=sum(bool(row['wrong_scope'][arm]) for row in supported),
                        unsupported_prompts=sum(bool(row['results'][arm]) for row in records if not row['requirements'])) for arm in arms}
    write(run/'records.json', records)
    write(run/'summary.json',dict(arms=summary,link_states=dict(Counter(row['link_state'] for row in records)),controls=len(CONTROLS)))
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
