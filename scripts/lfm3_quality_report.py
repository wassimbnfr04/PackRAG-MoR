"""Render actual paired outputs and source judgments; never score target strings."""
import csv
import json
from statistics import mean
from scripts.lfm3_quality_high_budget import OUT,ORIGINAL


def main():
    cases=json.loads((OUT/'cases.json').read_text(encoding='utf8'))
    high={r['case']:r for r in map(json.loads,(OUT/'records.jsonl').read_text(encoding='utf8').splitlines())}
    low={r['case']:r for r in map(json.loads,(ORIGINAL/'lfm3-0002/records.jsonl').read_text(encoding='utf8').splitlines())}
    prior_reviews=json.loads((ORIGINAL/'assistant-source-review.json').read_text(encoding='utf8'))
    prior_reviews={r['case']:r for r in prior_reviews if r['model']=='lfm3'}
    review_path=OUT/'assistant-source-review.json'
    reviews={r['case']:r for r in json.loads(review_path.read_text(encoding='utf8'))} if review_path.exists() else {}
    lines=['# Actual answer quality:2048 versus4096 total output','',
        'Thinking ON, same LFM3/sampler and actual retriever-selected sources. The retriever was rerun for all12questions and exact source/message identity was verified before inference. Context allocation increased3072to6144; input/evidence limits did not increase.','',
        'Seen developer cases; assistant review is not independent legal approval. No target-answer-string matching. FR01has no usable2048baseline because its initial recorder lost the final. FR12andNR14reuse earlier immutable4096host results with checked prompt/settings/hashes. Ten other4096completions are new.','',
        'Correctness, requested coverage, whole-answer qualifications and semantic citation support are reviewed separately from citation FORMAT/quantity guards. Structural acceptance is not semantic approval. Private reasoning text is discarded.','']
    sheet=[]
    for case in cases:
        case_id=case['id'];row=high.get(case_id);old=low.get(case_id)
        lines += ['## '+case_id+' ('+case['language']+')','',case['question'],'']
        if row:
            lines += ['###4096 actual final','',row['final_only'] or '[No separable completed final]','',
                f"Complete:{row['complete']}; stop:{row['stop_type']}; emitted:{row['emitted_token_count']}; reasoning including closer:{row['reasoning_partition']}; wall:{row['host_observed_wall_ms']/1000:.3f}s; reused:{row['provenance']['reused']}.",'',
                f"Citation-format contract:{row['structural']['state']} / {row['structural']['reason']}; quantity reasons:"+
                str([r['reason'] for r in row['quantity_checks'] if r['reason']])+'.','']
            if not row['complete']:lines += ['Any visible final fragment is UNFINISHED and is not a completed answer.','']
            if case_id in reviews:lines += ['Assistant source review: '+reviews[case_id]['notes'],'']
            sheet.append(dict(case=case_id,language=case['language'],question=case['question'],final_only=row['final_only'],
                complete=row['complete'],correctness='',requested_completeness='',qualifiers='',citation_support='',
                semantic_adequacy='',reviewer='',notes=''))
        else:lines += ['[4096 result not yet recorded]','']
        lines += ['###2048 actual baseline','']
        if old:
            lines += [old['final_only'] or '[No separable completed final]','',
                f"Complete:{old['complete']}; stop:{old['stop_type']}; emitted:{old['emitted_tokens']}; reasoning including closer:{old['reasoning_tokens_including_closer']}; wall:{old['host_wall_ms']/1000:.3f}s.",'']
            if not old['complete']:lines += ['UNFINISHED baseline, not a completed answer.','']
        else:lines += ['UNPAIRED: initial FR01baseline final was lost by the recorder; no baseline is reconstructed.','']
        lines += ['### Actual selected sources (identical for the budget comparison)','']
        for source in case['sources']:
            lines += ['['+source['id']+'] article '+source['article']+' / '+source['chunk_id'],'',source['canonical_text'],'',
                'Canonical SHA256:'+source['canonical_sha256'],'']
    (OUT/'ACTUAL_ANSWERS_AND_SOURCES.md').write_text('\n'.join(lines),encoding='utf8')
    with (OUT/'independent-review.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        fields=['case','language','question','final_only','complete','correctness','requested_completeness','qualifiers',
            'citation_support','semantic_adequacy','reviewer','notes']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(sheet)
    summary={}
    paired=[c['id'] for c in cases if c['id'] in high and c['id'] in low]
    for lang in ('fr','ar'):
        ids=[c['id'] for c in cases if c['language']==lang and c['id'] in high]
        supported=[i for i in ids if high[i]['supported']];negative=[i for i in ids if not high[i]['supported']]
        shared=[i for i in ids if i in low]
        semantic=[reviews[i] for i in supported if i in reviews]
        negatives=[reviews[i] for i in negative if i in reviews]
        summary[lang]=dict(cases=len(ids),supported=len(supported),unsupported=len(negative),
            complete_4096=sum(high[i]['complete'] for i in ids),paired_cases=len(shared),
            paired_complete_2048=sum(low[i]['complete'] for i in shared),
            paired_complete_4096=sum(high[i]['complete'] for i in shared),
            structurally_accepted_4096=sum(high[i]['structural']['state']=='ANSWER_ACCEPTED' for i in ids),
            quantity_guard_failures_4096=sum(any(x['reason'] for x in high[i]['quantity_checks']) for i in ids),
            reviewed_supported=len(semantic),requested_core_correct=sum(r['core_correct'] is True for r in semantic),
            rule_level_adequate_supported=sum(r['rule_level_adequate'] for r in semantic),
            ambiguous_completed_supported=sum(r.get('ambiguous_or_conflicting',False) for r in semantic),
            semantically_adequate_supported=sum(r['semantic_adequate'] for r in semantic),
            materially_wrong_completed=sum(reviews[i]['materially_wrong'] for i in ids if i in reviews),
            unsupported_correct=sum(r['unsupported_correct'] for r in negatives),
            mean_wall_seconds_4096=mean(high[i]['host_observed_wall_ms']/1000 for i in ids) if ids else None,
            emitted_tokens_4096=sum(high[i]['emitted_token_count'] for i in ids),
            reasoning_partition_tokens_4096=sum(high[i]['reasoning_partition'] or high[i]['emitted_token_count'] for i in ids))
    transitions=[]
    for i in paired:
        transitions.append(dict(case=i,complete_2048=low[i]['complete'],complete_4096=high[i]['complete'],
            actual_completed_text_identical=low[i]['complete'] and high[i]['complete'] and low[i]['final_only']==high[i]['final_only'],
            semantic_adequate_2048=prior_reviews[i]['adequate'],
            semantic_adequate_4096=reviews[i]['semantic_adequate'] if i in reviews else None))
    result=dict(language_groups=summary,paired_completion=dict(cases=len(paired),
        baseline_complete=sum(low[i]['complete'] for i in paired),larger_complete=sum(high[i]['complete'] for i in paired)),
        supported_contract_passing=[i for i,r in high.items() if r['supported'] and r['structural']['state']=='ANSWER_ACCEPTED' and not any(x['reason'] for x in r['quantity_checks'])],
        materially_wrong_contract_passing=[i for i,r in high.items() if i in reviews and reviews[i]['materially_wrong'] and r['structural']['state']=='ANSWER_ACCEPTED' and not any(x['reason'] for x in r['quantity_checks'])],
        transitions=transitions,new_native_calls=len((OUT/'native-calls.jsonl').read_text().splitlines()) if (OUT/'native-calls.jsonl').exists() else 0,
        reused_records=sum(r['provenance']['reused'] for r in high.values()),
        review_status='ASSISTANT_SOURCE_BASED_NOT_INDEPENDENT',model_promotion=False,
        controls=dict(model_fixed=True,sampler_fixed=True,source_messages_exact_reverified=True,
            input_limit_fixed=True,total_output_and_context_headroom_increased=True,phone_performance_inferred=False),
        unpaired_case='FR01: lost initial2048final',fresh_or_independent_evaluation=False)
    (OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
