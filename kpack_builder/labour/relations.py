"""Typed,span-bound relation candidates. Detection is not dependency approval."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import re
from .common import CorpusError,read_jsonl,sha_bytes,write_json,write_jsonl

LEADS={'fr':r'\barticles?\s+', 'ar':r'(?:ال|لل|بال|كال)(?:مادة|مواد)\s+'}
CONNECTOR=r'\s*(,|et|à|a|و|إلى|الى|[-–])\s*([0-9]+)'
MARKERS={
 'delegates_to':{'fr':r'voie réglementaire|décret|convention collective(?: de travail)?','ar':r'بنص تنظيمي|مرسوم|اتفاقية الشغل الجماعية'},
 'exception_of':{'fr':r'\bsauf\b|toutefois|sous réserve|par dérogation|nonobstant|plus favorabl\w*','ar':r'باستثناء|استثناء|غير أن|خلافا|ما لم|أكثر فائدة'},
 'condition_of':{'fr':r'à condition|lorsque|\bsi\b','ar':r'شريطة|بشرط|إذا|متى'},
 'defines':{'fr':r'on entend par|est considér\w*|sont considér\w*','ar':r'يراد|يعتبر|تعتبر'}}


def reference_spans(text,language):
    result=[]
    for lead in re.finditer(LEADS[language]+r'([0-9]+)',text,re.I):
        numbers=[int(lead[1])];end=lead.end();ranges=[]
        while True:
            m=re.match(CONNECTOR,text[end:],re.I)
            if not m:break
            n=int(m[2]);connector=m[1].lower()
            if connector in ('à','a','إلى','الى','-','–'):
                if n<numbers[-1] or n-numbers[-1]>589:raise CorpusError('INVALID_REFERENCE_RANGE')
                ranges.append([numbers[-1],n]);numbers.extend(range(numbers[-1]+1,n+1))
            else:numbers.append(n)
            end+=m.end()
        # External code mentions are unresolved,not silently rebound to this law.
        tail=text[end:end+120]
        external=bool(re.match(r'\s+(?:du code|du dahir|de la loi\s+(?:n°|nº)|من قانون|من ظهير)',tail,re.I))
        result.append(dict(start=lead.start(),end=end,raw=text[lead.start():end],numbers=list(dict.fromkeys(numbers)),ranges=ranges,external=external))
    return result


def enclosing_sentence(text,start,end):
    left=max(text.rfind('\n',0,start),text.rfind('. ',0,start))
    left=0 if left<0 else left+(2 if text[left:left+2]=='. ' else 1)
    endings=[v for v in (text.find('\n',end),text.find('. ',end)) if v>=0]
    return left,min(endings)+1 if endings else len(text)


def extract_article(row):
    text=row['canonical_text']
    if text is None:return []
    language=row['language'];offset=0
    if language=='ar' and text.startswith('المادة ') and '\n' in text:offset=text.index('\n')+1
    body=text[offset:];out=[];penalty=bool(re.search(r'amende de|غرامة',body,re.I))
    def add(kind,start,end,**extra):
        start+=offset;end+=offset
        value=dict(from_id=row['id'],from_article=row['article'],language=language,edition=row['edition'],type=kind,
            source_start=start,source_end=end,source_text=text[start:end],source_sha256=row['text_sha256'],
            mandatory=False,verification_status='extracted_candidate',owner_verified=False,
            machine_generated=True,method='explicit-reference-and-marker-parser-v1',model=None,prompt=None,date='2026-10-29',
            justification='Source-bound lexical/structural candidate;semantic necessity and applicability NOT verified.',**extra)
        value['id']='rel:'+sha_bytes((str(value)).encode())[:24];out.append(value)
    for ref in reference_spans(body,language):
        for n in ref['numbers']:
            target='external_unresolved' if ref['external'] or not 1<=n<=589 else 'same_instrument_article'
            add('references',ref['start'],ref['end'],target_kind=target,to_article=n,raw_reference=ref['raw'],expanded_ranges=ref['ranges'])
            if penalty and target=='same_instrument_article':
                add('penalty_for',ref['start'],ref['end'],target_kind=target,to_article=n,
                    applicability='Candidate sanction scope;not every cited article is necessarily the penalized rule.')
    for kind,patterns in MARKERS.items():
        for m in re.finditer(patterns[language],body,re.I):
            s,e=enclosing_sentence(body,m.start(),m.end())
            add(kind,s,e,target_kind='external_authority' if kind=='delegates_to' else 'unresolved_semantic_relation',to_article=None,
                marker=m[0],marker_start=offset+m.start(),marker_end=offset+m.end(),
                applicability='Qualification/delegation span for review,not a resolved graph edge or substitute for missing decree.')
    scope_pattern=r'\b(?:livre|titre|chapitre|section)\s+(?:[IVXLCDM]+|premier)\b|présente loi' if language=='fr' else r'هذا القانون|الكتاب\s+\S+|الباب\s+\S+'
    for m in re.finditer(scope_pattern,body,re.I):
        add('references',m.start(),m.end(),target_kind='instrument_or_structural_scope_unresolved',to_article=None,
            applicability='Scope reference is preserved;no guessed article expansion.')
    return out


def validate_relations(relations,articles):
    by_id={r['id']:r for r in articles};seen=set()
    for r in relations:
        if (r['type'] not in {'references','penalty_for','defines','delegates_to','exception_of','condition_of'} or
            r['target_kind'] not in {'same_instrument_article','external_unresolved','external_authority','unresolved_semantic_relation','instrument_or_structural_scope_unresolved'} or
            type(r['mandatory']) is not bool):raise CorpusError('RELATION_TYPE_OR_SCOPE')
        if r['target_kind']=='same_instrument_article' and (type(r['to_article']) is not int or not 1<=r['to_article']<=589):raise CorpusError('RELATION_TARGET')
        if r['id'] in seen or r['from_id'] not in by_id:raise CorpusError('RELATION_ID_OR_SOURCE')
        seen.add(r['id']);a=by_id[r['from_id']];s,e=r['source_start'],r['source_end']
        if a['text_sha256']!=r['source_sha256'] or not 0<=s<e<=len(a['canonical_text']) or a['canonical_text'][s:e]!=r['source_text']:
            raise CorpusError('RELATION_SOURCE_BINDING')
        if r['mandatory'] and (r['verification_status'] not in ('dev_reviewed','owner_verified') or not r.get('justification') or not r.get('applicability') or r['to_article'] is None):
            raise CorpusError('UNREVIEWED_MANDATORY_RELATION')
        if r['verification_status']=='owner_verified' and not r.get('owner_review_record'):raise CorpusError('FABRICATED_OWNER_REVIEW')


def build(workspace,*,archival_ar=False):
    p=Path(workspace);articles=read_jsonl(p/'extracted/articles_fr.jsonl')
    if archival_ar:articles+=read_jsonl(p/'extracted/articles_ar.jsonl')
    rows=[v for a in articles for v in extract_article(a)]
    validate_relations(rows,articles)
    write_jsonl(p/'extracted/relations_candidates.jsonl',rows)
    fields=['id','from_article','language','edition','type','to_article','target_kind','source_start','source_end','source_text','mandatory','verification_status','owner_decision','owner_justification','owner_applicability']
    with (p/'reports/relations_review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow({k:r.get(k,'') for k in fields})
    write_json(p/'reports/relations.json',dict(status='PASS_SOURCE_BOUND_CANDIDATES_NOT_DEPENDENCY_APPROVAL',relations=len(rows),
        by_language_type=dict(Counter(r['language']+'/'+r['type'] for r in rows)),mandatory=0,owner_verified=0,
        limitations=['List/range references are not exhaustive anaphora resolution','External codes/decrees remain unresolved',
        'Arabic fused conjunctions and extraction spacing can hide references','Marker spans do not establish semantic exception direction',
        'No reference made mandatory merely because it exists;review worksheet required before dependency approval']))
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--archival-ar',action='store_true',help='Optional historical edition comparison only.')
    a=p.parse_args();print('Candidate relations:',len(build(a.workspace,archival_ar=a.archival_ar)))


if __name__=='__main__':main()
