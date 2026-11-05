"""Source-requirement metrics, not answer-string or entailment metrics."""
import math


def unique(values):
    return list(dict.fromkeys(values))


def measure(ranked, required, *, context=None, selected=None):
    ranked=unique(ranked); required=set(required)
    selected=None if selected is None else set(selected)
    relevance=set(context) if context is not None else required
    result=dict(returned=len(ranked),required_count=len(required),supported=bool(required),
        recall_at_k={},precision_at_k={},available_precision_at_k={},all_required_at_k={})
    for k in (1,3,4,5):
        hits=len(set(ranked[:k]) & required)
        result['recall_at_k'][str(k)]=hits/len(required) if required else None
        result['precision_at_k'][str(k)]=hits/k
        result['available_precision_at_k'][str(k)]=hits/len(ranked[:k]) if ranked[:k] else None
        result['all_required_at_k'][str(k)]=required<=set(ranked[:k]) if required else None
    result['reciprocal_rank']=next((1/i for i,key in enumerate(ranked,1) if key in required),0.) if required else None
    dcg=sum(1/math.log2(i+1) for i,key in enumerate(ranked[:4],1) if key in required)
    ideal=sum(1/math.log2(i+1) for i in range(1,min(4,len(required))+1))
    result['ndcg_at_4']=dcg/ideal if ideal else None
    result['context_precision_at_4']=len(set(ranked[:4]) & relevance)/4
    result['selected_required_recall']=len(selected & required)/len(required) if selected is not None and required else None
    result['selected_all_required']=required<=selected if selected is not None and required else None
    result['selected_context_precision']=len(selected & relevance)/len(selected) if selected else None
    result['selected_count']=len(selected) if selected is not None else None
    result['unsupported_with_context']=bool(selected) if selected is not None and not required else None
    return result


def aggregate(rows):
    positives=[r for r in rows if r['supported']]
    def mean(key):
        values=[r[key] for r in positives if r[key] is not None]
        return sum(values)/len(values) if values else None
    return dict(questions=len(rows),supported=len(positives),
        macro_recall_at_4=sum(r['recall_at_k']['4'] for r in positives)/len(positives) if positives else None,
        macro_precision_at_4=sum(r['precision_at_k']['4'] for r in positives)/len(positives) if positives else None,
        macro_available_precision_at_4=sum(r['available_precision_at_k']['4'] or 0 for r in positives)/len(positives) if positives else None,
        mrr=mean('reciprocal_rank'),ndcg_at_4=mean('ndcg_at_4'),
        all_required_at_4=sum(r['all_required_at_k']['4'] is True for r in positives),
        selected_all_required=sum(r['selected_all_required'] is True for r in positives),
        macro_selected_required_recall=mean('selected_required_recall'),
        unsupported_with_context=sum(r['unsupported_with_context'] is True for r in rows))
