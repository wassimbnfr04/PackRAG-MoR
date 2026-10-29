"""Publish only complete frozen retrieval runs,never partial/answer accuracy."""
import argparse
import csv
from pathlib import Path
from .common import CorpusError,read_json,read_jsonl,sha_file,write_json
from .evaluation import VARIANTS


def percent(v):return '—' if v is None else f'{100*v:.1f}%'


def build(workspace,run):
    p=Path(workspace);run=Path(run);summary=read_json(run/'summary.json');rows=read_jsonl(run/'records.jsonl');freeze=read_json(run/'frozen-run.json')
    if len(rows)!=132*8 or set(summary['profiles'])!=set(VARIANTS) or summary['native_completions']!=0:raise CorpusError('INCOMPLETE_OR_WRONG_EVALUATION_SCOPE')
    if any(sum(r['variant']==v for r in rows)!=132 for v in VARIANTS):raise CorpusError('MISSING_PROFILE_CASES')
    if sha_file(p/'evaluation/dev-0002/dev.jsonl')!=freeze['questions_sha256']:raise CorpusError('FROZEN_EVAL_CHANGED')
    failures=[]
    for r in rows:
        if r['required_articles'] and not r['metrics']['complete_selected']:
            failures.append(dict(variant=r['variant'],case=r['id'],language=r['language'],category=r['category'],question=r['question'],
                required=','.join(map(str,r['required_articles'])),top4=','.join(map(str,r['order'][:4])),top8=','.join(map(str,r['order'][:8])),
                context_articles=','.join(map(str,r['context']['articles'])),required_set_fits_caps=r['required_token_demand']['fits_existing_caps'],
                required_prefill_tokens=r['required_token_demand']['prefill_tokens'],actual_prefill_tokens=r['context']['prefill_tokens'],
                reason='REQUIRED_SET_CANNOT_FIT_FROZEN_CAPS' if not r['required_token_demand']['fits_existing_caps'] else
                    'RETRIEVED_TOP8_BUT_NOT_RETAINED' if r['metrics']['complete8'] else 'REQUIRED_ARTICLE_MISSING_FROM_TOP8',
                actual_answer='NOT_GENERATED'))
    with (p/'reports/retrieval-failures.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(failures[0]));w.writeheader();w.writerows(failures)
    report=dict(**summary,run=str(run),run_records_sha256=sha_file(run/'records.jsonl'),questions_sha256=freeze['questions_sha256'],
        completed_contexts=len(rows),failure_rows=len(failures),active_canonical_language='fr',
        policy='No automatic promotion or retuning. Read sources/contexts and obtain independent relevance and semantic answer judgments first.',
        metric_definition='RecallK=mean fraction of required article IDs in firstKunique articles;completeK=all required present;precision4=required-label hits/4;MRR=first required rank inverse.',
        context_definition='Existing prepare()and official tokenizer,whole-article groups,at most4physical chunks,1024prefill,1200evidence,3072context. Search aids never used as evidence.',
        latency_definition='Host Python harness retrieval only,excludes encoder/pack verification/native budgeting. Includes repeated Unicode alias checks;not a phone or optimized product benchmark.')
    write_json(p/'reports/retrieval-results.json',report)
    lines=['# Full French-source layered retrieval development results','',
      '132 frozen developer queries ×8ablations =1,056actual retrieval/context records. '
      '**0generated answers.** Active evidence is the owner-collected French corpus. '
      'Multilingual queries test access to that evidence;the app/UI/answer language policy is unchanged.','',
      'This is developer source-relevance evaluation,not independent legal gold,legal currency,semantic answer accuracy or Android readiness. '
      'The owner worksheet remains empty. No layer is automatically promoted.','',
      '|Profile|Recall@1|Recall@4|Recall@8|All required@4|All required after budget|MRR|Required-label precision@4|Median retrieval ms|',
      '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for v in VARIANTS:
        a=summary['profiles'][v]['overall'];m=a['mean']
        lines.append('|'+v+'|'+'|'.join([percent(m['recall1']),percent(m['recall4']),percent(m['recall8']),percent(m['complete4']),percent(m['complete_selected']),f"{m['mrr']:.3f}",percent(m['precision4']),f"{a['retrieval_ms_median']:.1f}"])+'|')
    fr0=summary['profiles']['L0']['language']['fr'];fr3=summary['profiles']['L3']['language']['fr'];fr4=summary['profiles']['L4combined']['language']['fr']
    lines+=['','## Observed interpretation;no automatic promotion','',
      f"On the58supported French queries,raw-article Recall@4 is{percent(fr0['mean']['recall4'])};L3is{percent(fr3['mean']['recall4'])}. "
      f"Complete required evidence after the frozen budget rises from{percent(fr0['mean']['complete_selected'])}to{percent(fr3['mean']['complete_selected'])} "
      f"({round(fr3['mean']['complete_selected']*58)}/58queries). These are development-set results,not independent accuracy.",
      f"The combined candidate relation/topic expansion reduces French post-budget completeness to{percent(fr4['mean']['complete_selected'])}. "
      'Do NOTpromote that expansion. Candidate links/core seeds are not reviewed necessary evidence;promotions can spend scarce context on other provisions.',
      'Only five of124supported language probes have a labeled complete set that intrinsically exceeds the frozen caps. '
      'Other omissions require inspecting ranking andcompetition for context;raising a cap alone cannot fix every failure.',
      'All8unsupported questions receive experimental context proposals,while the existing uncalibrated exact-alias gate permitsnone. '
      'This comparison does not solve sufficiency or demonstrate safe answer admission. No answers exist to judge.',
      'Do not retune on this now-seen set. Independent source labels,reviewed applicability links andseparate actual-answer evaluation are needed before product promotion.']
    lines+=['','## Languages over the same French evidence','', '|Profile|Query language|Supported queries|Recall@4|All required after budget|','|---|---|---:|---:|---:|']
    for v in VARIANTS:
        for lang,a in summary['profiles'][v]['language'].items():lines.append(f"|{v}|{lang}|{a['supported']}|{percent(a['mean']['recall4'])}|{percent(a['mean']['complete_selected'])}|")
    lines+=['','## What the layers mean','',
      '- L0:raw French article units;L1:add source-PDF breadcrumbs. Both keep the pinned document input format.',
      '- L2a:add extractive summary/keyword FTS and summary vectors. L2b:add6static template-question vectors per unit. This is not a replication of LLM-authored HyPE.',
      '- L3:add source-anchored lexicon terms to FTS only. Dense/user/generator question text stays unchanged.',
      '- L4rel/topic/combined:bounded candidate-reference/topic promotions,max2new companions. All links remain unverified/nonmandatory;this is not calibrated dependency sufficiency.','',
      'Every dense/sparse channel deduplicates to canonical articles before fusion. Metrics never count duplicate question/sibling hits as additional relevant articles.','',
      '## Budget and unsupported questions','',
      'Context uses the existing official template and prepare()with complete sibling groups. '
      'A trial is retained only if every proposed unit fits the unchanged4chunk/1024prefill/1200evidence caps. '
      'Required-source demand is measured AFTERselection for scoring only;gold evidence is never supplied to selection or generation.','',
      '|Profile|Required set fits caps|Unsupported context proposal|Existing uncalibrated exact-alias permission on negatives|','|---|---:|---:|---:|']
    for v in VARIANTS:
        a=summary['profiles'][v]['overall'];lines.append(f"|{v}|{percent(a['whole_required_set_fits_caps_rate'])}|{percent(a['unsupported_context_proposal_rate'])}|{percent(a['existing_uncalibrated_exact_alias_permission_rate'])}|")
    lines+=['','A nonempty experimental context is NOT an accepted answer. No sufficiency threshold was fitted. '
      'The old uncalibrated product gate and experimental permission must not be conflated.','',
      '## Audit and limits','',
      f"Actual native requests:{summary['native_actual_requests']};logical requests:{summary['native_logical_requests']}. "
      'Exact-request caching reduces offline measurement repetition;budget timing cannot predict phone inference latency.',
      'Paired-cluster bootstrap95%intervals,per-category tables and per-language metrics are in reports/retrieval-results.json. '
      'The intervals do not remove developer label bias,topic overlap or previous familiarity with the corpus.',
      'Required-label precision may count useful but unlabeled related articles as irrelevant. '
      'Whole-article source grouping can prevent an otherwise relevant partial fragment being shown. '
      'Subject/rule annotations and candidate topic bundles remain unverified.',
      'All actual questions,rankings,selected canonical source texts,token counts and decisions are in the run records. '
      'reports/retrieval-failures.csv separates top8misses from post-budget omissions and intrinsically oversized required sets.',
      'No model switch,Android work,pin/default/budget change,new calibration or publication. '
      'Discuss any further semantic selection/default change with the owner before implementation.','']
    (p/'reports/RETRIEVAL_RESULTS.md').write_text('\n'.join(lines),encoding='utf8')
    return report


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--run',type=Path,required=True)
    a=p.parse_args();build(a.workspace,a.run);print('Complete source-based retrieval report written.')


if __name__=='__main__':main()
