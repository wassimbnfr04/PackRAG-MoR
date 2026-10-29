"""One hundred source-span rule REVIEW cards,never generated legal conclusions."""
import argparse
import csv
from pathlib import Path
import re
from .alignment import NUMBER_WORDS
from .common import CorpusError,read_jsonl,sha_bytes,write_json,write_jsonl
from .units import boundary_offsets

PRIORITY=[11,13,14,16,32,35,36,37,38,39,40,41,43,51,52,53,54,62,63,65,66,67,69,72,73,75,104,143,144,152,153,154,156,161,172,184,189,190,192,196,201,231,232,269,270,274,276,278,281,350,356,362,440,450,533,586]
WRITTEN='|'.join(sorted(NUMBER_WORDS['fr'],key=len,reverse=True))
VALUE=rf'(?:[0-9][0-9.,]*(?:\s+à\s+[0-9][0-9.,]*)?|(?:{WRITTEN})(?:(?:[- ]|\s+et\s+)(?:{WRITTEN}))*)'
QUANTITY=re.compile(rf'(?<!\w)(?P<value>{VALUE})\s*(?P<unit>heures?|jours?|semaines?|mois|années?|ans?|dirhams?|%|salariés?)(?=$|\W)',re.I)


def span(article,start,end):
    text=article['canonical_text'][start:end]
    return dict(source_id=article['id'],source_article=article['article'],source_edition=article['edition'],start=start,end=end,text=text,
        source_sha256=article['text_sha256'],span_sha256=sha_bytes(text.encode()))


def select_articles(topics,articles):
    chosen=[];valid={a['article'] for a in articles if a['canonical_text']}
    # Cover every topic first,then high-value procedural/quantity examples,then
    # remaining core seeds. Selection never reads evaluation questions/scores.
    candidates=[152,184,278]+[t['core_articles'][0] for t in topics]+PRIORITY+[n for t in topics for n in t['core_articles']]+sorted(valid)
    for n in candidates:
        if n in valid and n not in chosen:chosen.append(n)
        if len(chosen)==100:break
    if len(chosen)!=100:raise CorpusError('RULE_SELECTION_COUNT')
    return chosen


def make_rule(article,relations):
    text=article['canonical_text'];n=article['article'];first=next(e for e in boundary_offsets(text) if e>0)
    # The subject field is a source lead for reviewer parsing,not an inferred
    # actor. Imperative/passive sentences cannot be safely labeled by a regex.
    lead=span(article,0,first);conditions=[];exceptions=[];delegations=[];sanctions=[]
    for r in relations:
        if r['language']!='fr':continue
        if r['from_article']==n and r['type'] in ('condition_of','exception_of','delegates_to'):
            s=span(article,r['source_start'],r['source_end'])
            target={'condition_of':conditions,'exception_of':exceptions,'delegates_to':delegations}[r['type']]
            if s not in target:target.append(s)
        if r['type']=='penalty_for' and r['to_article']==n and r['target_kind']=='same_instrument_article':
            sanctions.append(dict(relation_id=r['id'],sanction_article=r['from_article'],verification_status=r['verification_status'],mandatory=False))
    quantities=[]
    for m in QUANTITY.finditer(text):
        quantities.append(dict(value=span(article,*m.span('value')),unit=span(article,*m.span('unit')),applies_to=span(article,0,len(text)),
            normalized_value=None,semantic_status='UNPARSED_CANDIDATE_RANGE_FRACTION_AND_APPLICABILITY_NEED_REVIEW'))
    return dict(id='rule:'+article['id'],article=n,source_id=article['id'],source_language='fr',subject=lead,
        subject_status='UNPARSED_SOURCE_LEAD_NOT_VERIFIED_ACTOR',rule=span(article,0,len(text)),conditions=conditions,exceptions=exceptions,
        quantities=quantities,linked_sanctions=sanctions,delegations=delegations,verification_status='extracted_candidate',owner_verified=False,
        machine_generated=True,method='literal-source-spans-and-qualified-marker-review-card-v1',model=None,prompt=None,date='2026-10-29',
        use='review_metadata_not_legal_evidence_or_automatic_reasoning',
        limitations=['Subject is unparsed source lead','Marker spans are not complete semantic condition/exception classification',
        'Quantity values/units literal;fractions,compound numbers,scope require human parsing','Linked sanctions are candidate references,not verified applicability'])


def validate_rules(rules,articles,*,expected_count=100):
    sources={a['id']:a for a in articles};seen=set()
    def check(value):
        if isinstance(value,dict):
            if 'span_sha256' in value:
                a=sources.get(value['source_id']);s,e=value['start'],value['end']
                if not a or not 0<=s<e<=len(a['canonical_text']) or a['canonical_text'][s:e]!=value['text'] or a['text_sha256']!=value['source_sha256'] or sha_bytes(value['text'].encode())!=value['span_sha256']:
                    raise CorpusError('RULE_SOURCE_SPAN_BINDING')
            for v in value.values():check(v)
        elif isinstance(value,list):
            for v in value:check(v)
    if len(rules)!=expected_count:raise CorpusError('RULE_COUNT')
    for r in rules:
        if r['id'] in seen or r['source_id'] not in sources or r['verification_status']!='extracted_candidate' or r['owner_verified']:
            raise CorpusError('RULE_REVIEW_BOUNDARY')
        seen.add(r['id']);check(r)


def build(workspace):
    p=Path(workspace);articles=read_jsonl(p/'extracted/articles_fr.jsonl');by_num={a['article']:a for a in articles}
    topics=read_jsonl(p/'extracted/topics.jsonl');relations=read_jsonl(p/'extracted/relations_candidates.jsonl')
    chosen=select_articles(topics,articles);rows=[make_rule(by_num[n],relations) for n in chosen];validate_rules(rows,articles)
    write_jsonl(p/'extracted/rule_cards.jsonl',rows)
    with (p/'reports/rule_cards_review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['id','article','subject_status','quantity_candidates','condition_candidates','exception_candidates','verification_status','owner_decision','owner_notes'])
        for r in rows:w.writerow([r['id'],r['article'],r['subject_status'],len(r['quantities']),len(r['conditions']),len(r['exceptions']),r['verification_status'],'',''])
    write_json(p/'reports/rule-cards.json',dict(status='PASS100SOURCE_SPAN_REVIEW_CARDS_NOT_SEMANTIC_PARSING_APPROVAL',articles=chosen,
        selection='152/184/278,onecoreseed per58topics,documented procedural/quantity priority list,remainingcoreseeds;no eval question input',
        all_topic_first_seeds_covered=all(t['core_articles'][0] in chosen for t in topics),
        quantity_candidates=sum(len(r['quantities']) for r in rows),owner_verified=0,
        limitations=['Subject fields intentionally UNPARSED,not fabricated actor labels','No normalized numeric/legal application claims',
        'Literal quote/spans not a production legal-rule reasoning engine','Candidate sanction links retain source relation review status']))
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);a=p.parse_args();print('Rule review cards:',len(build(a.workspace)))


if __name__=='__main__':main()
