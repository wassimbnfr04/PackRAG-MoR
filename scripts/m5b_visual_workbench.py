"""DEFERRED/UNEXECUTED after owner stopped corpus scaling; retained as WIP.

Read-only source crops and marker review planning; never auto-approves.
"""
import argparse
import json
from pathlib import Path
import re
from scripts.m5b_labour_corpus import HEADING,body_fragment,sha,write


def main():
    from PIL import Image,ImageDraw
    from pypdf import PdfReader
    p=argparse.ArgumentParser();p.add_argument('--corpus',type=Path,required=True)
    a=p.parse_args();c=a.corpus;out=c/'verified/workbench';out.mkdir(parents=True,exist_ok=False)
    old=json.loads((c/'reports/visual-review-plan.json').read_text(encoding='utf8'))
    articles=json.loads((c/'extracted/articles.json').read_text(encoding='utf8'));by_id={r['id']:r for r in articles}
    boundary={r['page']:r['footnote_cutoff_y'] for r in json.loads((c/'reports/footnote-rule-geometry.json').read_text(encoding='utf8'))}
    reader=PdfReader(c/'raw/adala-labour-code-2021.pdf');positions={};markers=[]
    for n,page in enumerate(reader.pages,1):
        line=[];ys=[];headings=[];small=[]
        def visit(text,cm,tm,font,size):
            if text=='\n':
                match=HEADING.fullmatch(''.join(line).strip())
                if match and ys:
                    headings.append((match['id'],max(ys)))
                line.clear();ys.clear()
            elif text and body_fragment(size,tm[5],boundary[n]):
                line.append(text)
                if text.strip():ys.append(tm[5])
            elif text.strip().isdigit() and 8<=size<12 and tm[5]>boundary[n]:
                small.append(dict(page=n,y=tm[5],marker=text))
        page.extract_text(visitor_text=visit)
        positions[n]=headings
        for marker in small:
            prior=[(i,y) for i,y in headings if y>=marker['y']-4]
            if prior:
                identifier=min(prior,key=lambda r:r[1])[0]
            else:
                active=[r['id'] for r in articles if r['page_start']<n<=r['page_end']]
                identifier=active[-1] if active else None
            if identifier is None:
                raise ValueError('UNLOCATED_MARKER_REQUIRES_REVIEW:'+repr(marker))
            markers.append(dict(marker,article=identifier))
    report=json.loads((c/'reports/completeness.json').read_text(encoding='utf8'))
    flagged={m['article'] for m in markers}|{'32','256','517','470'}|set(report['repeal_or_empty_markers'])
    chosen=sorted(set(old['sampled'])|flagged,key=lambda x:int(re.match(r'\d+',x)[0]))
    review=[];images=[]
    for identifier in chosen:
        row=by_id[identifier];parts=[]
        for n in range(row['page_start'],row['page_end']+1):
            source=Image.open(c/f'raw/page-{n:03}.png').convert('RGB');height=float(reader.pages[n-1].mediabox.height);width=float(reader.pages[n-1].mediabox.width)
            headings=positions[n];current=next((y for i,y in headings if i==identifier),None)
            after=[y for i,y in headings if current is not None and y<current-3 or current is None and i!=identifier]
            top=max(65,height-current-27) if current is not None else 65
            bottom=min(height-boundary[n],height-max(after)-27) if after else height-boundary[n]
            if bottom<=top:
                raise ValueError('INVALID_VISUAL_CROP:'+identifier)
            sx,sy=source.width/width,source.height/height
            crop=source.crop((int(45*sx),int(top*sy),int((width-40)*sx),int(bottom*sy)))
            label=Image.new('RGB',(crop.width,25),'white');ImageDraw.Draw(label).text((4,4),f'Article {identifier} | PDF page {n}',fill='black')
            parts.extend([label,crop])
        canvas=Image.new('RGB',(max(i.width for i in parts),sum(i.height for i in parts)),'white');y=0
        for im in parts:canvas.paste(im,(0,y));y+=im.height
        target=out/('article-'+identifier+'.png');canvas.save(target)
        images.append((identifier,target))
        review.append(dict(article=identifier,sampled=identifier in old['sampled'],flagged=identifier in flagged,
            pages=list(range(row['page_start'],row['page_end']+1)),crop=target.relative_to(c).as_posix(),reviewer='',decision='',notes=''))
    sheets=[]
    for index in range(0,len(images),4):
        group=images[index:index+4];opened=[Image.open(path).convert('RGB') for _,path in group]
        # Two columns, preserve full source resolution. Article586 may span
        # several pages and is deliberately its own tall sheet.
        if any(im.height>1600 for im in opened):
            for (identifier,path),im in zip(group,opened):
                sheets.append(dict(path=path.relative_to(c).as_posix(),articles=[identifier]))
            continue
        column=max(im.width for im in opened);heights=[max(im.height for im in opened[:2]),max([im.height for im in opened[2:]],default=0)]
        sheet=Image.new('RGB',(column*2,sum(heights)+20),'#dddddd')
        for j,im in enumerate(opened):sheet.paste(im,((j%2)*column,0 if j<2 else heights[0]+10))
        target=out/f'sheet-{index//4+1:03}.png';sheet.save(target)
        sheets.append(dict(path=target.relative_to(c).as_posix(),articles=[i for i,_ in group]))
    write(out/'precise-review-plan.json',dict(sampled=old['sampled'],articles=review,markers=markers,sheets=sheets,
        rationale='Original page-level candidate flagging was conservative. Every actual removed operative marker is now mapped to its article; all40 random samples plus every affected marker/article-number/table/repeal case remain required.',
        original_plan_sha256=sha((c/'reports/visual-review-plan.json').read_bytes())))
    print('Review articles',len(review),'sheets',len(sheets),'markers',len(markers),flush=True)


if __name__=='__main__':main()
