"""PDF-backed hierarchy metadata, never a replacement for canonical articles."""
import argparse
from pathlib import Path
import re
import subprocess

from .common import CorpusError,article_id,read_json,sha_file,write_json,write_jsonl
from .ingest import FR_PDF_SHA

# A reference such as «livre II de la présente loi» is body text, not a
# boundary. Source headings end after the ordinal or delimit their title by :.
STRUCTURAL=re.compile(r'^(Livre|Titre|Chapitre|Section|Sous[- ]section)\s+(?:préliminaire|premier|[IVXLCDMil]+|[0-9]+)\s*(?::|$)',re.I)
ARTICLE=re.compile(r'^Article\s*(premier|[0-9]+)\s*$',re.I)
LEVELS={'livre':0,'titre':1,'chapitre':2,'section':3,'sous-section':4,'sous section':4}


def append_fragment(pieces,sizes,ys,fragment,size,y):
    """Keep inter-run spaces even when the PDF assigns them a smaller font."""
    content=fragment.rstrip('\r\n')
    if size>=13 and content.strip():
        pieces.append(content);sizes.append(round(size,2));ys.append(float(y))
    elif content and content.isspace() and pieces:
        pieces.append(content)


def extract_pdf_lines(path):
    from pypdf import PdfReader
    reader=PdfReader(path);result=[]
    for page_number,page in enumerate(reader.pages,1):
        pieces=[];sizes=[];ys=[]
        def finish():
            text=''.join(pieces).strip()
            if text:result.append(dict(page=page_number,line=len(result)+1,text=text,sizes=sorted(set(sizes)),y=max(ys),page_height=float(page.mediabox.height)))
            pieces.clear();sizes.clear();ys.clear()
        def visit(text,cm,tm,font,size):
            # This pinned French PDF uses14.04body,15article labels,16/18headings;
            # editorial footnotes/page numbers are<=12. Only hierarchy uses this
            # filter; the owner's canonical article strings are untouched.
            for fragment in text.splitlines(keepends=True):
                append_fragment(pieces,sizes,ys,fragment,size,tm[5])
                if fragment.endswith(('\n','\r')):finish()
        page.extract_text(visitor_text=visit);finish()
    return result,len(reader.pages)


def derive_hierarchy(lines,*,article_count=589,article_pages=None):
    nodes=[];assignments=[];stack={};pending=None;last=0;active=False
    def flush():
        nonlocal pending
        if pending is None:return
        level=pending['level']
        for key in list(stack):
            if key>=level:del stack[key]
        pending.update(id=f'MA-65-99:fr:2011-10-26:h{len(nodes)+1:03}',
            label=' '.join(pending.pop('label_lines')),parent_id=stack[max(stack)]['id'] if stack else None,
            first_article=last+1,verification_status='extracted_candidate',
            justification='Pinned French PDF structural marker;source lines/font/page retained. Not owner verified.')
        nodes.append(pending);stack[level]=pending;pending=None
    for line in lines:
        text=line['text'];structural=STRUCTURAL.match(text)
        if structural:
            if not active:
                if structural[1].lower()!='livre':continue
                active=True
            flush();level=LEVELS[structural[1].lower()]
            pending=dict(level=level,label_lines=[text],source_page=line['page'],source_y=line['y'],
                page_height=line['page_height'],source_lines=[line['line']])
            continue
        if not active:continue
        heading=ARTICLE.match(text)
        # A standalone body reference must not become a numbered article label.
        n=(1 if heading[1].lower()=='premier' else int(heading[1])) if heading else None
        normal_font=any(abs(size-15)<.1 for size in line['sizes'])
        # Some operative labels in this source use body typography. Require
        # expected sequence AND the owner's independently recorded PDF page range;
        # expose every such fallback for rendered-page review,never silently guess.
        pages=(article_pages or {}).get(n,())
        fallback=heading and n==last+1 and len(pages)==2 and pages[0]<=line['page']<=pages[1]
        if heading and (normal_font or fallback):
            flush()
            if n!=last+1:raise CorpusError(f'PDF_ARTICLE_SEQUENCE:{last}->{n}')
            if not stack:raise CorpusError('ARTICLE_WITHOUT_HIERARCHY')
            path=[stack[k] for k in sorted(stack)]
            assignments.append(dict(id=article_id(n),article=n,language='fr',edition='2011-10-26',
                hierarchy_path=[p['id'] for p in path],leaf_node_id=path[-1]['id'],
                breadcrumb='Code du travail › '+' › '.join(p['label'] for p in path)+f' › Article {n}',
                pdf_article_page=line['page'],pdf_article_label=text,verification_status='extracted_candidate'))
            if not normal_font:assignments[-1]['typography_review']='BODY_FONT_LABEL_EXPECTED_SEQUENCE_AND_PROVENANCE_PAGE'
            last=n
        elif pending and text:
            pending['label_lines'].append(text);pending['source_lines'].append(line['line'])
    flush()
    if last!=article_count or len(assignments)!=article_count:raise CorpusError('HIERARCHY_ARTICLE_COVERAGE_MISMATCH')
    for i,node in enumerate(nodes):
        following=next((n for n in nodes[i+1:] if n['level']<=node['level']),None)
        node['last_article']=following['first_article']-1 if following else article_count
        if not 1<=node['first_article']<=node['last_article']<=article_count:raise CorpusError('EMPTY_OR_OVERLAPPING_HIERARCHY_RANGE')
    by_id={n['id']:n for n in nodes}
    for row in assignments:
        if not all(by_id[k]['first_article']<=row['article']<=by_id[k]['last_article'] for k in row['hierarchy_path']):
            raise CorpusError('HIERARCHY_PATH_RANGE_MISMATCH')
    return nodes,assignments


def load_ar_crosscheck(path,enabled=False):
    return read_json(path) if enabled else []


def extract(workspace,renderer,*,archival_ar=False):
    workspace=Path(workspace).resolve();pdf=workspace/'raw/adala-fr-2011.pdf'
    if sha_file(pdf)!=FR_PDF_SHA:raise CorpusError('FRENCH_REFERENCE_PIN_MISMATCH')
    for name in ('extracted/hierarchy.jsonl','extracted/article_hierarchy_fr.jsonl','reports/hierarchy.json'):
        if (workspace/name).exists():raise FileExistsError('No overwrite:'+name)
    records=[__import__('json').loads(s) for s in (workspace/'extracted/articles_fr.jsonl').read_text(encoding='utf8').splitlines()]
    page_map={r['article']:r['source_record'].get('adala_comparison_pages',()) for r in records}
    lines,page_count=extract_pdf_lines(pdf);nodes,assignments=derive_hierarchy(lines,article_pages=page_map)
    write_jsonl(workspace/'reports/pdf-hierarchy-lines.jsonl',lines)
    write_jsonl(workspace/'extracted/hierarchy.jsonl',nodes)
    write_jsonl(workspace/'extracted/article_hierarchy_fr.jsonl',assignments)
    images=workspace/'reports/heading-pages';images.mkdir(exist_ok=False)
    pages=sorted({n['source_page'] for n in nodes})
    renders=[]
    for page in pages:
        prefix=images/f'fr-{page:03}'
        command=[str(renderer),'-f',str(page),'-l',str(page),'-r','85','-png','-singlefile',str(pdf),str(prefix)]
        result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        renders.append(dict(page=page,path=str(prefix.relative_to(workspace))+'.png',sha256=sha_file(prefix.with_suffix('.png')),
            command=command,stderr=result.stderr.decode('utf8',errors='replace')))
    # Old Arabic snapshot gives a structural cross-check only, not a translation
    # or equivalence decision. Do not alter French labels to match another edition.
    root=Path(__file__).resolve().parents[2]
    previous=root/'artifacts/m5b/labour-code-corpus-0003/extracted/articles.json'
    ar=load_ar_crosscheck(previous,archival_ar)
    cross=[dict(article=r['article'],fr_page=r['pdf_article_page'],fr_leaf=r['leaf_node_id'],
        arabic_hierarchy_candidate=next((a.get('hierarchy',{}) for a in ar if a['id']==str(r['article'])),{}),
        status='UNVERIFIED_CROSS_EDITION_STRUCTURE_ONLY') for r in assignments]
    write_jsonl(workspace/'reports/hierarchy-ar-crosscheck.jsonl',cross)
    write_json(workspace/'reports/hierarchy.json',dict(status='PASS_STRUCTURAL_COVERAGE_VISUAL_REVIEW_PENDING',
        source_sha256=FR_PDF_SHA,pdf_pages=page_count,heading_nodes=len(nodes),boundary_pages=pages,
        articles_mapped=len(assignments),missing=[],duplicates=[],range_mismatches=[],renders=renders,
        typography_review=[dict(article=r['article'],page=r['pdf_article_page'],reason=r['typography_review']) for r in assignments if 'typography_review' in r],
        font_filter='French hierarchy only:retain>=13pt;prefer15ptlabels;body-font fallback requires sequence+owner provenance page. Canonical text unchanged.',
        owner_verified=False,source_reused_for_ar_crosscheck=str(previous) if ar else None))
    return nodes,assignments


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--renderer',type=Path,required=True)
    p.add_argument('--archival-ar',action='store_true',help='Optional historical cross-edition audit;not an active source.')
    args=p.parse_args();nodes,rows=extract(args.workspace,args.renderer,archival_ar=args.archival_ar)
    print('PDF hierarchy:',len(nodes),'nodes;',len(rows),'articles;boundary images rendered',flush=True)


if __name__=='__main__':main()
