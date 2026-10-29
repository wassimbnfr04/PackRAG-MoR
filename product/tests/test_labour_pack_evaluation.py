import inspect
from kpack_builder.labour.evaluation import expand_candidates,metrics,prepare_context,aggregate


def test_metrics_separate_fractional_recall_complete_coverage_and_negatives():
    m=metrics([1,4,3,5],[1,3,6],[1,3])
    assert m['recall4']==2/3 and not m['complete4'] and m['mrr']==1 and m['precision4']==.5
    assert m['selected_recall']==2/3 and not m['complete_selected']
    negative=metrics([1,2],[],[1]);assert negative['recall4'] is None and negative['context_proposed']


def test_expansion_is_bounded_source_data_not_gold_context():
    rels=[dict(from_article=1,target_kind='same_instrument_article',type='references',source_start=i,id=str(i),to_article=n) for i,n in enumerate([3,4,5])]
    order,provenance=expand_candidates([1,2,7],rels,[],{1,2,3,4,5,7},'relations')
    assert order==[1,3,4,2,7] and len(provenance)==2 and not any(p['mandatory'] for p in provenance)
    assert 'required' not in inspect.signature(prepare_context).parameters


def test_unsupported_context_rate_is_not_reported_as_answer_accuracy():
    record=dict(pair_id='one',metrics=metrics([1],[],[1]),existing_product_exact_permission=False,retrieval_ms=1,context=dict(prefill_tokens=500,articles=[1]))
    r=aggregate([record],bootstrap=0)
    assert r['unsupported_context_proposal_rate']==1 and r['existing_uncalibrated_exact_alias_permission_rate']==0
    assert r['mean']['recall4'] is None
