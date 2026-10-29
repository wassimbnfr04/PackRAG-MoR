"""Auditable edition-difference signals, deliberately not legal equivalence."""
import argparse
from collections import Counter
import csv
import re
import shutil
import unicodedata
from pathlib import Path

from .common import CorpusError,article_id,read_json,read_jsonl,sha_bytes,sha_file,write_json,write_jsonl

AR_PDF_SHA='853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af'
AR_SNAPSHOT_SHA='ac91747ddf35089281d4290be6ab80f47ca939054582fd64aba8a86fb7c57771'
AR_SNAPSHOT_BYTES_SHA='7d634236d40f382ddff248717c30ec6d437414c42f3ed14a2c535b9e604be680'
NUMBER_WORDS={
 'fr':{'un':1,'une':1,'deux':2,'trois':3,'quatre':4,'cinq':5,'six':6,'sept':7,'huit':8,'neuf':9,
 'dix':10,'onze':11,'douze':12,'treize':13,'quatorze':14,'quinze':15,'seize':16,'vingt':20,
 'trente':30,'quarante':40,'cinquante':50,'soixante':60,'cent':100,'cents':100,'mille':1000,'million':1000000},
 'ar':{'واحد':1,'واحدة':1,'اثنان':2,'اثنين':2,'ثلاثة':3,'ثلاث':3,'أربعة':4,'أربع':4,
 'خمسة':5,'خمس':5,'ستة':6,'ست':6,'سبعة':7,'سبع':7,'ثمانية':8,'ثمان':8,'تسعة':9,'تسع':9,
 'عشرة':10,'عشر':10,'عشرين':20,'عشرون':20,'ثلاثين':30,'ثلاثون':30,'أربعين':40,'أربعون':40,
 'خمسين':50,'خمسون':50,'ستين':60,'ستون':60,'سبعين':70,'سبعون':70,'ثمانين':80,'ثمانون':80,
 'تسعين':90,'تسعون':90,'مائة':100,'مئة':100,'ألف':1000,'ألفين':2000,'آلاف':1000,'مليون':1000000}}
MARKERS={
 'favourable':{'fr':r'plus favorabl','ar':r'أكثر فائدة|أكثر نفع|أكثر ملاءمة'},
 'exception':{'fr':r'sauf|toutefois|dérogation|nonobstant|sous réserve','ar':r'باستثناء|استثناء|غير أن|خلافا|ما لم'},
 'condition':{'fr':r'à condition|lorsque|si\b','ar':r'شريطة|بشرط|إذا|متى'},
 'delegation':{'fr':r'voie réglementaire|décret|convention collective','ar':r'بنص تنظيمي|مرسوم|اتفاقية الشغل الجماعية'},
 'penalty':{'fr':r'amende|emprisonnement','ar':r'غرامة|حبس'},
 'definition':{'fr':r'on entend par|est considéré|sont considér','ar':r'يراد|يعتبر|تعتبر'}}


def quantities(text,language):
    """Keep every raw candidate/span. Word components are NOT combined amounts.

    'un/une' and Arabic inflections can be ambiguous or missed; this signal queue
    explicitly reports that limitation rather than calling it a numeric proof.
    """
    result=[]
    for m in re.finditer(r'\d+(?:[.,]\d+)?|[^\W\d_]+',text,re.UNICODE):
        raw=m[0];normalized=unicodedata.normalize('NFC',raw).lower()
        if raw[0].isdigit():
            value=''.join(str(unicodedata.digit(c)) if c.isdigit() else c for c in raw).replace(',','.')
            kind='digit'
        else:
            value=NUMBER_WORDS[language].get(normalized)
            if value is None and language=='ar' and normalized.startswith('و'):
                value=NUMBER_WORDS[language].get(normalized[1:])
            if value is None:continue
            value=str(value);kind='word_component_ambiguous'
        result.append(dict(start=m.start(),end=m.end(),raw=raw,value=value,kind=kind))
    return result


def signals(text,language):
    if not text:return dict(present=False,quantities=[],digit_signature=[],paragraphs=0,items=0,references=[],markers={})
    q=quantities(text,language)
    lead=r'\barticles?\s+' if language=='fr' else r'(?:المادة|المواد)\s+'
    references=[int(m[1]) for m in re.finditer(lead+r'([0-9]+)',text,re.I)]
    return dict(present=True,quantities=q,digit_signature=sorted(Counter(x['value'] for x in q if x['kind']=='digit').items()),
        paragraphs=len([p for p in re.split(r'\n\s*\n',text) if p.strip()]),
        items=len(re.findall(r'(?:^|\n)\s*(?:[0-9]+\s*[.)°-]|[-–])',text)),references=references,
        markers={k:len(re.findall(v[language],text,re.I)) for k,v in MARKERS.items()})


def compare(fr,ar):
    f=signals(fr,'fr');a=signals(ar,'ar');reasons=[]
    if not a['present']:status='ar_missing'
    elif not f['present']:status='fr_missing'
    else:
        for key in ('digit_signature','paragraphs','items','references','markers'):
            if f[key]!=a[key]:reasons.append(key)
        # Word components in different languages cannot be equated by counts.
        # Keep all spans in the detailed report,flag differing component values.
        if sorted(x['value'] for x in f['quantities'] if x['kind']!='digit')!=sorted(x['value'] for x in a['quantities'] if x['kind']!='digit'):
            reasons.append('number_word_components_heuristic')
        status='divergent_candidate' if reasons else 'equivalent_candidate'
    return dict(status=status,reasons=reasons,fr_signals=f,ar_signals=a,
        legal_equivalence_verified=False,owner_verified=False)


def verify_snapshot(path,bytes_sha,text_sha):
    # Historical extractor hashed its LF-normalized in-memory text, then Windows
    # wrote CRLF. Bind BOTH representations; offsets use normalized text only.
    text=Path(path).read_text(encoding='utf8')
    if sha_file(path)!=bytes_sha or sha_bytes(text.encode())!=text_sha:raise CorpusError('AR_SNAPSHOT_PIN_MISMATCH')
    return text


def verify_arabic(previous):
    previous=Path(previous);pdf=previous/'raw/adala-labour-code-2021.pdf';snapshot=previous/'extracted/snapshot.txt'
    if sha_file(pdf)!=AR_PDF_SHA:raise CorpusError('AR_SOURCE_PIN_MISMATCH')
    text=verify_snapshot(snapshot,AR_SNAPSHOT_BYTES_SHA,AR_SNAPSHOT_SHA)
    rows=read_json(previous/'extracted/articles.json')
    if [r['id'] for r in rows]!=list(map(str,range(1,590))):raise CorpusError('AR_ARTICLE_COVERAGE')
    for r in rows:
        if sha_bytes(r['text'].encode())!=r['text_sha256']:raise CorpusError('AR_ARTICLE_HASH')
        ranges=r['source_ranges']
        if not ranges or any(not 0<=s<e<=len(text) for s,e in ranges) or any(x[1]>y[0] for x,y in zip(ranges,ranges[1:])):
            raise CorpusError('AR_SOURCE_RANGES')
        reconstructed='المادة '+r['id']+'\n'+' '.join(text[s:e].strip() for s,e in ranges)
        if reconstructed!=r['text']:raise CorpusError('AR_SNAPSHOT_BINDING')
    return rows


def align(workspace,previous):
    workspace=Path(workspace);previous=Path(previous)
    for name in ('extracted/articles_ar.jsonl','reports/fr_ar_divergence.csv','reports/alignment.json'):
        if (workspace/name).exists():raise FileExistsError(name)
    ar=verify_arabic(previous);fr=read_jsonl(workspace/'extracted/articles_fr.jsonl')
    arabic=[];comparison=[]
    for f,a in zip(fr,ar,strict=True):
        if f['article']!=int(a['id']):raise CorpusError('ALIGNMENT_ORDER')
        n=f['article'];body=a['text'].split('\n',1)[1]
        arabic.append(dict(id=article_id(n,'ar','2021-02-09'),article=n,language='ar',edition='2021-02-09',
            canonical_text=a['text'],text_sha256=a['text_sha256'],source_pdf_sha256=AR_PDF_SHA,
            source_snapshot_sha256=AR_SNAPSHOT_SHA,source_record=a,verification_status='extracted_candidate',
            machine_generated=False,normalization_policy=a['canonical_policy']))
        comparison.append(dict(article=n,fr_id=f['id'],ar_id=arabic[-1]['id'],**compare(f['canonical_text'],body)))
    shutil.copyfile(previous/'raw/adala-labour-code-2021.pdf',workspace/'raw/adala-ar-2021.pdf')
    shutil.copyfile(previous/'extracted/snapshot.txt',workspace/'raw/adala-ar-2021-snapshot.txt')
    write_jsonl(workspace/'extracted/articles_ar.jsonl',arabic)
    write_jsonl(workspace/'reports/edition-signals.jsonl',comparison)
    with (workspace/'reports/fr_ar_divergence.csv').open('x',encoding='utf-8-sig',newline='') as out:
        fields=['article','fr_edition','ar_edition','status','signals','fr_text','ar_text','owner_decision','owner_notes']
        w=csv.DictWriter(out,fieldnames=fields);w.writeheader()
        for f,a,c in zip(fr,arabic,comparison,strict=True):w.writerow(dict(article=f['article'],fr_edition=f['edition'],ar_edition=a['edition'],
            status=c['status'],signals=';'.join(c['reasons']),fr_text=f['canonical_text'] or '[EDITORIAL REPEAL NOTICE] '+f['editorial_notice'],ar_text=a['canonical_text'],owner_decision='',owner_notes=''))
    write_json(workspace/'reports/alignment.json',dict(status='PASS_INTEGRITY_COMPARISON_CANDIDATES_ONLY',articles=589,
        statuses=dict(Counter(c['status'] for c in comparison)),ar_pdf_sha256=AR_PDF_SHA,ar_snapshot_normalized_text_sha256=AR_SNAPSHOT_SHA,
        ar_snapshot_file_sha256=AR_SNAPSHOT_BYTES_SHA,offset_coordinate_system='Unicode scalar offsets in LF-normalized historical snapshot',
        previous_extraction=str(previous),normalization='Reuse byte/hash-verified historical extraction; each source range reconstructs article text; no silent correction.',
        limitations=['No semantic bilingual equivalence check','Different editions2011vs2021','Number-word COMPONENT lexicon is incomplete and ambiguous;not composed quantities',
        'Paragraph counts reflect different extraction layouts','Reference signal captures lead number only;phase5 adds full lists/ranges','Arabic internal split words remain as extracted','Visual extraction acceptance remains pending'],
        owner_verified=False,legal_currency_verified=False))
    return comparison


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--previous-ar',type=Path,required=True)
    a=p.parse_args();print(Counter(r['status'] for r in align(a.workspace,a.previous_ar)))


if __name__=='__main__':main()
