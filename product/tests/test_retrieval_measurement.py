import pytest
from scripts.improvement_retrieval_eval import measures,aggregate


def test_root_ranking_does_not_imply_required_companion_admission():
    result=measures(['root','unrelated','qualification'],['root'],['root','qualification'],['root'])
    assert result['root_recall']['1']==1 and result['complete_required_at_k']['1'] is False
    assert result['complete_required_at_k']['3'] is True
    assert result['complete_required_admitted'] is False and result['admission_fn']==1


def test_unsupported_admission_is_a_false_positive_not_recall_success():
    result=measures(['related'],[],[],['related'])
    assert all(x is None for x in result['root_recall'].values())
    assert result['admission_tp']==0 and result['admission_fp']==1
    report=aggregate([result]);assert report['candidate_admission_precision']==0
    assert report['unsupported_false_admission_queries']==1


def test_abstaining_everywhere_cannot_claim_perfect_precision_or_supported_recall():
    result=measures(['root'],['root'],['root'],[])
    report=aggregate([result])
    assert report['candidate_admission_precision'] is None
    assert report['candidate_admission_recall']==0 and report['complete_required_queries_admitted']==0


@pytest.mark.parametrize('ranked,roots,required,admitted',[
    (['a','a'],['a'],['a'],['a']),(['a'],['a'],[],[]),(['a'],['a'],['a'],['absent'])])
def test_invalid_measurement_populations_fail(ranked,roots,required,admitted):
    with pytest.raises(ValueError):measures(ranked,roots,required,admitted)
