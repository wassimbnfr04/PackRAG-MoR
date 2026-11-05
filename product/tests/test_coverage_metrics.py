import pytest
from scripts.coverage_metrics import measure,aggregate


def test_recall4_companions_and_standard_precision_denominator():
    row=measure(['root','other','another','condition'],['root','condition'],selected=['root'])
    assert row['recall_at_k']['4']==1 and row['all_required_at_k']['4']
    assert row['precision_at_k']['4']==.5 and row['selected_required_recall']==.5
    assert row['selected_all_required'] is False


def test_tiny_corpus_does_not_inflate_standard_precision4():
    row=measure(['one','two'],['one','two'])
    assert row['precision_at_k']['4']==.5 and row['available_precision_at_k']['4']==1


def test_negative_and_context_are_not_answer_sufficiency():
    row=measure(['topical'],[],context=['topical'],selected=['topical'])
    assert row['recall_at_k']['4'] is None and row['context_precision_at_4']==.25
    assert row['selected_context_precision']==1 and row['unsupported_with_context']


def test_unique_source_metrics_and_mrr_are_explicit():
    row=measure(['other','source','source'],['source'],selected=['source'])
    assert row['returned']==2 and row['reciprocal_rank']==.5
    report=aggregate([row])
    assert report['macro_recall_at_4']==1 and report['mrr']==.5
