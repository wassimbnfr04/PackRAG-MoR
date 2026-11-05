"""Compare already-built search layers on the frozen questions, without generation."""
from pathlib import Path
import tempfile
import zipfile

from kpack_builder.labour.enriched import open_rich
from kpack_builder.labour.evaluation import load_data, retrieve as retrieve_layer
from product.packrag.embedding import GraniteEncoder
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Query

from trace import OUT, ROOT, PACK, PREP, dump, rows, sha


def main():
    tempfile.tempdir=str(OUT)
    corpus=ROOT/'corpus/labour-code'
    layers=corpus/'compiled/layers-0002'
    l3=layers/'L3'
    compat=l3/'legacy-compatible.kpack'
    rich=l3/'layered-development.kpack'
    pinned=[(l3/'public-key.raw').read_bytes()]
    encoder=GraniteEncoder(ROOT.parent/'models/v1.3/granite')
    with zipfile.ZipFile(PACK) as actual, zipfile.ZipFile(compat) as expected:
        parity={name:actual.read(name)==expected.read(name) for name in ('knowledge.sqlite','dense.kdx')}
    variants=('L1','L2a','L2b','L3')
    output=[]
    with (VerifiedPack(compat,pinned,developer_mode=True) as legacy, open_rich(rich,pinned) as view):
        data=load_data(view,legacy)
        for q in rows(PREP/'questions.jsonl'):
            vector=encoder.encode(Query(q['question'],'2026-11-04').normalized)
            result={variant:retrieve_layer(data,q['question'],vector,variant) for variant in variants}
            output.append(dict(case=q['id'],required=q['required_articles'],variants=result))
        relation_focus={ (37,62),(269,278),(270,278),(278,269),(278,270),(53,52),
                         (231,232),(232,231),(52,53)}
        relations=[record for record in rows(corpus/'extracted/relations_candidates.jsonl')
                   if record['language']=='fr' and (record['from_article'],record['to_article']) in relation_focus]
        dump('layer-probe.json',dict(legacy_payload_byte_parity=parity,rich_sha256=sha(rich),rich_counts=view['manifest']['layered']['counts'],
                                    variant_scope='All arms share L3 FTS search text. L1 label here means unit vectors only.',
                                    relations=relations,cases=output))
    print(f'Compared four search arms on {len(output)} original questions. Projection payload byte parity {parity}.')


if __name__=='__main__':
    main()
