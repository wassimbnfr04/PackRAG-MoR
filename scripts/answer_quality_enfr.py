"""Matched 10English/10French generation probes; canonical Arabic is immutable.

Translations are assistant-authored development fixtures, not official law or
new signed packs. Actual MSA selected-source identities are reused, with no new
retrieval, translation-model call, judge, retry or automatic product acceptance.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import time

from product.packrag.config import LOCK,RuntimeContractError,file_sha
from product.packrag.prompt import check_text
from product.packrag.structured_policy import CONTROL
from scripts.answer_quality_msa import request_body,emission
from scripts.answer_quality_plain import ROOT,BASE,flags,protected_files,write
from scripts.m5_host_runtime import host_server

PARENT=BASE/'msa-budget-0002'
FIXTURE=ROOT/'scripts/fixtures/answer_quality_enfr_v1.json'
LANGUAGES=('en','fr')
CAP=1024


def validate_fixture(data,cases):
    ids={c['id'] for c in cases};sources={s['chunk_id']:s for c in cases for s in c['sources']}
    if data['schema']!='matched-en-fr-development-translations-v1' or set(data['questions'])!=ids or set(data['sources'])!=set(sources):
        raise RuntimeContractError('TRANSLATION_SCOPE_CHANGED')
    if set(data['systems'])!=set(LANGUAGES) or set(data['translation_invariants'])!=set(sources):
        raise RuntimeContractError('TRANSLATION_REVIEW_MISSING')
    for lang in LANGUAGES:check_text(data['systems'][lang])
    for c in cases:
        if set(data['questions'][c['id']])!=set(LANGUAGES):raise RuntimeContractError('TRANSLATION_LANGUAGE_MISSING')
        for lang in LANGUAGES:
            question=data['questions'][c['id']][lang];check_text(question)
            if not question.strip() or re.findall(r'\d+',question)!=re.findall(r'\d+',c['question']):
                raise RuntimeContractError('QUESTION_NUMERIC_SCOPE_CHANGED')
    for key,source in sources.items():
        if set(data['sources'][key])!=set(LANGUAGES):raise RuntimeContractError('SOURCE_TRANSLATION_MISSING')
        for lang in LANGUAGES:
            text=data['sources'][key][lang];check_text(text)
            if re.findall(r'\d+',text)!=re.findall(r'\d+',source['text']):raise RuntimeContractError('SOURCE_NUMERIC_SCOPE_CHANGED')
            if not all(phrase in text for phrase in data['translation_invariants'][key][lang]):
                raise RuntimeContractError('TRANSLATION_CRITICAL_QUALIFIER_CHANGED')


def translate_case(case,data,lang):
    sources=[]
    for s in case['sources']:
        text=data['sources'][s['chunk_id']][lang]
        import hashlib
        sources.append(dict(s,text=text,canonical_arabic=s['text'],canonical_arabic_sha256=s['text_sha256'],
            translation_sha256=hashlib.sha256(text.encode('utf8')).hexdigest(),translation_language=lang,
            translation_status='ASSISTANT_DEVELOPMENT_NOT_OFFICIAL_OR_INDEPENDENTLY_REVIEWED'))
    return dict(case=case['id'],language=lang,question=data['questions'][case['id']][lang],
        canonical_question=case['question'],sources=sources,required_articles=case['required_articles'],
        admission_state=case['admission_state'],generator_probe_without_admitted_evidence=case['generator_probe_without_admitted_evidence'])


def messages(case):
    lang=case['language']
    evidence='\n\n'.join('['+s['id']+']\n'+s['text'] for s in case['sources'])
    if lang=='en':
        evidence=evidence or 'No excerpts passed evidence admission for this question.'
        user='QUESTION:\n'+case['question']+'\n\nDOCUMENT SCOPE:\nCountry: Morocco (MA)\nReference edition date: 2021-02-09\n\nSOURCE EXCERPTS:\n'+evidence
    else:
        evidence=evidence or "Aucun extrait n'a été admis comme preuve pour cette question."
        user='QUESTION :\n'+case['question']+'\n\nPORTÉE DES DOCUMENTS :\nPays : Maroc (MA)\nDate de la version de référence : 2021-02-09\n\nEXTRAITS DES SOURCES :\n'+evidence
    check_text(user)
    if re.search(r'[\u0600-\u06ff]',user):raise RuntimeContractError('ARABIC_LEAK_IN_TRANSLATED_PROMPT')
    return user,evidence


def protected():
    result=protected_files()
    for n in ('docs/m5/PLAIN_INTERFACE_DIAGNOSTIC_RESULTS.md','scripts/answer_quality_enfr.py',
        'scripts/fixtures/answer_quality_enfr_v1.json','scripts/answer_quality_msa.py','scripts/answer_quality_plain.py','scripts/m5_host_runtime.py'):
        result[n]=file_sha(ROOT/n)
    return result


def verify(directory,*,full=False):
    f=json.loads((directory/'frozen.json').read_text(encoding='utf8'))
    critical=lambda n:n.startswith(('product/packrag/','product/config/','scripts/')) or n in ('docs/m5/M5A_RESULTS.md','docs/m5/PLAIN_INTERFACE_DIAGNOSTIC_RESULTS.md')
    if any(file_sha(ROOT/n)!=h for n,h in f['protected'].items() if full or critical(n)):
        raise RuntimeContractError('ENFR_PROTECTED_INPUT_CHANGED')
    if file_sha(directory/'cases.json')!=f['cases_sha256']:raise RuntimeContractError('ENFR_FROZEN_PROMPT_CHANGED')
    return f,json.loads((directory/'cases.json').read_text(encoding='utf8'))


def freeze(directory,assets):
    directory.mkdir(parents=True,exist_ok=False)
    parent_audit=json.loads((PARENT/'FINAL_AUDIT.json').read_text(encoding='utf8'))
    if file_sha(PARENT/'cases.json')!=parent_audit['evidence_sha256']['cases.json']:raise RuntimeContractError('MSA_CASE_IDENTITY_CHANGED')
    original=json.loads((PARENT/'cases.json').read_text(encoding='utf8'));data=json.loads(FIXTURE.read_text(encoding='utf8'))
    validate_fixture(data,original)
    prior=sum(len(p.read_text(encoding='utf8').splitlines()) for p in (BASE/'native-calls.jsonl',BASE/'plain-interface-0001/native-calls.jsonl',PARENT/'native-calls.jsonl'))
    if prior!=36:raise RuntimeContractError('UNEXPECTED_PRIOR_EXPERIMENT_COUNT')
    cases=[]
    with host_server(assets,directory,policy=CONTROL) as backend:
        for index,c in enumerate(original):
            for lang in (LANGUAGES if index%2==0 else tuple(reversed(LANGUAGES))):
                case=translate_case(c,data,lang);user,evidence=messages(case)
                tokens=backend.render_tokens(data['systems'][lang],user);count=len(backend.tokenize(evidence,add_special=False))
                if len(tokens)>1024 or count>1200 or len(case['sources'])>4:raise RuntimeContractError('ENFR_PREFLIGHT_TOO_LONG')
                cases.append(dict(case,system=data['systems'][lang],user_message=user,evidence_text=evidence,tokens=tokens,
                    prefill_tokens=len(tokens),evidence_tokens=count))
                print(c['id'],lang,len(case['sources']),'sources',len(tokens),'prefill',flush=True)
    write(directory/'cases.json',cases)
    for name in ('server-command.json','server-stdout.txt','server-stderr.txt'):(directory/name).rename(directory/('prepare-'+name))
    write(directory/'translation-review.json',dict(status='ASSISTANT_SOURCE_SIDE_REVIEW_COMPLETED_NOT_INDEPENDENT',
        author=data['author'],source_checks=data['translation_checks'],critical_phrase_checks=data['translation_invariants'],
        canonical_arabic_unchanged=True,official_legal_translation=False,translation_model_calls=0))
    write(directory/'frozen.json',dict(schema='enfr-generator-diagnostic-v1',owner_authorization='Measure both English and French,25October2026',
        prior_completed_calls=prior,new_allocation=20,maximum_cumulative_calls=56,
        parent_cases_sha256=file_sha(PARENT/'cases.json'),fixture_sha256=file_sha(FIXTURE),
        cases_sha256=file_sha(directory/'cases.json'),protected=protected(),model=LOCK['generator'],
        languages=list(LANGUAGES),reasoning=1024,total=2048,context=3072,prefill_cap=1024,evidence_cap=1200,
        temperature=0,samplers=['temperature'],repeat_penalty=1,seed=0,production_promotion=False,
        comparison_limit='Assistant-authored equivalent translations, familiar-source development; not intrinsic-language causal estimate or independent legal approval.'))
    print('Frozen20English/French prompts; zero new completion calls',flush=True)


def render(directory,records):
    lines=['# English/French diagnosis: exact answers and supplied translations','',
        'Development translations, not official legal texts. No automatic product acceptance. Arabic source identities retained in cases.json. Private reasoning omitted.','']
    for r in records:
        lines+=['## '+r['case']+' / '+r['language'],'',r['question'],'',
            'Reasoning end: '+r['reasoning_end']+'. Final truncated: '+str(r['truncated'])+'.','',
            '### Exact final answer','',r['final_only'] or '[No completed final]','', '### Exact supplied translated sources','']
        for s in r['sources']:lines+=['['+s['id']+'] / '+s['chunk_id'],'',s['text'],'']
        if not r['sources']:lines+=['[Empty-evidence generator probe; normal app admission would stop before generation.]','']
    (directory/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    with (directory/'independent-review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        fields=['case','language','question','final_only','correctness','completeness','citation_support','qualifications','language_compliance','reviewer','notes']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in records:w.writerow({k:r[k] for k in ('case','language','question','final_only')})


def run(directory,assets):
    frozen,cases=verify(directory)
    if (directory/'native-calls.jsonl').exists():raise RuntimeContractError('ENFR_NO_RETRY_OR_OVERWRITE')
    records=[];calls=0
    with host_server(assets,directory,policy=CONTROL) as backend:
        closing=backend.tokenize('</think>',add_special=False)
        if len(closing)!=1:raise RuntimeContractError('CLOSING_TOKEN_CHANGED')
        for case in cases:
            verify(directory)
            if backend.render_tokens(case['system'],case['user_message'])!=case['tokens']:raise RuntimeContractError('ENFR_TOKENIZER_CHANGED')
            if calls>=20:raise RuntimeContractError('ENFR_NEW_ALLOCATION_EXHAUSTED')
            body=request_body(case['tokens'],CAP);calls+=1
            audit={k:v for k,v in body.items() if k!='prompt'}
            audit.update(case=case['case'],language=case['language'],new_call_index=calls,
                cumulative_observed_call_index=frozen['prior_completed_calls']+calls,started_unix=time.time())
            with (directory/'native-calls.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(audit)+'\n')
            start=time.perf_counter();response=backend.request('/completion',body);parsed=emission(response,closing[0],CAP)
            script_flags=flags(parsed['final_only'],case['sources'])
            script_flags['language_classification_limit']='en indicates Latin script; does not distinguish French from English'
            row=dict(case=case['case'],language=case['language'],question=case['question'],sources=case['sources'],
                admission_state=case['admission_state'],generator_probe_without_admitted_evidence=case['generator_probe_without_admitted_evidence'],
                prefill_tokens=case['prefill_tokens'],evidence_tokens=case['evidence_tokens'],automatic_acceptance=False,
                host_generation_wall_ms=(time.perf_counter()-start)*1000,format_flags=script_flags,
                state='DIAGNOSTIC_COMPLETED_UNVERIFIED' if parsed['final_only'] and not parsed['truncated'] else 'DIAGNOSTIC_INCOMPLETE_UNVERIFIED',
                generator=dict(backend.metadata,diagnostic_profile='enfr-generator-diagnostic-v1',reasoning_budget_tokens=CAP),**parsed)
            records.append(row)
            with (directory/'records.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(case['case'],case['language'],row['state'],row['reasoning_end'],row['emitted_token_count'],'tokens',flush=True)
    verify(directory,full=True);render(directory,records)
    cells={}
    for lang in LANGUAGES:
        rs=[r for r in records if r['language']==lang]
        cells[lang]=dict(calls=len(rs),emitted=sum(r['emitted_token_count'] for r in rs),
            reasoning_partition=sum(r['reasoning_partition'] or 0 for r in rs),natural=sum(r['reasoning_end']=='NATURAL_BEFORE_CAP' for r in rs),
            forced=sum(r['reasoning_end']=='BUDGET_FORCED' for r in rs),truncated=sum(r['truncated'] for r in rs),
            generation_host_ms=sum(r['host_generation_wall_ms'] for r in rs))
    write(directory/'measurement-summary.json',dict(status='ENFR_BATCH_COMPLETE_SOURCE_REVIEW_PENDING',new_native_calls=calls,
        cumulative_observed_calls=frozen['prior_completed_calls']+calls,cells=cells,production_promotion=False))


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--assets-root',type=Path,required=True);p.add_argument('--freeze',action='store_true')
    a=p.parse_args();(freeze if a.freeze else run)(a.out.resolve(),a.assets_root.resolve())


if __name__=='__main__':main()
