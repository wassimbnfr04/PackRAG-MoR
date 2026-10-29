import pytest
from kpack_builder.labour.baseline import embedding_text,fuse_article_ranks
from kpack_builder.labour.common import CorpusError
from kpack_builder.labour.freeze_eval import PROBES,NEGATIVES,EXTRAS
from kpack_builder.labour.common import read_jsonl
from kpack_builder.labour.units import validate_units
from pathlib import Path


def test_context_is_search_only_and_unknown_layer_fails():
    u=dict(article=152,canonical_text='Exact law.',breadcrumb='Book > Topic')
    from product.packrag.embedding import document_input
    assert embedding_text(u,'L0')==document_input('Code du travail','Article 152','','Exact law.')
    assert embedding_text(u,'L1')==document_input('Code du travail','Article 152','Book > Topic','Exact law.')
    assert u['canonical_text']=='Exact law.'
    with pytest.raises(CorpusError):embedding_text(u,'unknown')


def test_duplicate_vector_or_sibling_hits_cannot_inflate_fusion():
    assert fuse_article_ranks([1,1,1,2],[2,2,1])==fuse_article_ranks([1,2],[2,1])
    assert fuse_article_ranks([1,2],[2,1],exact=[99])[0]==99


def test_dev_cohort_has_120_paired_probes_and_no_answer_strings():
    entries=[s.split('|') for s in PROBES.splitlines()]
    assert len(entries)==56 and len(NEGATIVES)==4
    assert all(len(e)==4 and e[2].strip() and e[3].strip() for e in entries)
    assert all('|' not in q for pair in NEGATIVES for q in pair)
    assert len(EXTRAS)==12 and sum(e[0]=='darija' for e in EXTRAS)==8


def test_real_unit_spans_reconstruct_every_ingested_article_and_reject_tampering():
    root=Path(__file__).resolve().parents[2]/'corpus/labour-code/extracted'
    units=read_jsonl(root/'units.jsonl');articles=read_jsonl(root/'articles_fr.jsonl')
    validate_units(units,articles)
    with pytest.raises(CorpusError,match='SOURCE_BINDING'):
        validate_units([dict(units[0],canonical_text=units[0]['canonical_text']+'changed')]+units[1:],articles)
    with pytest.raises(CorpusError,match='COVERAGE'):
        validate_units(units[1:],articles)


def test_builder_produces_existing_strict_reader_compatible_pack(tmp_path):
    import numpy as np
    from kpack_builder.labour.baseline import build_pack
    from kpack_builder.labour.common import write_jsonl,sha_bytes
    from product.packrag.packs import VerifiedPack
    text='An exact source rule.';digest=sha_bytes(text.encode());sid='MA-65-99:fr:2011-10-26:art1'
    workspace=tmp_path/'corpus'
    write_jsonl(workspace/'extracted/articles_fr.jsonl',[dict(article=1,id=sid,canonical_text=text,text_sha256=digest,source_record={})])
    unit=dict(id=sid,article=1,article_id=sid,canonical_text=text,text_sha256=digest,source_text_sha256=digest,
        source_start=0,source_end=len(text),part=1,parts=1,breadcrumb='Book > Test',source_page_start=1,source_page_end=1)
    class Encoder:
        def encode(self,s):
            vector=np.zeros(384,dtype='<f4');vector[0]=1;return vector
    path,key=build_pack(workspace,tmp_path/'build',[unit],Encoder(),'L1')
    with VerifiedPack(path,[key],developer_mode=True) as pack:
        assert pack.chunks[0]['canonical_text']==text
        assert pack.chunks[0]['search_text']=='Book > Test\n'+text
        assert pack.manifest['schema_version']=='1.1' and pack.manifest['calibration']['status']=='UNCALIBRATED'
        assert pack.source_records[0]['redistribution_allowed']==0
