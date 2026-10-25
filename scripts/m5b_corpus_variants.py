"""DEFERRED/UNEXECUTED after owner stopped corpus scaling; retained as WIP.

Build signed development representations from an accepted extraction snapshot.
No such acceptance/build occurred in this task; do not resume without owner scope.
"""
import argparse
import json
from pathlib import Path
import time

from kpack_builder.core import canonical,sha
from kpack_builder.research import build_pack
from product.packrag.config import file_sha
from product.packrag.embedding import GraniteEncoder
from scripts.labour_code_fixture import SOURCE_URL,SOURCE_SHA
from scripts.m5_host_runtime import host_server


def variant_rows(articles,variant):
    if variant not in ('V1','V2','V3'):
        raise ValueError('UNKNOWN_REPRESENTATION')
    rows=[]
    for article in articles:
        number=article['id'];pieces=[article] if variant=='V1' else article['paragraphs']
        for index,piece in enumerate(pieces,1):
            identifier='a'+number+('' if variant=='V1' else '-p'+str(index))
            header='المغرب | مدونة الشغل | القانون 65.99 | المادة '+number if variant=='V3' else ''
            rows.append(dict(id=identifier,source_id='labour-code-2021',article=number,parent='article-'+number,
                text=piece['text'],title='المادة '+number,section=header,context_header=header,
                locator='المادة '+number+' | PDF '+str(article['page_start'])+'-'+str(article['page_end'])+('' if variant=='V1' else ' | passage '+str(index)),
                start=piece['start'],end=piece['end'],page_start=article['page_start'],page_end=article['page_end'],
                instrument_aliases=['مدونة الشغل','القانون 65.99'],paragraph_id=piece.get('id') if variant!='V1' else None,
                raw_hierarchy_not_used_in_header=article['hierarchy']))
    return rows


def load_accepted_corpus(corpus):
    report=json.loads((corpus/'reports/completeness.json').read_text(encoding='utf8'))
    for key in ('missing','duplicates','empty','replacement_character'):
        if report[key]:
            raise ValueError('UNRESOLVED_CORPUS_DISCREPANCY:'+key)
    review=json.loads((corpus/'verified/review.json').read_text(encoding='utf8'))
    plan=json.loads((corpus/'reports/visual-review-plan.json').read_text(encoding='utf8'))
    if review['snapshot_sha256']!=report['snapshot_sha256'] or review['articles_sha256']!=file_sha(corpus/'extracted/articles.json'):
        raise ValueError('CORPUS_REVIEW_BINDING_CHANGED')
    expected={r['article'] for r in plan['articles']}
    accepted={r['article'] for r in review['articles'] if r['decision']=='PASS_EXTRACTION_WITH_DOCUMENTED_LIMITS' and r['reviewer']=='Codex assistant visual review'}
    if accepted!=expected or len(plan['sampled'])<40:
        raise ValueError('INCOMPLETE_VISUAL_REVIEW')
    return json.loads((corpus/'extracted/articles.json').read_text(encoding='utf8'))


def main():
    p=argparse.ArgumentParser();p.add_argument('--corpus',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--assets-root',type=Path,required=True)
    a=p.parse_args();a.assets_root=a.assets_root.resolve();articles=load_accepted_corpus(a.corpus)
    a.out.mkdir(parents=True,exist_ok=False)
    source=a.corpus/'raw/adala-labour-code-2021.pdf'
    if file_sha(source)!=SOURCE_SHA:
        raise ValueError('CORPUS_SOURCE_CHANGED')
    source_record=dict(source_id='labour-code-2021',title='مدونة الشغل - صيغة محينة بتاريخ 9 فبراير 2021',publisher='المملكة المغربية - وزارة العدل',
        canonical_uri=SOURCE_URL,retrieved_at='2026-10-25',issued_at='2003-09-11',language='ar',document_version='Consolidated snapshot 2021-02-09',
        sha256_original=SOURCE_SHA,license='Official legislative text: Law2-00 Article8(a); compilation/editorial redistribution review pending owner acceptance',
        redistribution_allowed=1,source_type='official-legislative-text',jurisdiction='MA',legal_status='historical',snapshot_path='sources/official-source.pdf',
        notes='DEVELOPMENT CORPUS ONLY. Fixed2021edition; assistant extraction/visual sample review, independent legal/currency review pending. Unverified raw hierarchy excluded from context headers.')
    encoder=GraniteEncoder(a.assets_root/'models/v1.3/granite');summary=[]
    with host_server(a.assets_root,a.out) as backend:
        for variant in ('V1','V2','V3'):
            rows=variant_rows(articles,variant)
            (a.out/(variant+'-rows.json')).write_bytes(canonical(rows))
            counts=[]
            for index,row in enumerate(rows):
                counts.append(dict(id=row['id'],article=row['article'],lfm_canonical_tokens=len(backend.tokenize(row['text'],add_special=False)),
                    granite_canonical_tokens=len(encoder.tokenizer.encode(row['text'],add_special_tokens=True).ids)))
                if index%200==0:
                    print(variant,'tokenized',index,'/',len(rows),flush=True)
            for normalizer in ('ar-norm-v1','ar-ortho-v1'):
                started=time.perf_counter();name=variant+'-'+normalizer
                path,key,reps=build_pack(a.out/name,rows,[source_record],encoder,pack_id='org.packrag.m5b.labour-'+variant.lower()+'-'+('morph' if normalizer=='ar-norm-v1' else 'ortho'),
                    normalizer_id=normalizer,payloads={'sources/official-source.pdf':source.read_bytes(),'sources/token-counts.json':canonical(counts)})
                entry=dict(variant=variant,normalizer_id=normalizer,passages=len(rows),articles=len(articles),pack_path=path.relative_to(a.out).as_posix(),
                    public_key=(path.parent/'public-key.raw').relative_to(a.out).as_posix(),pack_sha256=file_sha(path),bytes=path.stat().st_size,
                    projected_uncompressed_db_dense_pdf_bytes=(path.parent/'knowledge.sqlite').stat().st_size+84+len(rows)*384*4+source.stat().st_size,
                    granite_embedding_windows=sum(len(r['embedding_windows']) for r in reps),long_canonical_over512=sum(c['granite_canonical_tokens']>512 for c in counts),
                    max_lfm_canonical_tokens=max(c['lfm_canonical_tokens'] for c in counts),build_seconds=time.perf_counter()-started,
                    context_header='verified country/instrument/number only; unverified hierarchy excluded' if variant=='V3' else None)
                summary.append(entry)
                (a.out/'progress.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
                print(name,'validated',entry['bytes'],'bytes',flush=True)
    (a.out/'manifest.json').write_text(json.dumps(dict(status='SIGNED_DEVELOPMENT_REPRESENTATIONS_NOT_CALIBRATED',corpus_sha256=file_sha(a.corpus/'extracted/articles.json'),representations=summary,model_generations=0),indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
