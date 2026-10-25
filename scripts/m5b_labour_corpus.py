"""Collection workspace for the fixed official Arabic source, never current law.

PDF font-based removal of footnotes/superscripts is recorded, not guessed from
digits. Canonical words are never stemmed, corrected or translated. Raw text,
filtered snapshot, offsets and visual review candidates remain separately owned.
Run PDF extraction with the bundled pypdf runtime; pure parsing has no PDF dep.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import subprocess

SOURCE_SHA='853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af'
EDITION='2021-02-09'
HEADING=re.compile(r'^المادة\s+(?P<id>[0-9]+(?:\s+مكرر(?:ة)?|\s*[-–]\s*[0-9]+)?)\s*$',re.M)
HIERARCHY=re.compile(r'^(الكتاب|القسم|الباب|الفرع|الفصل)')


def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def body_fragment(size,y,footnote_y):
    # A real operative heading (517) is13pt. Size alone is insufficient.
    return size>=12 and y>max(50,footnote_y)


def footnote_rule(rect,width):
    # Observed fixed-source rule: x380.47..524.49 on595pt pages. Table borders
    # at x298.01..435.31 are not footnotes. Keep this PDF-specific and versioned.
    return (140<=rect['x1']-rect['x0']<=148 and 0<rect['bottom']-rect['top']<=2
            and .62*width<rect['x0']<.66*width and rect['top']>200)


def parse_snapshot(snapshot,pages):
    headings=list(HEADING.finditer(snapshot));articles=[];hierarchy={};cursor=0
    for index,heading in enumerate(headings):
        identifier=re.sub(r'\s*[-–]\s*','-',heading['id'])
        for line in snapshot[cursor:heading.start()].splitlines():
            if HIERARCHY.match(line.strip()):
                level=HIERARCHY.match(line.strip())[1]
                hierarchy[level]=line.strip()
                levels=['الكتاب','القسم','الباب','الفرع','الفصل']
                for child in levels[levels.index(level)+1:]:
                    hierarchy.pop(child,None)
        end=headings[index+1].start() if index+1<len(headings) else len(snapshot)
        body=snapshot[heading.end():end]
        usable=[];paragraphs=[];part=[]
        for match in re.finditer(r'[^\n\f]+',body):
            line=match[0].strip()
            if not line:
                continue
            # Structural headings after an article are metadata for the next.
            # Preserve their raw text separately; never claim garbled headings
            # are verified context or silently repair them.
            if HIERARCHY.match(line) and ':' in line:
                break
            absolute_start=heading.end()+match.start()
            absolute_end=heading.end()+match.end()
            usable.append((line,absolute_start,absolute_end))
            if part and re.match(r'^(?:[-–]|[0-9]+\s*[-–])',line):
                paragraphs.append(part);part=[]
            part.append((line,absolute_start,absolute_end))
            if line.endswith(('.', '؛', ':')):
                paragraphs.append(part);part=[]
        if part:
            paragraphs.append(part)
        text='المادة '+identifier+'\n'+' '.join(x[0] for x in usable)
        start=heading.start();body_end=usable[-1][2] if usable else heading.end()
        page_ids=[p['page'] for p in pages if p['start']<body_end and p['end']>start]
        parts=[dict(id=identifier+':p'+str(i),text=' '.join(x[0] for x in group),start=group[0][1],end=group[-1][2],
                    boundary='PUNCTUATION_OR_NUMBERED_LINE_DEVELOPMENT_EXTRACTION') for i,group in enumerate(paragraphs,1)]
        articles.append(dict(id=identifier,text=text,text_sha256=sha(text.encode('utf8')),page_start=min(page_ids),page_end=max(page_ids),
            start=start,end=body_end,source_ranges=[[x[1],x[2]] for x in usable],paragraphs=parts,hierarchy=dict(hierarchy),
            edition=EDITION,verification='UNREVIEWED_EXTRACTION',canonical_policy='Original extracted wording; whitespace joined; footnote markers removed by PDF font metadata'))
        cursor=body_end
    return articles


def extract(source,out,renderer):
    from pypdf import PdfReader
    import pdfplumber
    if sha(source.read_bytes())!=SOURCE_SHA:
        raise ValueError('SOURCE_HASH_MISMATCH')
    out.mkdir(parents=True,exist_ok=False)
    for name in ('raw','extracted','reports','verified'):
        (out/name).mkdir()
    shutil.copyfile(source,out/'raw/adala-labour-code-2021.pdf')
    reader=PdfReader(source);geometry=pdfplumber.open(source);pages=[];filtered_parts=[];removed=[];headers=[];boundaries=[]
    for number,page in enumerate(reader.pages,1):
        raw=page.extract_text()
        (out/f'raw/page-{number:03}.txt').write_text(raw,encoding='utf8')
        fragments=[];line_kept=[False]
        gp=geometry.pages[number-1]
        rules=[r for r in gp.rects if footnote_rule(r,gp.width)]
        footnote_y=max([gp.height-r['top'] for r in rules],default=50)
        boundaries.append(dict(page=number,footnote_cutoff_y=footnote_y,rules=[dict(top=r['top'],x0=r['x0'],x1=r['x1']) for r in rules]))
        def visit(text,cm,tm,font,size):
            if not text:
                return
            if text=='\n':
                if line_kept[0]:
                    fragments.append(text)
                line_kept[0]=False
                return
            # Combine actual footnote-rule geometry with size; retain the13pt
            # operative heading517. Remove tiny superscripts, never guessed digits.
            if body_fragment(size,tm[5],footnote_y):
                fragments.append(text)
                line_kept[0]=True
                if size>=18 and text.strip():
                    headers.append(dict(page=number,y=tm[5],size=size,text=text))
            elif text.strip():
                removed.append(dict(page=number,y=tm[5],size=size,text=text,reason='FOOTNOTE_SUPERSCRIPT_OR_PAGE_FOOTER'))
        page.extract_text(visitor_text=visit)
        filtered=''.join(fragments)
        (out/f'extracted/page-{number:03}.txt').write_text(filtered,encoding='utf8')
        filtered_parts.append(filtered)
    snapshot='\n\f\n'.join(filtered_parts)
    position=0
    for number,text in enumerate(filtered_parts,1):
        pages.append(dict(page=number,start=position,end=position+len(text)))
        position+=len(text)+3
    (out/'extracted/snapshot.txt').write_text(snapshot,encoding='utf8')
    # Start at the first actual numbered article; introductory Dahir/preamble
    # remains preserved in raw/filtered pages, outside article retrieval units.
    articles=parse_snapshot(snapshot,pages)
    counts=Counter(a['id'] for a in articles)
    numeric=[int(a['id']) for a in articles if a['id'].isdigit()]
    report=dict(source_sha256=SOURCE_SHA,edition=EDITION,pages=len(reader.pages),article_count=len(articles),
        first=numeric[0],last=numeric[-1],missing=sorted(set(range(numeric[0],numeric[-1]+1))-set(numeric)),
        duplicates={n:c for n,c in counts.items() if c>1},suffixed=[a['id'] for a in articles if not a['id'].isdigit()],
        split_across_pages=[a['id'] for a in articles if a['page_start']!=a['page_end']],
        empty=[a['id'] for a in articles if len(a['text'])<20],
        replacement_character=[a['id'] for a in articles if '\ufffd' in a['text']],
        repeal_or_empty_markers=[a['id'] for a in articles if re.search(r'(?:منسوخ|ملغاة|تنسخ)',a['text'])],
        snapshot_sha256=sha(snapshot.encode('utf8')),normalization='font-based editorial removal plus whitespace only',
        completeness='EXTRACTION_REPORT_NOT_YET_VISUALLY_ACCEPTED',current_law=False,independent_review=False)
    # Superscript removal affecting operative pages must be reviewed, as must
    # the two apparent article-number anomalies in the unfiltered extraction.
    flagged_pages={r['page'] for r in removed if 8<=r['size']<12 and r['text'].strip().isdigit() and r['y']>50}
    flagged_pages|={18,74,125,135}
    flagged_articles=[a['id'] for a in articles if any(a['page_start']<=p<=a['page_end'] for p in flagged_pages)]
    sample=random.Random(20261025).sample([a['id'] for a in articles],min(40,len(articles)))
    review_ids=sorted(set(sample)|set(flagged_articles),key=lambda n:int(re.match(r'\d+',n)[0]))
    review_pages=sorted({p for a in articles if a['id'] in review_ids for p in range(a['page_start'],a['page_end']+1)})
    review=[dict(article=a['id'],sampled=a['id'] in sample,flagged=a['id'] in flagged_articles,
                 pages=list(range(a['page_start'],a['page_end']+1)),reviewer='',decision='',notes='') for a in articles if a['id'] in review_ids]
    write(out/'extracted/articles.json',articles);write(out/'extracted/page-offsets.json',pages)
    write(out/'reports/completeness.json',report);write(out/'reports/removed-font-fragments.json',removed)
    write(out/'reports/footnote-rule-geometry.json',boundaries)
    write(out/'reports/heading-font-fragments.json',headers);write(out/'reports/visual-review-plan.json',dict(seed=20261025,sampled=sample,flagged_pages=sorted(flagged_pages),review_pages=review_pages,articles=review))
    raw_lines=[dict(page=i,line=line) for i in range(1,len(reader.pages)+1) for line in (out/f'raw/page-{i:03}.txt').read_text(encoding='utf8').splitlines() if re.search(r'(?:تم تغيير|تم نسخ|الجريدة الرسمية|القانون رقم)',line)]
    write(out/'reports/amendment-references-extracted.json',raw_lines)
    (out/'reports/AMENDMENT_CHECK_TODO.md').write_text('# Owner amendment/currency verification pending\n\nFixed consolidation: 9 February 2021. Compare the recorded amendment references and every later amendment against the Bulletin Officiel; verify commencement and affected articles. This collection does not establish current law, completeness of subsequent amendments or expert approval. Official legislative-text provenance/license basis is retained from the prior source record; compilation/editorial and redistribution review remains an owner acceptance task before publication.\n',encoding='utf8')
    if report['missing'] or report['duplicates'] or report['empty'] or report['replacement_character']:
        raise ValueError('CORPUS_DISCREPANCY_BLOCKS_ACCEPTANCE: see completeness.json')
    # Preserve every page image, not only the sample. No network/source mutation.
    command=[str(renderer),'-r','100','-png',str(source.resolve()),str((out/'raw/page').resolve())]
    write(out/'reports/render-command.json',command)
    with (out/'reports/render-stderr.txt').open('wb') as log:
        subprocess.run(command,stderr=log,stdout=log,check=True)
    print(json.dumps(dict(articles=len(articles),sampled=40,review_articles=len(review),review_pages=len(review_pages)),ensure_ascii=False),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--renderer',type=Path,required=True)
    a=p.parse_args();extract(a.source,a.out,a.renderer)


if __name__=='__main__':
    main()
