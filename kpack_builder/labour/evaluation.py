"""Frozen development retrieval ablations;gold labels NEVER enter selection."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import tempfile
import time
import numpy as np
from product.packrag.config import RuntimeContractError
from product.packrag.embedding import GraniteEncoder
from product.packrag.normalization import normalize
from product.packrag.query_unicode import contains_alias,word_terms
from product.packrag.packs import VerifiedPack
from product.packrag.retrieval import Candidate,Query
from product.packrag.plain_policy import PLAIN_FR_V2
from product.packrag.prompt import prepare,evidence_block,user_message,SYSTEM
from product.packrag.grounded_policy import system_for_evidence
from product.packrag.evidence import freeze_candidate
from product.packrag.selection import SelectionFailure
from .baseline import fuse_article_ranks,unique_articles
from .common import CorpusError,read_json,read_jsonl,sha_file,write_json,write_jsonl
from .enriched import ROOT,open_rich
from .lexicon import expand_fts
from .units import tokenizer_backend

VARIANTS={'L0':('L0',('unit',),False,''),'L1':('L1',('unit',),False,''),
 'L2a':('L2',('unit','summary'),False,''),'L2b':('L2',('unit','summary','question'),False,''),
 'L3':('L3',('unit','summary','question'),True,''),'L4rel':('L4',('unit','summary','question'),True,'relations'),
 'L4topic':('L4',('unit','summary','question'),True,'topics'),'L4combined':('L4',('unit','summary','question'),True,'combined')}


def load_data(view,legacy):
    db=view['db'];payload=lambda table:[json.loads(r['payload']) for r in db.execute('SELECT payload FROM '+table)]
    rows=[json.loads(r['payload']) for r in db.execute('SELECT payload FROM search_vectors ORDER BY vector_row')]
    groups=defaultdict(list)
    for c in legacy.chunks:groups[int(c['article'])].append(c)
    for g in groups.values():g.sort(key=lambda c:c['character_start'])
    return dict(view=view,pack=legacy,vector_rows=rows,groups=dict(groups),lexicon=payload('lexicon'),relations=payload('typed_relations'),topics=payload('topics'))


def retrieve(data,question,vector,variant):
    _,kinds,use_lexicon,_=VARIANTS[variant];db=data['view']['db'];rows=data['vector_rows']
    expansion=expand_fts(question,data['lexicon']) if use_lexicon else dict(sparse_query=question,added_terms=[],dense_query=question)
    terms=word_terms(normalize(expansion['sparse_query']));sparse=[]
    if terms:
        expression=' OR '.join('"'+t+'"' for t in terms)
        sparse=unique_articles(int(r[0]) for r in db.execute('SELECT c.article FROM chunks_fts JOIN chunks c ON c.rowid=chunks_fts.rowid WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts),c.chunk_id',(expression,)))[:24]
    dense_scores=data['view']['search']@vector
    ranked_rows=sorted((i for i,r in enumerate(rows) if r['kind'] in kinds),key=lambda i:(-float(dense_scores[i]),rows[i]['id']))
    dense=unique_articles(rows[i]['article'] for i in ranked_rows)[:24]
    exact=set()
    for alias in data['pack'].aliases:
        if contains_alias(normalize(question),normalize(alias['alias'])):
            exact.update(int(c['article']) for c in data['pack'].chunks if c['source_id']==alias['target_id'] or c['chunk_id']==alias['target_id'])
    order=fuse_article_ranks(sparse,dense,exact);sr={n:i for i,n in enumerate(sparse,1)};dr={n:i for i,n in enumerate(dense,1)}
    return dict(order=order,sparse=sparse,dense=dense,exact=sorted(exact),expansion=expansion,
        ranks={n:dict(sparse=sr.get(n),dense=dr.get(n),rrf=sum(1/(60+i) for i in (sr.get(n),dr.get(n)) if i is not None)) for n in order})


def expand_candidates(order,relations,topics,valid,mode,cap=2):
    if not mode or not order:return list(order),[]
    roots=order[:2];proposals=[]
    for root in roots:
        if mode in ('relations','combined'):
            for r in sorted(relations,key=lambda r:(r['source_start'],r['id'])):
                if r['from_article']==root and r['target_kind']=='same_instrument_article' and r['type'] in ('references','penalty_for'):
                    proposals.append((r['to_article'],'candidate_reference',r['id']))
        if mode in ('topics','combined'):
            matches=[t for t in topics if root in t['core_articles']+t['related_articles']]
            for t in sorted(matches,key=lambda t:(len(t['core_articles'])+len(t['related_articles']),t['id'])):
                proposals.extend((n,'candidate_topic',t['id']) for n in t['core_articles'])
    additions=[];seen=set(roots);provenance=[]
    for n,kind,origin in proposals:
        if n not in seen and n in valid:
            additions.append(n);seen.add(n);provenance.append(dict(article=n,kind=kind,origin=origin,
                original_rank=order.index(n)+1 if n in order else None,mandatory=False,semantic_necessity_verified=False))
            if len(additions)==cap:break
    # Predeclared ablation:strongest root,at most2candidate companions,then rest.
    # No extra RRF vote/score is fabricated for a graph/topic lookup.
    return unique_articles([order[0]]+additions+order[1:]),provenance


def candidates(data,numbers,retrieved,vector):
    pack=data['pack'];out=[]
    for n in numbers:
        r=retrieved['ranks'].get(n,{})
        for chunk in data['groups'][n]:
            out.append(Candidate(pack,chunk,n in retrieved['exact'],r.get('sparse'),r.get('dense'),
                float(np.dot(pack.vectors[chunk['dense_row']],vector)),r.get('rrf',0.0),
                relevant=True,origins=(pack.identity,),final_rank=len(out)+1))
    return out


def prepare_context(data,question,order,retrieved,vector,backend):
    """Only retrieved/declared pack data;no required-article labels argument.

    'relevant' in these explicit development candidates means context permission,
    NOT calibrated sufficiency. Each proposed article includes all sibling units.
    A trial is retained only if the existing prepare()keeps EVERY proposed unit.
    """
    selected=[];last=None;decisions=[];query=Query(question,'2011-10-26');pack=data['pack']
    for n in order[:8]:
        proposed=selected+[n];items=candidates(data,proposed,retrieved,vector)
        if len(items)>4:decisions.append(dict(article=n,reason='WHOLE_ARTICLE_CHUNK_CAP'));continue
        required={c.origin_key:tuple((d.chunk['sha256_original'],d.chunk['text_sha256']) for d in items if d.chunk['source_id']==c.chunk['source_id'] and d.origin_key!=c.origin_key) for c in items}
        try:
            prompt=prepare(query,(pack.identity,),items,backend,PLAIN_FR_V2,required_by_origin=required,selection_order=[c.origin_key for c in items])
            if {c.origin_key for c in prompt.evidence}!={c.origin_key for c in items}:
                decisions.append(dict(article=n,reason='WHOLE_ARTICLE_NOT_ALL_UNITS_FIT'));continue
        except RuntimeContractError as e:
            if str(e) not in ('INPUT_TOO_LONG','NO_RELEVANT_EVIDENCE','TOO_MANY_GROUNDED_UNITS') and not isinstance(e,SelectionFailure):raise
            decisions.append(dict(article=n,reason=str(e)));continue
        selected=proposed;last=prompt;decisions.append(dict(article=n,reason='SELECTED_COMPLETE_ARTICLE'))
    if last is None:return dict(state='NO_CONTEXT_FITS',articles=[],chunk_ids=[],sources=[],prefill_tokens=0,evidence_tokens=0,decisions=decisions)
    return dict(state='DEVELOPMENT_CONTEXT_READY_NOT_SUFFICIENCY_ACCEPTANCE',articles=selected,
        chunk_ids=[e.chunk['chunk_id'] for e in last.evidence],prefill_tokens=last.prefill_tokens,evidence_tokens=last.evidence_tokens,
        sources=[dict(chunk_id=e.chunk['chunk_id'],article=int(e.chunk['article']),source_id=e.chunk['source_id'],text=e.chunk['canonical_text'],sha256=e.chunk['text_sha256'],
            start=e.chunk['character_start'],end=e.chunk['character_end']) for e in last.evidence],decisions=decisions)


def metrics(order,required,selected):
    required=set(required);result=dict(required_count=len(required),selected_articles=len(selected),context_proposed=bool(selected))
    if not required:
        result.update({f'recall{k}':None for k in (1,4,8)});result.update(mrr=None,precision4=None,selected_recall=None,selected_precision=None,complete_selected=None)
        for k in (1,4,8):result[f'complete{k}']=None
        return result
    for k in (1,4,8):
        got=set(order[:k]);result[f'recall{k}']=len(got&required)/len(required);result[f'complete{k}']=required<=got
    result.update(mrr=next((1/i for i,n in enumerate(order,1) if n in required),0),precision4=len(set(order[:4])&required)/4,
        selected_recall=len(set(selected)&required)/len(required),selected_precision=len(set(selected)&required)/len(selected) if selected else 0,
        complete_selected=required<=set(selected))
    return result


def required_token_demand(data,question,required,vector,backend):
    """Post-selection scoring diagnostic ONLY. Never fed back into selection.

    This measures whether the labeled complete source set could fit at all;it
    does not supply gold context to an answerer(no answerer is called here).
    """
    if not required:return None
    pack=data['pack'];raw=candidates(data,required,dict(ranks={},exact=[]),vector)
    frozen=[freeze_candidate(c,preferred_language='fr') for c in raw]
    representations={c.origin_key:c.rendering for c in frozen};query=Query(question,'2011-10-26')
    system=system_for_evidence(PLAIN_FR_V2,SYSTEM,raw)
    evidence=len(backend.tokenize(evidence_block(frozen,representations,grounded=True),add_special=False))
    prefill=len(backend.render_tokens(system,user_message(query,(pack.identity,),frozen,representations,grounded=True)))
    return dict(physical_chunks=len(frozen),evidence_tokens=evidence,prefill_tokens=prefill,
        fits_existing_caps=len(frozen)<=4 and evidence<=1200 and prefill<=1024,used_for_selection=False)


def aggregate(records,*,bootstrap=1000):
    keys=['recall1','recall4','recall8','complete1','complete4','complete8','mrr','precision4','selected_recall','selected_precision','complete_selected']
    supported=[r for r in records if r['metrics']['required_count']];negative=[r for r in records if not r['metrics']['required_count']]
    result=dict(questions=len(records),supported=len(supported),unsupported=len(negative),
        mean={k:float(np.mean([r['metrics'][k] for r in supported])) if supported else None for k in keys},
        unsupported_context_proposal_rate=float(np.mean([r['metrics']['context_proposed'] for r in negative])) if negative else None,
        existing_uncalibrated_exact_alias_permission_rate=float(np.mean([r['existing_product_exact_permission'] for r in negative])) if negative else None,
        retrieval_ms_median=float(np.median([r['retrieval_ms'] for r in records])),prefill_tokens_mean=float(np.mean([r['context']['prefill_tokens'] for r in records])))
    nonempty=[r for r in records if r['context']['articles']]
    result['prefill_tokens_mean_nonempty']=float(np.mean([r['context']['prefill_tokens'] for r in nonempty])) if nonempty else None
    result['whole_required_set_fits_caps_rate']=float(np.mean([r['required_token_demand']['fits_existing_caps'] for r in supported if r.get('required_token_demand')])) if any(r.get('required_token_demand') for r in supported) else None
    if bootstrap and supported:
        clusters=defaultdict(list)
        for r in supported:clusters[r['pair_id']].append(r)
        groups=list(clusters.values());rng=np.random.default_rng(20261029);samples={k:[] for k in keys}
        for _ in range(bootstrap):
            values=[r for i in rng.integers(0,len(groups),size=len(groups)) for r in groups[i]]
            for k in keys:samples[k].append(float(np.mean([r['metrics'][k] for r in values])))
        result['paired_cluster_bootstrap95']={k:[float(v) for v in np.quantile(samples[k],[.025,.975])] for k in keys}
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--limit',type=int);p.add_argument('--variants',nargs='+',choices=list(VARIANTS),default=list(VARIANTS))
    a=p.parse_args();a.run.mkdir(exist_ok=False,parents=True);(a.run/'runtime-temp').mkdir();tempfile.tempdir=str((a.run/'runtime-temp').resolve())
    freeze=read_json(a.workspace/'evaluation/dev-0002/freeze.json');question_file=a.workspace/'evaluation/dev-0002/dev.jsonl'
    if sha_file(question_file)!=freeze['sha256']:raise CorpusError('FROZEN_QUESTIONS_CHANGED')
    cases=read_jsonl(question_file);cases=cases[:a.limit] if a.limit else cases
    protected={};capsule=a.run/'source-capsule'
    for f in list((ROOT/'kpack_builder/labour').glob('*.py'))+list((ROOT/'kpack_builder/labour').glob('*.sql'))+[question_file]:
        relative=f.resolve().relative_to(ROOT);dest=capsule/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest);protected[str(relative)]=sha_file(f)
    for layer in {VARIANTS[v][0] for v in a.variants}:
        for filename in ('layered-development.kpack','legacy-compatible.kpack'):
            f=a.workspace/'compiled/layers-0002'/layer/filename;protected[str(f.resolve().relative_to(ROOT))]=sha_file(f)
    write_json(a.run/'frozen-run.json',dict(questions_sha256=freeze['sha256'],questions=len(cases),variants=a.variants,protected=protected,
        no_generator_calls=True,source_language='fr',selection='actual RRF;optional<=2candidate relation/topic promotions;whole-article source groups;existing prepare(),4chunks/1200evidence/1024prefill/3072context',
        no_calibrated_sufficiency_gate=True,primary_dev_set='dev-0002',independent_owner_rows=0))
    encoder=GraniteEncoder(ROOT.parent/'models/v1.3/granite');vectors={};encoding_ms={}
    for case in cases:
        start=time.perf_counter();vectors[case['id']]=encoder.encode(case['question']);encoding_ms[case['id']]=(time.perf_counter()-start)*1000
    records=[];logical_requests=defaultdict(int);cache={}
    with ExitStack() as stack:
        data={}
        for layer in {VARIANTS[v][0] for v in a.variants}:
            base=a.workspace/'compiled/layers-0002'/layer;key=(base/'public-key.raw').read_bytes()
            view=stack.enter_context(open_rich(base/'layered-development.kpack',[key]));legacy=stack.enter_context(VerifiedPack(base/'legacy-compatible.kpack',[key],developer_mode=True));data[layer]=load_data(view,legacy)
        backend,actual_requests=stack.enter_context(tokenizer_backend(ROOT,a.run))
        original=backend.request
        def cached(endpoint,body=None):
            logical_requests[endpoint]+=1;key=json.dumps([endpoint,body],sort_keys=True,ensure_ascii=False)
            if key not in cache:cache[key]=original(endpoint,body)
            return cache[key]
        backend.request=cached
        for variant in a.variants:
            layer,_,_,expansion_mode=VARIANTS[variant];d=data[layer]
            for case in cases:
                q=case['question'];v=vectors[case['id']];start=time.perf_counter();retrieved=retrieve(d,q,v,variant)
                expanded,provenance=expand_candidates(retrieved['order'],d['relations'],d['topics'],set(d['groups']),expansion_mode)
                retrieval_ms=(time.perf_counter()-start)*1000;start=time.perf_counter()
                context=prepare_context(d,q,expanded,retrieved,v,backend);budget_ms=(time.perf_counter()-start)*1000
                # Gold labels enter ONLY this scoring block after context is fixed.
                m=metrics(expanded,case['required_articles'],context['articles'])
                demand=required_token_demand(d,q,case['required_articles'],v,backend)
                row=dict(id=case['id'],pair_id=case['pair_id'],variant=variant,language=case['language'],category=case['category'],question=q,
                    required_articles=case['required_articles'],raw_order=retrieved['order'],order=expanded,top8=expanded[:8],expansion_provenance=provenance,
                    lexicon_expansion=retrieved['expansion'],existing_product_exact_permission=bool(retrieved['exact']),
                    encoder_ms=encoding_ms[case['id']],retrieval_ms=retrieval_ms,budget_ms=budget_ms,context=context,metrics=m,required_token_demand=demand,native_completions=0)
                records.append(row)
                with (a.run/'records.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
            print(variant,'completed',len(cases),'queries;completions0',flush=True)
    if any(sha_file(ROOT/name)!=digest for name,digest in protected.items()):raise CorpusError('FROZEN_INPUT_CHANGED')
    summary={variant:dict(overall=aggregate([r for r in records if r['variant']==variant]),
        language={lang:aggregate([r for r in records if r['variant']==variant and r['language']==lang],bootstrap=0) for lang in sorted({r['language'] for r in records})},
        category={cat:aggregate([r for r in records if r['variant']==variant and r['category']==cat],bootstrap=0) for cat in sorted({r['category'] for r in records})}) for variant in a.variants}
    write_json(a.run/'summary.json',dict(status='MEASURED_DEVELOPMENT_RETRIEVAL_NOT_PROMOTION',profiles=summary,records=len(records),encoder_calls=len(cases),
        native_completions=0,native_actual_requests=dict(actual_requests),native_logical_requests=dict(logical_requests),cache_entries=len(cache),
        frozen_inputs_unchanged=True,owner_verified=False,limits=['Assistant-authored seen development source labels,not independent legal gold',
        'Paired bootstrap does not remove label bias or overlap across topics','Precision is labeled-required-source precision,not independent relevance judgment',
        'Unsupported context proposal is not an accepted wrong answer;no sufficiency calibration','Native tokenizer request cache affects budget timing;retrieval timing excludes budgeting',
        'French source corpus;multilingual questions do not establish multilingual answer quality','No phone performance inference or generated answers']))


if __name__=='__main__':main()
