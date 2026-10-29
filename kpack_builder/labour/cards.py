"""Deterministic search aids from French units;no evaluation/question input API."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import re
from .common import CorpusError,read_json,read_jsonl,sha_bytes,sha_file,write_json,write_jsonl
from .units import boundary_offsets

STOP=set('les des une dans pour avec est sont sur par aux leur cette cette qui que dont elle sans plus ses ces comme être été entre tout toute tous toutes ainsi lorsque peut doit ayant code travail article titre chapitre section dispositions'.split())
PROVENANCE=dict(machine_generated=True,method='extractive-prefix-and-static-question-templates-v1',model=None,
    prompt='cards.py literal templates;inputs ONLY French unit text,breadcrumb and source-anchored lexicon. No model/API calls.',date='2026-10-29',
    verification_status='extracted_candidate',use='search_only_never_cite_as_law',owner_verified=False)


def make_card(unit,lexicon):
    if unit.get('language')!='fr':raise CorpusError('ACTIVE_CARD_SOURCE_MUST_BE_FRENCH')
    text=unit['canonical_text']
    # A numbered marker before a capitalized clause("3. Toutefois") is not
    # itself a completed sentence. Do not leave an orphan list label in extracts.
    boundaries=[e for e in boundary_offsets(text) if e==len(text) or not re.search(r'(?:^|\s)(?:[0-9]+|[a-z])\.$',text[:e].rstrip())]
    possible=[e for e in boundaries if e>0 and len(text[:e].split())<=90]
    end=max(possible) if possible else next(e for e in boundaries if e>0)
    # An extract,not an inferred legal paraphrase. Prefix clipping is declared and
    # never replaces canonical evidence. It can omit qualifications;review flags
    # make that risk visible rather than calling it a complete explanation.
    extract=text[:end];truncated=end<len(text)
    summary_fr='Extrait de recherche : «'+extract.strip()+'». Le texte original reste nécessaire pour ses conditions et exceptions.'
    summary_ar=f'تضم هذه الوحدة مقتطفا من المادة {unit["article"]} في المصدر الفرنسي. الشروط والاستثناءات تؤخذ من النص الفرنسي الأصلي.'
    counts=Counter(w.lower() for w in re.findall(r'[^\W\d_]{4,}',text) if w.lower() not in STOP)
    keywords=[w for w,_ in sorted(counts.items(),key=lambda x:(-x[1],x[0]))[:8]]
    topic=unit['breadcrumb'].split(' › ')[-2] if ' › ' in unit['breadcrumb'] else f'Article {unit["article"]}'
    aliases=[r for r in lexicon if unit['article'] in r['target_articles']]
    ar=next((r['term'] for r in aliases if r['language']=='ar'),f'«{topic}»')
    hints=', '.join(keywords[:4]) or topic
    questions=[dict(language='fr',kind='formal',text=f"Que prévoit l'article {unit['article']} au sujet de {topic} ?"),
        dict(language='fr',kind='formal',text=f'Quelles règles concernent {topic} ?'),
        dict(language='fr',kind='lay',text=f'Je cherche à comprendre {hints} : que dit le texte ?'),
        dict(language='fr',kind='lay',text=f'Quelles conditions ou limites faut-il lire concernant {topic} ?'),
        dict(language='ar',kind='msa_navigation',text=f'ما الأحكام المتعلقة ب{ar}؟'),
        dict(language='darija',kind='darija_navigation',text=f'بغيت نفهم {ar}، شنو كايقول النص؟')]
    for i,q in enumerate(questions,1):q.update(id=unit['id']+f':q{i}',machine_generated=True)
    return dict(id=unit['id']+':card',unit_id=unit['id'],article=unit['article'],source_id=unit['article_id'],
        source_text_sha256=unit['text_sha256'],source_language='fr',summary_fr=summary_fr,summary_ar=summary_ar,
        summary_ar_kind='navigation_metadata_NOT_substantive_translation',summary_source_span=dict(start=0,end=end,text=extract,sha256=sha_bytes(extract.encode())),
        summary_extract_truncated=truncated,keywords=keywords,questions=questions,
        multilingual_topic_label_available=any(r['language']=='ar' for r in aliases),
        search_text=unit['breadcrumb']+'\n'+summary_fr+'\n'+' '.join(keywords)+'\n'+text,
        limitations=['Template questions are generic,not independently authored user intents','Arabic navigation can contain untranslated French heading',
        'Extract may omit qualifications;canonical evidence must be used for answers','Not a reproduction of LLM-authored HyPE summaries/questions'],**PROVENANCE)


def validate_cards(cards,units):
    by_id={u['id']:u for u in units}
    if len(cards)!=len(units) or {c['unit_id'] for c in cards}!=set(by_id):raise CorpusError('CARD_UNIT_COVERAGE')
    for c in cards:
        u=by_id[c['unit_id']];span=c['summary_source_span'];text=u['canonical_text']
        if c['source_text_sha256']!=u['text_sha256'] or text[span['start']:span['end']]!=span['text'] or sha_bytes(span['text'].encode())!=span['sha256']:
            raise CorpusError('CARD_SOURCE_BINDING')
        if not c['search_text'].endswith(text) or not 5<=len(c['questions'])<=8 or len({q['id'] for q in c['questions']})!=len(c['questions']):
            raise CorpusError('CARD_SEARCH_CONTRACT')
        if c['model'] is not None or c['use']!='search_only_never_cite_as_law':raise CorpusError('CARD_PROVENANCE')


def build(workspace):
    p=Path(workspace);freeze=read_json(p/'evaluation/dev-0002/freeze.json')
    if sha_file(p/'evaluation/dev-0002/dev.jsonl')!=freeze['sha256'] or not freeze['no_article_cards_exist_at_freeze']:raise CorpusError('EVAL_FREEZE_INVALID')
    units=read_jsonl(p/'extracted/units.jsonl');lexicon=read_jsonl(p/'extracted/lexicon.jsonl')
    # This pure function sees no evaluation questions,labels or retrieval scores.
    cards=[make_card(u,lexicon) for u in units];validate_cards(cards,units)
    write_jsonl(p/'extracted/search_cards.jsonl',cards)
    chosen=[]
    for c in cards:
        if c['article'] in [11,32,37,105,152,184,278,335,361,375,450,462,522,533,586]:chosen.append(c)
    for i in range(0,len(cards),max(1,len(cards)//60)):
        if cards[i] not in chosen:chosen.append(cards[i])
        if len(chosen)>=60:break
    chosen=chosen[:60]
    if len(chosen)!=60:raise CorpusError('CARD_REVIEW_SAMPLE_COVERAGE')
    selected={c['unit_id'] for c in chosen}
    write_jsonl(p/'reports/card-review-sample.jsonl',[dict(card=c,canonical_text=u['canonical_text'],source_start=u['source_start'],source_end=u['source_end'])
        for c,u in zip(cards,units,strict=True) if c['unit_id'] in selected])
    with (p/'reports/card-owner-review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['card_id','article','source_language','summary_fr','summary_ar_kind','owner_decision','owner_notes'])
        for c in cards:w.writerow([c['id'],c['article'],'fr',c['summary_fr'],c['summary_ar_kind'],'',''])
    write_json(p/'reports/cards.json',dict(status='SOURCE_CONTRACTS_PASS_MANUAL_SAMPLE_PENDING',cards=len(cards),questions=sum(len(c['questions']) for c in cards),
        source_language='fr',arabic_corpus_read=False,eval_sha256=freeze['sha256'],eval_question_inputs_to_author=0,
        template_summary_extracts_truncated=sum(c['summary_extract_truncated'] for c in cards),native_completions=0,
        limitations=['Arabic field is navigation metadata,not translated legal summary','Six deterministic templates per unit;HyPE effect may be weak or harmful',
        'Search-text contains source extracts twice;measure possible sparse noise','Manual60sample review pending;no owner verification']))
    return cards


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);a=p.parse_args();print('Cards:',len(build(a.workspace)))


if __name__=='__main__':main()
