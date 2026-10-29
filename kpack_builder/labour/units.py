"""Source-contiguous article units measured with the actual two tokenizers."""
import argparse
from contextlib import contextmanager
import csv
from pathlib import Path
import re
import tempfile
import time

from .common import CorpusError,read_jsonl,sha_bytes,write_json,write_jsonl


def boundary_offsets(text):
    # Numbered clauses/paragraphs first. Sentence or list-punctuation boundaries
    # are an explicit fallback for flattened collection paragraphs(450/586).
    # Never split decimal points,words or arbitrary character windows.
    starts={0,len(text)}
    for m in re.finditer(r'\n+(?=\S)|;\s+(?=\S)|[.!?]\s+(?=[A-ZÀ-Ü«])',text):starts.add(m.end())
    return sorted(starts)


def split_spans(text,prefix,granite_count,*,word_target=250,token_cap=512):
    def fits(s,e):return granite_count(prefix+text[s:e])<=token_cap
    if len(text.split())<=word_target and fits(0,len(text)):return [(0,len(text),'whole_article')]
    boundaries=boundary_offsets(text);result=[];start=0
    while start<len(text):
        possible=[e for e in boundaries if e>start and len(text[start:e].split())<=word_target and fits(start,e)]
        if not possible:
            # A single real clause can exceed the word heuristic but must still
            # fit the hard tokenizer limit. Otherwise stop for source review.
            next_boundary=next(e for e in boundaries if e>start)
            if not fits(start,next_boundary):raise CorpusError('INDIVISIBLE_CLAUSE_EXCEEDS_EMBEDDING_LIMIT')
            end=next_boundary
        else:end=max(possible)
        result.append((start,end,'structural_boundary'));start=end
    if ''.join(text[s:e] for s,e,_ in result)!=text:raise CorpusError('UNIT_SPAN_COVERAGE')
    return result


def validate_units(units,articles):
    expected={r['article']:r for r in articles if r['canonical_text'] is not None};grouped={};ids=set()
    for u in units:
        if u['id'] in ids or u['article'] not in expected:raise CorpusError('UNIT_ID_OR_ARTICLE')
        ids.add(u['id']);grouped.setdefault(u['article'],[]).append(u)
    if set(grouped)!=set(expected):raise CorpusError('UNIT_ARTICLE_COVERAGE')
    for n,a in expected.items():
        text=a['canonical_text'];digest=sha_bytes(text.encode());rows=sorted(grouped[n],key=lambda r:r['part']);end=0
        if digest!=a['text_sha256']:raise CorpusError('ARTICLE_CANONICAL_HASH')
        for i,u in enumerate(rows,1):
            s,e=u['source_start'],u['source_end']
            if (type(s) is not int or type(e) is not int or not 0<=s<e<=len(text) or s!=end or
                u['part']!=i or u['parts']!=len(rows) or u['article_id']!=a['id'] or
                u['source_text_sha256']!=digest or u['canonical_text']!=text[s:e] or
                u['text_sha256']!=sha_bytes(text[s:e].encode())):raise CorpusError('UNIT_SOURCE_BINDING')
            end=e
        if end!=len(text):raise CorpusError('UNIT_SPAN_COVERAGE')


@contextmanager
def tokenizer_backend(root,run):
    from scripts.m5_host_runtime import host_server
    from product.packrag.plain_policy import PLAIN_FR_V2
    counts={}
    with host_server(Path(root).parent,Path(run),policy=PLAIN_FR_V2) as backend:
        original=backend.request
        def request(endpoint,body=None):
            if endpoint not in ('/health','/props','/tokenize','/apply-template'):raise CorpusError('NATIVE_COMPLETION_FORBIDDEN')
            counts[endpoint]=counts.get(endpoint,0)+1
            return original(endpoint,body)
        backend.request=request
        backend.generate=lambda *a,**k:(_ for _ in ()).throw(CorpusError('NATIVE_COMPLETION_FORBIDDEN'))
        yield backend,counts


def build(workspace,run):
    from product.packrag.embedding import GraniteEncoder,document_input
    root=Path(__file__).resolve().parents[2];workspace=Path(workspace);run=Path(run);run.mkdir(exist_ok=False)
    (run/'runtime-temp').mkdir();tempfile.tempdir=str((run/'runtime-temp').resolve())
    if (workspace/'extracted/units.jsonl').exists():raise FileExistsError('units exist')
    start=time.perf_counter();encoder=GraniteEncoder(root.parent/'models/v1.3/granite')
    count=lambda s:len(encoder.tokenizer.encode(s,add_special_tokens=True).ids)
    articles=read_jsonl(workspace/'extracted/articles_fr.jsonl');hierarchy={r['article']:r for r in read_jsonl(workspace/'extracted/article_hierarchy_fr.jsonl')}
    units=[];lengths=[];notices=[]
    with tokenizer_backend(root,run) as (backend,requests):
        for row in articles:
            text=row['canonical_text'];h=hierarchy[row['article']]
            if text is None:
                notices.append(dict(article=row['article'],id=row['id'],kind='editorial_notice_not_retrievable_law',notice=row['editorial_notice'],hash=row['notice_sha256']))
                continue
            prefix=document_input('Code du travail',f"Article {row['article']}",h['breadcrumb'],'')
            bare_prefix=document_input('Code du travail',f"Article {row['article']}",'','')
            spans=split_spans(text,prefix,count)
            for i,(s,e,method) in enumerate(spans,1):
                part=text[s:e];uid=row['id']+(f':p{i:02}' if len(spans)>1 else '')
                unit=dict(id=uid,article=row['article'],article_id=row['id'],parent_id=row['id'] if len(spans)>1 else None,
                    part=i,parts=len(spans),canonical_text=part,source_start=s,source_end=e,source_text_sha256=row['text_sha256'],
                    text_sha256=sha_bytes(part.encode()),breadcrumb=h['breadcrumb'],hierarchy_path=h['hierarchy_path'],
                    language='fr',edition='2011-10-26',split_method=method,verification_status='extracted_candidate',
                    reference_list=row['article']==586,source_page_start=row['source_record'].get('adala_comparison_pages',[None,None])[0],
                    source_page_end=row['source_record'].get('adala_comparison_pages',[None,None])[1])
                units.append(unit)
                lengths.append(dict(unit_id=uid,article=row['article'],part=i,parts=len(spans),words=len(part.split()),
                    granite_canonical=count(bare_prefix+part),granite_breadcrumb=count(prefix+part),
                    lfm_canonical=len(backend.tokenize(bare_prefix+part,add_special=False)),lfm_breadcrumb=len(backend.tokenize(prefix+part,add_special=False)),
                    source_start=s,source_end=e,split_method=method))
            if row['article']%100==0:print('Measured article',row['article'],flush=True)
        metadata=dict(backend=backend.metadata,requests=requests,native_completions=0)
    validate_units(units,articles)
    write_jsonl(workspace/'extracted/units.jsonl',units);write_jsonl(workspace/'extracted/notices.jsonl',notices)
    with (workspace/'reports/token_lengths.csv').open('x',encoding='utf8',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(lengths[0]));w.writeheader();w.writerows(lengths)
    write_json(workspace/'reports/units.json',dict(status='PASS_CANONICAL_SPANS_AND_ACTUAL_TOKEN_COUNTS',articles_with_text=588,
        units=len(units),notice_records=notices,split_articles=sorted({u['article'] for u in units if u['parts']>1}),
        max_granite=max(r['granite_breadcrumb'] for r in lengths),max_lfm=max(r['lfm_breadcrumb'] for r in lengths),
        tokenizer=metadata,seconds=time.perf_counter()-start,
        limitations=['French physical evidence units;Arabic separate edition records','250words is heuristic;actual512Granite hard cap governs',
        'Flattened paragraphs may require sentence or semicolon boundaries;see source spans','No generated answers or phone measurements']))
    print('Units complete:',len(units),'from588canonical bodies;1notice excluded',flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--run',type=Path,required=True)
    a=p.parse_args();build(a.workspace,a.run)


if __name__=='__main__':main()
