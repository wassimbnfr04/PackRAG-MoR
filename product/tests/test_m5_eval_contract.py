"""Evaluation integrity checks, not tests of a generated answer's correctness."""
import json
from pathlib import Path
import pytest
from scripts import m5_grounded_eval as evaluation
from scripts.m5_synthetic_cases import cases,corpus
from product.tests.test_runtime_contracts import UnitEncoder


def test_frozen_development_set_has_explicit_provenance_and_no_human_scores():
    rows=cases()
    assert len(rows)==40 and len({r['id'] for r in rows})==40
    assert sum(r['language']=='ar' for r in rows)==20
    assert sum(r['category']=='darija-exploratory' for r in rows)==2
    assert all(r['human_faithfulness']=='UNREVIEWED' for r in rows)
    for language in ('en','ar'):
        identities={r['id'] for r in corpus(language)}
        assert all(set(r['required_units'])<=identities for r in rows if r['language']==language)


def test_frozen_input_guard_refuses_dataset_and_source_changes(tmp_path,monkeypatch):
    monkeypatch.setattr(evaluation,'GraniteEncoder',lambda path:UnitEncoder())
    monkeypatch.setattr(evaluation,'sources',lambda:{'synthetic.py':'original-sha'})
    directory=tmp_path/'fixed';evaluation.freeze_dataset(directory,Path('unused-assets'))
    evaluation.check_inputs(directory)
    monkeypatch.setattr(evaluation,'sources',lambda:{'synthetic.py':'changed-sha'})
    with pytest.raises(RuntimeError,match='FROZEN_SOURCE_OR_DATASET_CHANGED'):
        evaluation.check_inputs(directory)
    monkeypatch.setattr(evaluation,'sources',lambda:{'synthetic.py':'original-sha'})
    path=directory/'dataset.json';path.write_text(path.read_text(encoding='utf8')+' ',encoding='utf8')
    with pytest.raises(RuntimeError,match='FROZEN_SOURCE_OR_DATASET_CHANGED'):
        evaluation.check_inputs(directory)


@pytest.mark.parametrize('final,citations,numeric',[
    ('ANSWER:\nWait ١٢ minutes. [S1]\nQUOTES:\nU1 [S1]',True,True),
    ('ANSWER:\nWait 5 minutes. [S1]\nQUOTES:\nU1 [S1]',True,False),
    ('ANSWER:\nWait 12 minutes. [S9]\nQUOTES:\nU1 [S1]',False,None),
    ('INSUFFICIENT_EVIDENCE',False,None),
])
def test_raw_numeric_audit_does_not_treat_citation_or_numbered_line_as_fact(final,citations,numeric):
    assert evaluation.raw_audit(final,['Wait 12 minutes.'])==dict(citations=citations,numeric=numeric)
