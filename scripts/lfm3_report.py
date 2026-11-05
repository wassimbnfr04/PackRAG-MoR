"""Publish exact paired answers, real sources, costs and independent review sheet."""
import csv
import json
from pathlib import Path
from statistics import mean
from scripts.lfm3_prepare import OUT

PROFILES=(('lfm3','lfm3-0002'),('lfm3-off','lfm3-off-0001'),('lfm2-control','lfm2-control-0001'))
ALLOCATED={'lfm3':{'FR02','FR12','FR14','FR15','FR16','NR02','NR04','NR11','NR12','NR14','NR16'},
    'lfm3-off':{'FR12','FR14','NR02','NR04','NR11','NR12','NR14','NR16'},
    'lfm2-control':{'FR12','FR14','NR02'}}


def main():
    cases=json.loads((OUT/'freeze-0003/cases.json').read_text(encoding='utf8'))
    cases=[c for c in cases if c['id']!='FR01']
    records={}
    for model,folder in PROFILES:
        path=OUT/folder/'records.jsonl'
        records[model]={r['case']:r for r in map(json.loads,path.read_text(encoding='utf8').splitlines())} if path.exists() else {}
        for case_id,row in records[model].items():
            capture_path=OUT/folder/('native-final-capture-'+case_id+'.json')
            capture=json.loads(capture_path.read_text(encoding='utf8')) if capture_path.exists() else {}
            row['native_eos_complete']=row['stop_type']=='eos' and not row['input_truncated']
            row['review_final']=row['final_only'] or capture.get('final_only')
            row['recovered_after_reasoning']=row['final_only'] is None and capture.get('final_only') is not None
            row['actual_reasoning_tokens']=capture.get('reasoning_partition') or row['reasoning_tokens_including_closer'] or (row['emitted_tokens'] if row['review_final'] is None else 0)
    reviews_path=OUT/'assistant-source-review.json'
    reviews=json.loads(reviews_path.read_text(encoding='utf8')) if reviews_path.exists() else []
    lookup={(r['model'],r['case']):r for r in reviews}
    lines=['# LFM3 versus LFM2: exact answers and real retrieved sources','',
        'Host development diagnostic, not independent legal approval. No answer-string matching. Shared cases receive identical system/user messages and source text; thinking-off changes the official assistant prefix.','',
        'Original FR01 completion was lost by the recorder and is excluded from BOTH paired denominators. A subsequent zero-budget control failed; the final protocol uses natural thinking within2048TOTAL output tokens, not a separately enforced reasoning cap. All attempts remain in the ledger.','',
        'Allocation was revised at the owner request:11 LFM3 natural-thinking trials and8 LFM3 official thinking-off contrasts. The three remaining LFM2 controls were NOT RUN after the source-fidelity gate failed. There is no new paired model comparison.','',
        'French and Arabic sources are different frozen snapshots; article231 has different age-boundary wording. Do not treat the language groups as equivalent legal texts.','']
    sheet=[]
    for case in cases:
        lines += ['## '+case['id']+' ('+case['language']+')','',case['question'],'',
            'Development label: '+('supported (possibly partial)' if case['supported'] else 'unsupported by these excerpts')+'.','']
        for model,_ in PROFILES:
            if case['id'] not in ALLOCATED[model]:continue
            if not records[model]:continue
            row=records[model].get(case['id'])
            lines += ['### '+model.upper(),'']
            if row is None:
                lines += ['[Not yet recorded]',''];continue
            lines += [row['review_final'] or '[No separable final answer]','',
                f"Native EOS complete: {row['native_eos_complete']}; strict transport complete: {row['complete']}; structural result: {row['structural']['state']} ({row['structural']['reason']}); input tokens: {row['prefill_tokens']}; emitted: {row['emitted_tokens']}; actual reasoning including closer: {row['actual_reasoning_tokens']}; host wall: {row['host_wall_ms']/1000:.3f}s.",'']
            if row['recovered_after_reasoning']:
                lines += ['The text above is the exact final captured AFTER an actual emitted reasoning closer. The thinking-off flag did not suppress that trace. The original strict off-mode guard rejected it; this source review does not change the raw result or promote recovery into the product.','']
            if not row['native_eos_complete']:
                lines += ['The text above, if any, is an UNFINISHED final fragment and cannot count as a completed answer.','']
            review=lookup.get((model,case['id']))
            if review:
                lines += ['Source-based assistant review: '+review['notes'],'']
            sheet.append(dict(model=model,case=case['id'],language=case['language'],question=case['question'],
                final_only=row['review_final'],complete=row['native_eos_complete'],correctness='',requested_completeness='',
                whole_answer_qualifiers='',citation_support='',adequate='',reviewer='',notes=''))
        lines += ['### Actual sources selected by retrieval/admission/atomic selection','']
        for source in case['sources']:
            lines += [f"[{source['id']}] article {source['article']} / {source['chunk_id']}",'',
                source['canonical_text'],'',f"Canonical SHA-256: {source['canonical_sha256']}",'']
            if source['generator_text']!=source['canonical_text']:
                lines += ['Actual generator representation:','',source['generator_text'],'']
    (OUT/'ACTUAL_ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    with (OUT/'independent-review.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        fields=['model','case','language','question','final_only','complete','correctness','requested_completeness',
            'whole_answer_qualifiers','citation_support','adequate','reviewer','notes']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(sheet)
    summary={}
    for model,_ in PROFILES:
        summary[model]={}
        for lang in ('fr','ar'):
            selected=[r for r in records[model].values() if r['language']==lang]
            reviewed=[lookup[(model,r['case'])] for r in selected if (model,r['case']) in lookup]
            supported=[r for r in reviewed if r['supported']]
            negative=[r for r in reviewed if not r['supported']]
            summary[model][lang]=dict(cases=len(selected),complete=sum(r['complete'] for r in selected),
                native_eos_complete=sum(r['native_eos_complete'] for r in selected),
                thinking_off_reopened=sum(bool(r.get('reasoning_reopened')) for r in selected),
                output_cap_exhaustions=sum(r['output_truncated'] for r in selected),
                structural_acceptances=sum(r['structural']['state']=='ANSWER_ACCEPTED' for r in selected),
                emitted_tokens=sum(r['emitted_tokens'] for r in selected),
                reasoning_tokens=sum(r['actual_reasoning_tokens'] for r in selected),
                mean_host_wall_seconds=mean(r['host_wall_ms']/1000 for r in selected) if selected else None,
                total_host_wall_seconds=sum(r['host_wall_ms']/1000 for r in selected),
                supported_reviewed=len(supported),requested_core_correct=sum(r['core_correct'] is True for r in supported),
                strictly_adequate_supported=sum(r['adequate'] for r in supported),
                materially_wrong_completed=sum(r['materially_wrong'] for r in reviewed),
                negative_reviewed=len(negative),correct_unsupported_handling=sum(r['adequate'] for r in negative))
    ledger=[json.loads(s) for s in (OUT/'native-calls.jsonl').read_text().splitlines()]
    mode_pairs={}
    for lang in ('fr','ar'):
        ids=[c['id'] for c in cases if c['language']==lang and c['id'] in records['lfm3'] and c['id'] in records['lfm3-off']]
        mode_pairs[lang]=dict(cases=ids,natural_complete=sum(records['lfm3'][i]['native_eos_complete'] for i in ids),
            off_complete=sum(records['lfm3-off'][i]['native_eos_complete'] for i in ids),
            natural_mean_seconds=mean(records['lfm3'][i]['host_wall_ms']/1000 for i in ids) if ids else None,
            off_mean_seconds=mean(records['lfm3-off'][i]['host_wall_ms']/1000 for i in ids) if ids else None)
    result=dict(models=summary,native_attempts=len(ledger),scorable_completions=sum(len(r) for r in records.values()),
        thinking_mode_shared_cases=mode_pairs,
        lfm2_controls='NOT_RUN_AFTER_LFM3_SOURCE_FIDELITY_FAILURE',
        total_experiment_token_cost='INCOMPLETE: initial lost completion has no retained token/timing metadata; reported costs cover recorded scored trials and the separate one-token probe only',
        lost_initial_completion=1,failed_native_budget_probe=1,reasoning_cap=None,total_output_cap=2048,
        semantic_review='ASSISTANT_SOURCE_BASED_NOT_INDEPENDENT',phone_performance_measured=False,
        model_promotion=False,app_defaults_changed=False)
    (OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (OUT/'analysis-records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
