"""Render one offline learning handoff from ACTUAL corpus,DBs and run records."""
import argparse
import csv
import difflib
import html
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
from urllib.parse import quote
from .common import read_json,read_jsonl,sha_file,write_json
from .enriched import ROOT,EXTRA


def esc(value):return html.escape(str(value),quote=True)
def code(value):return '<code>'+esc(value)+'</code>'
def pre(value):return '<pre dir="auto">'+esc(json.dumps(value,ensure_ascii=False,indent=2) if not isinstance(value,str) else value)+'</pre>'
def table(headers,rows):return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(v)+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def details(title,value):return '<details><summary>'+esc(title)+'</summary>'+pre(value)+'</details>'


FIELD_WHY={
 'id':'Stable metadata identity;joins andJSONpayload must agree.', 'payload':'Complete canonical JSON source/annotation record;full semantic fields/provenance shown below.',
 'source_id':'Which original article/source owns this chunk orrepresentation.', 'title':'Human-readable document/chunk label;also an FTSfield.',
 'publisher':'Recorded source publisher assertion,not independent approval.', 'canonical_uri':'Original collected source URL when available.',
 'retrieved_at':'Collection timestamp;not legal effective date.', 'issued_at':'Source issue date when actually known;null means unknown.',
 'effective_from':'Optional validity boundary;not guessed from collection/reference dates.', 'effective_until_excl':'Optional exclusive end of validity;null is not proof of currentlaw.',
 'jurisdiction':'Optional source metadata;not a domain-general expertise claim.', 'language':'Language of canonical content/edition;does not force UI/question language.',
 'document_version':'Reference-edition description;known divergences remain preserved.', 'sha256_original':'SHA256of exact canonical source article body;different from ZIP/PDFhash.',
 'license':'Recorded rights description,not fabricated permission.', 'redistribution_allowed':'0here:redistribution permission was NOTattested.',
 'source_type':'Source category(statute here);data,not an executable policy.', 'authority_rank':'Optional declared authority metadata;null if not provided.',
 'legal_status':'Historical/reference status in this fixture;not a current-law judgment.', 'snapshot_path':'Optional authenticated original payload path;null if not shipped.',
 'notes':'Explicit collection/development/verification limitations.', 'rowid':'SQLite row identity connecting chunks to external-content FTS5.',
 'chunk_id':'Stable canonical chunk identity andprimary vector row mapping.', 'parent_section_id':'Shared article parent for split sibling units;prevents standalone orphan tails.',
 'section':'Source section/article display andsearch label.', 'article':'Article-number join/locator;does not itself establish a rule.',
 'locator':'Stable source locator including article/partidentity.', 'canonical_text':'Untouched statutory source span,the only citeable content here.',
 'search_text':'Separate breadcrumb/summary/keyword text used by FTS;not legal evidence.', 'text_sha256':'SHA256of this exact text/representation,checked before rendering.',
 'page_start':'First recorded reference-PDF page.', 'page_end':'Last recorded reference-PDF page.',
 'character_start':'Unicode scalar start offset in the original canonical article.', 'character_end':'Exclusive Unicode scalar end offset;all units reconstruct the source.',
 'dense_row':'Consecutive row in authenticated dense.kdx.', 'from_chunk_id':'Source chunk for an old-schema relation.', 'to_chunk_id':'Target chunk for an old-schema relation.',
 'relation_type':'Old relation enum;new richer candidates live in typed_relations.', 'provenance':'How a relation was recorded,not proof of necessity.',
 'confidence':'Declared old-format confidence;not used as a new calibrated threshold.', 'alias':'Exact article-ID lookup text in old projections;lay aliases are separate.',
 'normalized_alias':'Canonical normalized exact lookup string.', 'target_type':'Whether an exact alias names a source orchunk.', 'target_id':'Resolved exact alias target identity.',
 'alias_type':'Provenance/category of exact alias.', 'purpose':'Generator representation purpose in old formats;search aids use separate tables.',
 'text':'Recorded representation text;this table is empty in these French-canonical packs.', 'derivation_method':'Representation provenance;not invented translation approval.',
 'derivation_source':'Original basis for a derived representation when one exists.', 'reviewer_id':'Actual reviewer identity when applicable;never fabricated.', 'reviewed_at':'Actual recorded review date when applicable.',
 'instrument_id':'Owning instrument identity.', 'edition_id':'Owning edition identity;separate from question language.', 'parent_id':'Immediate hierarchy ancestor.',
 'article_id':'Owning full source-article version;all physical siblings bind to it.', 'unit_id':'Canonical physical evidence unit referenced by search metadata.',
 'vector_row':'Consecutive row in search.kdx,independently mapping-checked.', 'vector_id':'Stable unique search-row identity for mapping hash.',
 'kind':'unit,summary orquestion;search aids never become canonical evidence.', 'from_article_id':'Article containing the relation source span.',
 'target_article_id':'Resolved same-instrument target;null for external/unresolved dependencies.', 'topic_id':'Owning issue-spotting candidate.',
 'role':'core orrelated membership;neither implies mandatory applicability.'}


def readable_prose(page):
    """Space compact drafting tokens without changing code,JSON orsource quotes."""
    from html.parser import HTMLParser
    class Reader(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=False);self.parts=[];self.stack=[]
        def handle_starttag(self,tag,attrs):self.parts.append(self.get_starttag_text());self.stack.append(tag) if tag not in ('meta','input','br','hr','path') else None
        def handle_startendtag(self,tag,attrs):self.parts.append(self.get_starttag_text())
        def handle_endtag(self,tag):
            self.parts.append('</'+tag+'>')
            if tag in self.stack:self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
        def handle_data(self,text):
            if not set(self.stack)&{'pre','code','script','style','svg'}:
                text=re.sub(r'(?<=\d)(?=[a-z]{3,}\b)',' ',text)
                text=re.sub(r'(?<=[a-z])(?=\d)',' ',text)
                text=re.sub(r'\b([a-z]+)([A-Z][A-Za-z]*)\b',r'\1 \2',text)
                text=re.sub(r'([,;:])(?=[^\s\d])',r'\1 ',text)
                text=re.sub(r'\band(?=[a-z])','and ',text)
                for old,new in [('afterbudget','after budget'),('currentlaw','current law'),('notowner','not owner'),('notexpert','not expert'),('notindependent','not independent')]:text=text.replace(old,new)
            self.parts.append(text)
        def handle_entityref(self,name):self.parts.append('&'+name+';')
        def handle_charref(self,name):self.parts.append('&#'+name+';')
        def handle_decl(self,decl):self.parts.append('<!'+decl+'>')
    r=Reader();r.feed(page);return ''.join(r.parts)


GLOSSARY={
 'Canonical text':'The exact owner-collected French article body. Search aids never overwrite it.256has an editorial notice instead of a statutory body.',
 'Unit':'One article,or a contiguous source span when oversized.588bodies became600physical units. Source offsets/hashes identify every span.',
 'Breadcrumb':'Book/title/chapter/section path extracted from the pinned French PDF. Search context,not added law.',
 'FTS5 / BM25':'SQLite full-text search and its term-frequency/document-length ranking. It matches vocabulary;it does not understand whether evidence is sufficient.',
 'Dense vector / cosine':'The pinned Granite encoder maps text to384normalized float32values. Dot product measures similarity,not truth.',
 'RRF':'Reciprocal rank fusion:one vote per canonical article/channel,1/(60+rank). Question/sibling duplicates cannot inflate votes.',
 'HyPE':'Research on offline hypothetical-question embeddings. Our static templates are a deliberately limited ablation,not a replication of LLM-authored questions.',
 'Search card':'Extract,keywords and template questions,stored separately and labelled machine_generated. Never legal evidence.',
 'Relations':'references,penalty_for,defines,delegates_to,exception_of,condition_of. Here they are candidates,not proof that a target is always necessary.',
 'Topic bundle':'Core/related article candidates for issue spotting. Topic membership does not make every member mandatory.',
 'Rule review card':'Literal rule/qualification/quantity spans. Subject leads are UNPARSED;numeric applicability is not automatically verified.',
 'extracted_candidate / dev_reviewed / owner_verified':'Detected data / assistant review with written scope / actual owner review. No owner verification was fabricated.',
 'KDX / row mapping':'Bounded384-float vector format. Profile and ordered ID-list hashes bind rows to source units;second index holds search aids.',
 'Schema1.3 / projection1.1':'Experimental enriched host format / separate pack the unchanged old reader can load. Old readers still reject1.3.',
 'Recall@K / complete@K':'Mean fraction of required article IDs found / fraction of queries with ALL required IDs found. Compound recall is not just one hit.',
 'Precision@4 / MRR':'Required-label hits divided by4 / inverse rank of first required article. Neither proves complete legal relevance or answer correctness.',
 'Context budget':'Existing caps:4physical chunks,1200evidence tokens,1024full prefill,3072context. Official LFM tokenizer/template measured actual strings.',
 'Unsupported context proposal':'Experimental search context returned for an unsupported question. It is NOT an accepted answer;no answers were generated.',
 'Bootstrap CI':'Repeated paired-question-cluster resampling. Describes variability of this developer set;does not remove label bias or create independent evidence.',
 'SHA256 / signature':'Byte identity / publisher-key authentication of signed data. Neither certifies legal truth,currency,semantic equivalence or expertise.',
 'Span coordinates':'Unicode scalar offsets into canonical article strings. Archived Arabic snapshot coordinates use LF-normalized text,with separate CRLF-file hash.',
 'Development pack':'Signed with the PUBLIC interoperability test key,uncalibrated,not a production release or legal endorsement.'}


def purpose(path):
    name=path.name;part=path.as_posix()
    if '/kpack_builder/labour/' in part:
        refs={'ingest':'Mission1;ADR-030','common':'Mission integrity requirements','hierarchy':'S1,S7;ADR-030','alignment':'Mission3;archival only',
          'units':'S1,S16;ADR-030','baseline':'S1,S15,S16','freeze_eval':'S5,S6,S11','relations':'S1,S7,S13','lexicon':'S5,S16',
          'cards':'S2,S3,S4,S9','search_vectors':'S4,S16','topics':'S7,S12','rules':'S13','enriched':'ADR-030;S16','archive_v13':'ADR-030transport addendum',
          'evaluation':'S5,S6,S9,S11,S15','results':'S8,S11;metric integrity','handoff':'Mission12;source ledger'}
        helper_tests={'common':'test_labour_pack_ingest.py','archive_v13':'test_labour_pack_enriched.py','__init__':'test_labour_pack_ingest.py'}
        run='python -m pytest product/tests/'+helper_tests[path.stem]+' -q' if path.stem in helper_tests else 'python -m kpack_builder.labour.'+path.stem+' --help' if path.suffix=='.py' else 'Read schema with enriched.py'
        return 'Offline '+name+' implementation;source-preserving build/validation/measurement.',refs.get(path.stem,'ADR-030'),run
    if '/product/tests/' in part:return 'Regression/interface/adjacent-component contract;not a model-quality score.','ADR-030','python -m pytest '+str(path.relative_to(ROOT)).replace('\\','/')+' -q'
    if name in ('STATUS.md','PLAN.md','DECISIONS.md','WORKLOG.md'):return 'Durable state and append-only explanation of work,failures,repairs and next actions.','Mission state requirement','Read in order with WORKLOG.md'
    if '/evaluation/' in part:return 'Frozen developer source labels or EMPTY independent-owner worksheet;never card-author inputs.','S5,S6,S11','freeze_eval.py;do not edit frozen sets'
    if '/extracted/' in part:return 'Rebuildable source/provenance or separately labelled search/review metadata.','S1–S4,S7,S13','See phase command below'
    if '/reports/' in part:return 'Measured outcome/review queue;does not itself establish legal correctness.','S8–S11','Inspect alongside actual run records'
    if '/compiled/' in part:return 'Generated local signed pack/index/build receipt;not checked into Git.','ADR-030','enriched.py / existing strict reader'
    if '/raw/' in part:return 'Immutable copied input/provenance;archive comparison is not an active Arabic source.','Owner collection','Hash-check;never rewrite'
    if '/artifacts/labour-pack/' in part:return 'Immutable run,test,failure,source-capsule or preservation evidence;interpret with WORKLOG.','Per-phase acceptance','Read matching WORKLOG command andversioned run manifest'
    return 'Design,source ledger or offline learning/documentation artifact.','Mission;ADR-030','Read linked design/worklog'


def inventory(workspace):
    initial=read_json(ROOT/'artifacts/labour-pack/2026-10-29-0001/initial-state.json');base=initial['head']
    command=['git','-c','safe.directory='+ROOT.as_posix(),'diff','--name-only',base,'HEAD']
    tracked=subprocess.check_output(command,cwd=ROOT,text=True,encoding='utf8').splitlines()
    files={ROOT/n for n in tracked}
    for folder,pattern in [('kpack_builder/labour','*'),('product/tests','test_labour_pack*.py'),('docs/labour-pack','*'),('docs/handoff','*')]:
        files.update(p for p in (ROOT/folder).glob(pattern) if p.is_file())
    for folder in ('extracted','reports','evaluation','raw','compiled'):
        files.update(p for p in (workspace/folder).rglob('*') if p.is_file() and 'runtime-temp' not in p.parts)
    # Stable evidence is listed individually. Generated pytest/browser temporary
    # files get a separate exhaustive name/size inventory without bloating HTML.
    ephemeral=[]
    for folder,dirs,names in os.walk(ROOT/'artifacts/labour-pack/2026-10-29-0001'):
        relative=Path(folder).relative_to(ROOT).parts
        temporary=any('temp' in part or 'runtime' in part or 'browser-profile' in part for part in relative[3:])
        for name in names:
            path=Path(folder)/name
            if temporary:ephemeral.append(dict(path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,reason='Generated disposable test/browser fixture;not source ormodel evidence.'))
            else:files.add(path)
    ephemeral_path=ROOT/'docs/handoff/EPHEMERAL_TEST_FILES.csv'
    with ephemeral_path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','reason']);w.writeheader();w.writerows(ephemeral)
    files.add(ephemeral_path)
    files.update([ROOT/'docs/handoff/FILES_CHANGED.csv',ROOT/'docs/handoff/LABOUR_PACK_HANDOFF.html'])
    records=[]
    for p in sorted(files,key=lambda p:p.as_posix()):
        relative=p.relative_to(ROOT).as_posix();reason,refs,how=purpose(p);before=None
        preimage=ROOT/'artifacts/labour-pack/2026-10-29-0001/preimages'/p.name
        if p.parent==ROOT and preimage.exists():before=preimage.read_bytes()
        elif relative in tracked:
            r=subprocess.run(['git','-c','safe.directory='+ROOT.as_posix(),'show',base+':'+relative],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
            if r.returncode==0:before=r.stdout
        data=p.read_bytes() if p.exists() else b'';added=removed=0
        if p.suffix.lower() in ('.py','.md','.sql','.json','.jsonl','.csv','.txt','.html') or p.name=='.gitignore':
            try:
                a=(before or b'').decode('utf-8-sig').splitlines();b=data.decode('utf-8-sig').splitlines()
                for op,x,y,s,t in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
                    if op in ('replace','delete'):removed+=y-x
                    if op in ('replace','insert'):added+=t-s
            except UnicodeError:pass
        records.append(dict(path=relative,status='MODIFIED' if before is not None else 'NEW',lines_added=added,lines_removed=removed,reason=reason,
            source_refs=refs,how_to_run_or_test=how,bytes=len(data),sha256='' if p.name in ('FILES_CHANGED.csv','LABOUR_PACK_HANDOFF.html') else sha_file(p) if p.exists() else 'PENDING'))
    return records


def render(workspace,run):
    p=Path(workspace).resolve();run=Path(run).resolve();out=ROOT/'docs/handoff';out.mkdir(exist_ok=True)
    summary=read_json(p/'reports/retrieval-results.json');records=read_jsonl(run/'records.jsonl');ingest=read_json(p/'reports/ingest.json')
    review=read_json(p/'reports/card-review.json');vectors=read_json(p/'reports/search-vectors.json');sources=read_json(ROOT/'docs/labour-pack/SOURCES.json')
    articles={r['article']:r for r in read_jsonl(p/'extracted/articles_fr.jsonl')};units=read_jsonl(p/'extracted/units.jsonl');cards=read_jsonl(p/'extracted/search_cards.jsonl')
    relations=read_jsonl(p/'extracted/relations_candidates.jsonl');topics=read_jsonl(p/'extracted/topics.jsonl');rules=read_jsonl(p/'extracted/rule_cards.jsonl');mapping=read_jsonl(p/'extracted/search_vector_rows.jsonl')
    files=inventory(p);fields=list(files[0])
    def reference_links(text):
        rendered=esc(text)
        for match in sorted(set(re.findall(r'\bS(?:1[0-6]|[1-9])(?:[ab])?\b',text)),key=len,reverse=True):
            target=next((s['id'] for s in sources if s['id']==match),next((s['id'] for s in sources if s['id'].startswith(match)),None))
            if target:rendered=re.sub(r'\b'+re.escape(match)+r'\b','<a href="#source-'+target+'">'+match+'</a>',rendered)
        return rendered.replace('ADR-030','<a href="../adr/ADR-030-layered-labour-pack-schema.md">ADR-030</a>')
    with (out/'FILES_CHANGED.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(files)
    sections=[]
    def section(id,title,body):sections.append('<section id="'+id+'"><h2>'+esc(title)+'</h2>'+body+'</section>')
    section('picture','1. The big picture', '<ol>'+''.join('<li>'+esc(s)+'</li>' for s in [
      'Your French collection is the active knowledge source;PackRAG is not forced toFrench.',
      'Verify605payload hashes and the archive before using589records.',
      'Keep588statutory bodies and the separate256editorial notice intact.',
      'Recover135hierarchy nodes;map every article and render97boundary pages.',
      'Split only9oversized articles into600source-contiguous physical units.',
      'Keep canonical law separate from search extracts,questions,aliases and annotations.',
      'Encode with the same pinned Granite;no generator/model/template/default changes.',
      'Build5signed development layers plus5old-reader-compatible projections.',
      'Measure132frozen questions with8ablations and actual existing token budgets.',
      'No answers,legal certification,independent approval,Android changes or publication are claimed.'])+'</ol>'+'''
      <div class="diagram"><svg role="img" aria-label="Source-preserving knowledge-pack pipeline" viewBox="0 0 1000 160">
      <defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="currentColor"/></marker></defs>
      <g fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="25" width="165" height="90" rx="12"/><rect x="210" y="25" width="165" height="90" rx="12"/><rect x="415" y="25" width="165" height="90" rx="12"/><rect x="620" y="25" width="165" height="90" rx="12"/><rect x="825" y="25" width="165" height="90" rx="12"/>
      <path marker-end="url(#arrow)" d="M172 70H205M377 70H410M582 70H615M787 70H820"/></g>
      <g fill="currentColor" text-anchor="middle" font-size="15"><text x="88" y="62">Raw French</text><text x="88" y="90">hashes + provenance</text><text x="293" y="62">Extracted</text><text x="293" y="90">units + hierarchy</text><text x="498" y="62">Review queues</text><text x="498" y="90">candidates ≠ approval</text><text x="703" y="62">Signed dev pack</text><text x="703" y="90">canonical + search aids</text><text x="908" y="62">Host retrieval</text><text x="908" y="90">budgeted context</text></g></svg></div>
      <p class="note">Generation is downstream and was deliberately NOT called in this mission.</p>''')
    section('glossary','2. Glossary',table(['Term','Plain explanation'],[(esc(k),esc(v)) for k,v in GLOSSARY.items()]))
    examples=[]
    import numpy as np
    index=p/'compiled/search-0001/search.kdx'
    if sha_file(index)!=vectors['sha256']:raise ValueError('Handoff search-index hash mismatch')
    actual_vectors=np.memmap(index,mode='r',dtype='<f4',offset=84,shape=(len(mapping),384))
    db=sqlite3.connect(p/'compiled/layers-0002/L4/knowledge.sqlite');db.row_factory=sqlite3.Row
    for n in (152,184,278):
        u=[u for u in units if u['article']==n];ids={x['id'] for x in u};rows=[dict(r) for r in db.execute('SELECT * FROM chunks WHERE article=?',(str(n),))]
        examples.append('<h3>Article '+str(n)+'</h3>'+pre(articles[n]['canonical_text'])+details('Exact collection record and preserved provenance',articles[n])+
          details('Units:source offsets,hashes and hierarchy',u)+details('Actual legacy SQLite chunk rows',rows)+
          details('Search text and questions—not evidence',[c for c in cards if c['unit_id'] in ids])+
          details('French-source relation candidates',[r for r in relations if r['language']=='fr' and r['from_article']==n])+
          details('Core/related topic memberships',[t for t in topics if n in t['core_articles']+t['related_articles']])+
          details('Rule review card;read UNPARSED/candidate flags',[r for r in rules if r['article']==n])+
          details('Actual vector rows,input text and hashes',[r for r in mapping if r['article']==n])+
          details('Actual384components:one canonical andone question vector',[
            dict(row=r['row'],kind=r['kind'],unit_id=r['unit_id'],norm=float(np.linalg.norm(actual_vectors[r['row']])),components=actual_vectors[r['row']].tolist())
            for kind in ('unit','question') for r in [next(r for r in mapping if r['article']==n and r['kind']==kind)]]))
    actual_vectors._mmap.close()
    section('walkthrough','3. Trace three real articles through the system','<p>Nothing below is a fabricated example answer. These are the actual source records,SQLite rows and vector mappings.152covers maternity;184duration;278sanctions. Search aids are deliberately labelled separately.</p>'+''.join(examples))
    section('files','4. Every authored file and durable output','<p>Full project root:'+code(ROOT)+'. Source implementation remains in '+code('product/packrag')+' and '+code('product/android')+'. This mission adds '+code('kpack_builder/labour')+';it does not replace the mobile app. FILES_CHANGED.csv lists authored files anddurable outputs individually. EPHEMERAL_TEST_FILES.csv exhaustively names generated temporary fixtures separately;they are not source deliverables. Self-generated HTML/CSVhashes are intentionally blank to avoid a self-reference cycle.</p>'+'<details><summary>Expand the complete file-by-file table</summary>'+table(['Path / change','Purpose and WHY','Source / run or test'],[('<a href="../../'+quote(r['path'])+'">'+code(r['path'])+'</a><br>'+esc(r['status'])+f" +{r['lines_added']}/−{r['lines_removed']}",esc(r['reason']),reference_links(r['source_refs'])+'<br>'+code(r['how_to_run_or_test'])) for r in files])+'</details>')
    schemas=[]
    for t in ('sources','chunks','chunks_fts','relations','aliases','derived_texts')+EXTRA:
        columns=[dict(r) for r in db.execute('PRAGMA table_info('+t+')')];sample=db.execute('SELECT * FROM '+t+' LIMIT 1').fetchone()
        schemas.append('<details><summary>'+esc(t)+'</summary>'+table(['Field','SQLite type','Required','Why'],[(code(c['name']),esc(c['type']),str(bool(c['notnull'])),esc(FIELD_WHY.get(c['name'],'Exact source/record identity;see actual row andschema constraint.'))) for c in columns])+details('Actual example row (empty tables honestly show null)',dict(sample) if sample else None)+'</details>')
    db.close()
    section('schema','5. Data model and every field','<p>Schema1.3adds typed metadata alongside the exact old tables. Payload is canonical JSON with the full source/annotation record;explicit key columns must match it. Database objects,types,foreign keys,source spans,FTS integrity and vector mappings are validated. The old reader stays strict;its separate1.1projection omits the extra tables/index. SQLite creates internal FTSshadow tables;the validator checks their exact shape too,butthey are index machinery rather than additional legal data tables.</p>'+''.join(schemas))
    section('decisions','6. Decisions and rejected alternatives',table(['Choice','Reason and boundary'],[
      ('Whole articles first;structural splits only','S1:preserve legal qualifications.250words is a heuristic;actual Granite cap512governs.600units reconstruct588bodies exactly.'),
      ('Separate canonical and search text','S2–S4:search context/questions can help matching,but never become cited law. No source rewriting or hidden Arabic source substitution.'),
      ('No fixed score-gap filter','S11,S14:relative relevance does not establish sufficiency;compound requests need sets. No new threshold calibrated on these developer labels.'),
      ('No corpus supplied as gold answer context','Retriever supplies candidates. Required labels enter scoring only after selection;required-token demand is a separate post-selection diagnostic.'),
      ('No model calls for card authorship','Owner constraint:no generator calls. Extracts/static templates are transparent,but weaker than substantive summaries/LLM-authored HyPE. Arabic field is navigation only.'),
      ('Candidate graph/topic ablations,not automatic legal logic','S7,S12:connections may improve coverage or add distractors. At most2promotions;0mandatory links,0owner_verified. No semantic necessity invented.'),
      ('Strict isolated1.3and1.1projection','ADR-030:old readers reject unknown formats. Initial KDXpath failure preserved;1.3adds explicitroot search.kdx. Copied bounded parser must pass body-parity test.'),
      ('No default/Android/publish changes','This is a measured development pack mission. Current product behavior,model/template/pins andhistorical evidence remain unchanged.')] ))
    profiles=summary['profiles'];rows=[]
    for v,a in profiles.items():
        m=a['overall']['mean'];ci=a['overall']['paired_cluster_bootstrap95']['recall4']
        rows.append((esc(v),f"{m['recall1']:.1%}",f"{m['recall4']:.1%} [{ci[0]:.1%},{ci[1]:.1%}]",f"{m['recall8']:.1%}",f"{m['complete4']:.1%}",f"{m['complete_selected']:.1%}",f"{a['overall']['unsupported_context_proposal_rate']:.1%}"))
    fr0=profiles['L0']['language']['fr']['mean'];fr3=profiles['L3']['language']['fr']['mean'];fr4=profiles['L4combined']['language']['fr']['mean']
    interpretation=f'<p class="note">For the 58 supported French questions, Recall@4 moves from {fr0["recall4"]:.1%} (raw) to {fr3["recall4"]:.1%} (L3). Complete required evidence after budgeting moves from {fr0["complete_selected"]:.1%} to {fr3["complete_selected"]:.1%} (46/58). Combined candidate relation/topic promotions lower that to {fr4["complete_selected"]:.1%} (41/58): do not promote that expansion. These are development observations, not independent validation.</p>'
    section('results','7. Measured results and how to read them','<p>1,056contexts =132frozen developer queries ×8ablations;124supported and8unsupported probes per variant. Paired languages overlap. <strong>0generated answers;these are not answer-accuracy scores.</strong></p>'+interpretation+'<p>The table below pools all query languages against the same French source corpus. It is separate from the French-question figures in the callout above.</p>'+table(['Profile','Recall1','Recall4 [95% paired CI]','Recall8','All required@4','All required after budget','Unsupported context proposals'],rows)+
      '<p>L0raw;L1breadcrumbs;L2asummary/keyword aids;L2bextra template-question vectors;L3sparse lexicon;L4candidate reference/topic promotions. Read both recall and final completeness:retrieving a source is not enough if the input budget discards it. Precision is required-label precision,not independent relevance judgment.</p>'+details('Full per-language,per-category,cost andCI data',summary)+
      '<h3>Inspect an actual question and its retrieved evidence</h3><p>Search by case ID or question text. These records contain the actual canonical context and decision log,not an invented answer.</p><label>Case/question <input id="case-search" value="DEV-042-fr"></label><label>Profile <select id="variant-filter"><option value="">All</option>'+''.join('<option value="'+esc(v)+'">'+esc(v)+'</option>' for v in profiles)+'</select></label><button id="show-cases">Show records</button><p id="case-count"></p><div id="case-output"></div>')
    pdfpy=Path('C:/Users/Fkagf/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe');renderer=Path('C:/Users/Fkagf/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    commands=f'''Set-Location -LiteralPath '{ROOT}'
$PackPy = '..\\.venv-pack\\Scripts\\python.exe'
$PdfPy = '{pdfpy}'
$Renderer = '{renderer}'
$PackCorpus = 'corpus/labour-code-rebuild-0001' # NEW directory;do not overwrite baseline
& $PackPy -m kpack_builder.labour.ingest --source '../Code_du_travail_Maroc_FR' --archive 'corpus/labour-code/raw/Code_du_travail_Maroc_FR_MaLoi_Adala_20261026.zip' --workspace $PackCorpus
& $PdfPy -m kpack_builder.labour.hierarchy --workspace $PackCorpus --renderer $Renderer
& $PackPy -m kpack_builder.labour.units --workspace $PackCorpus --run artifacts/labour-pack/rebuild-tokenizers-0001
& $PackPy -m kpack_builder.labour.freeze_eval --workspace $PackCorpus --out "$PackCorpus/evaluation/dev-0002"
& $PackPy -m kpack_builder.labour.baseline --workspace $PackCorpus --run artifacts/labour-pack/rebuild-early-0001 --build-id early-0002
& $PackPy -m kpack_builder.labour.relations --workspace $PackCorpus
& $PackPy -m kpack_builder.labour.lexicon --workspace $PackCorpus
& $PackPy -m kpack_builder.labour.cards --workspace $PackCorpus
# Read/review60cards against source;never fabricate owner verification.
& $PackPy -m kpack_builder.labour.search_vectors --workspace $PackCorpus --run artifacts/labour-pack/rebuild-vectors-0001
& $PackPy -m kpack_builder.labour.topics --workspace $PackCorpus
& $PackPy -m kpack_builder.labour.rules --workspace $PackCorpus
& $PackPy -m kpack_builder.labour.enriched --workspace $PackCorpus --out "$PackCorpus/compiled/layers-0002"
& $PackPy -m kpack_builder.labour.evaluation --workspace $PackCorpus --run artifacts/labour-pack/rebuild-eval-0001
& $PackPy -m kpack_builder.labour.results --workspace $PackCorpus --run artifacts/labour-pack/rebuild-eval-0001
# Tests:use workspace-local tempfile.tempdir and a NEW --basetemp,as recorded in WORKLOG.
& $PackPy -m kpack_builder.labour.handoff --workspace $PackCorpus --run artifacts/labour-pack/rebuild-eval-0001
'''
    section('reproduce','8. Reproduce in order','<p>These commands use this machine’s existing pinned assets;they do not download anything. Models/toolchains/raw PDFs/PNGtest outputs are not Git source. A fresh machine needs requirements-pack.txt,matching Python/PDF tools and the existing toolchain-lock model/runtime assets. Rebuilding the ACTIVE pack needs French articles only;the earlier Arabic comparison is optional archival work,not a prerequisite.</p>'+pre(commands)+
      '<p>Run each phase’s contracts/full regressions before proceeding;stop,record,repair and rerun on failure. Outputs are exclusive,new directories. A fresh native server may require local execution/loopback permission;the first restricted startup failed andwas preserved.</p>'+details('Actual units/tokenizer cost',read_json(p/'reports/units.json'))+details('Actual extra-index cost',vectors)+
      '<p>Expected counts:605hashes;589records;135hierarchy nodes;97boundary images;600units;98aliases;600cards/3600questions/4800vectors;58topics;100rule review cards;5enriched and5compatible packs. Runtime depends on host/cache/load;the measured latencies are not phone timings. Unit measurement took about24seconds;extra vectors about56seconds on this host. Full evidence contains the exact observed durations.</p>')
    section('exercises','9. Learn by doing','<ol><li>Hash Article152’s exact canonical string and its unit span. Explain why the raw ZIP/PDF hash is different.</li><li>In a NEW development workspace,add a French lay alias for licenciement with a literal source anchor. Rebuild L3;compare sparse terms while keeping dense/user text unchanged.</li><li>Find Article184’s189/190/192references. Explain why “reference exists” is not enough to make every target mandatory for every question.</li><li>Find a failure row whose required sources exceed1024prefill. Can better ranking alone make that complete set fit?</li><li>Inspect Article361’s tail “cette amende”. Why must its source group include its sibling unit?</li><li>Before trying a more elaborate model or query-time LLM,compare L1,L2a andL2b. What evidence would justify the extra index cost?</li></ol>')
    risks=[
      ('Source/legal review','Known32/219/222/278/303/472collection issues preserved;French reference cover2011. Owner must verify desired edition/content and rights;no current-law certification.'),
      ('Hierarchy','589range mappings validated;97images available. Only listed samples visually inspected;not every boundary independently approved.'),
      ('Search cards','60assistant reviews;extract omissions,weak keywords and generic/duplicate templates logged. Arabic field is navigation metadata,not legal translation. Search-only.'),
      ('Relations/topics','Candidates,0mandatory,0owner_verified. Semantic applicability/closure andtopic core sufficiency remain review work;L4can add distractors.'),
      ('Known namespace defect','Article586repeals an older1946dahir;its41–49reference candidates are incorrectly proposed in the current-law namespace. Nine rows are explicitly flagged in relation-scope-findings.csv. Article3in the same source names the presentlaw,so a blanket external classification would also be wrong. No frozen result was rewritten;review instrument-scope annotations before any graph promotion.'),
      ('Rule review cards','Subject leads unparsed;quantity values literal/unnormalized.100cards are not100verified executable legal rules.'),
      ('Benchmark','Assistant-written source-selected probes,seen corpus,paired languages andoverlapping topics. Independent owner worksheet empty;CIcannot repair label bias.'),
      ('Admission','Experimental context permission is not calibrated sufficiency. Unsupported contexts are proposed;old uncalibrated gate remains separate. No answer judgments exist.'),
      ('Budgets','4chunks/1024prefill can block complete evidence even when retrieval finds it. No budget/default was changed;consult owner before a revision.'),
      ('Compatibility','1.3is host-only experimental;Android remains unchanged.1.1projection loads old reader butcannot provide its extra question-vector/typed-layer runtime behavior.'),
      ('Signatures','Public test key only;not a release publisher. Hash/signature proves byte binding,not expert validation. Private custody keys never used.'),
      ('Transport maintenance','archive_v13copies bounded ZIPrecord parser;body-parity contract requires synchronized fixes. Old allow-list/default unchanged.'),
      ('Performance','Host Python harness,token-request cache andearly overlapping regressions;repeated alias normalization is not optimized. No phone inference benchmark or GPU claim.'),
      ('Workflow/data','Owner CSVdecisions are review queues,not automatically promoted approvals. New reviewed annotation import/production calibration needs explicit acceptance.'),
      ('Repository','Started dirty;prior user docs/Android edits retained. Local phase commits only,no push. Failed outputs preserved in versioned artifact locations.'),
      ('Scope correction','French source articles,not French-only app. Unnecessary French-only lexical draft was reverted;no app/UI/language default changed.'),
      ('Not tested','No generator answers,reasoning quality,legal expertise,phone acceptance or independent approval measured in this mission.')]
    section('risks','10. Technical debt and honest limits',table(['Area','Evidence / remedy'],[(esc(a),esc(b)) for a,b in risks]))
    section('owner','11. Owner action list','<p>Start with the actual French source andknown divergences,thenreview the queues below. Only you may supply owner verification. Do not overwrite the measured development baseline.</p>'+table(['File','What to decide'],[
      (code('corpus/labour-code/reports/relations_review.csv'),'Direction,applicability,necessary vs related links;decrees andexternal codes remain missing content.'),
      (code('corpus/labour-code/reports/relation-scope-findings.csv'),'Start with the9known Article586namespace conflicts. Do not approve those proposed targets as current-instrument dependencies.'),
      (code('corpus/labour-code/reports/topics_review.csv'),'Core/related membership;split broad topics where needed.'),
      (code('corpus/labour-code/reports/card-owner-review.csv'),'Whether search extracts/questions represent useful intents without misleading indexing.'),
      (code('corpus/labour-code/reports/rule_cards_review.csv'),'Actor,conditions,exceptions,quantity normalization andscope from exact spans.'),
      (code('corpus/labour-code/evaluation/dev-0002/owner-independent.csv'),'Write independent user questions andALLrequired source spans without tuning on model outputs.'),
      (code('corpus/labour-code/reports/retrieval-failures.csv'),'Inspect actual question,required source,ranked evidence andfinal context before proposing a fix.')])+'<p>Any next generator/default/budget/Android or architecture promotion is a separate decision;do not treat these development metrics as approval.</p>')
    section('reading','12. Reading guide and provenance','<p>Read DESIGN_NOTE andADR-030,thencommon/ingest→hierarchy/units→baseline→relations/lexicon→cards/search_vectors→topics/rules→enriched→evaluation/results. WORKLOG preserves the failures andrepairs. Source access scope is recorded honestly;abstract access is not full-study replication.</p>'+table(['Source','Read scope / application'],[(f'<a id="source-{esc(s["id"])}" href="{esc(s["url"])}">{esc(s["id"])}</a>',esc(s.get('read_scope',s.get('access_status','')))+'<br>'+esc(s.get('application',''))) for s in sources])+details('Answers to the exercises',[
      'Article/unit hashes identify exacttext;ZIP/PDF hashes identify different byte objects. Never normalize canonicaltext just to match a hash.',
      'Only sparse expansion should change. Check word boundaries/order andsource anchor;new alias remains candidate,not exact article admission.',
      'A narrow normal-hours question need not request every exception detail. Applicability andsufficiency require review;lexical references alone do not decide it.',
      'No. If the complete required set itself exceeds the hard input cap,ranking alone cannot fit it;do not silently change caps or claim a complete answer.',
      'The tail has an anaphoric dependency on its own article’s introduction. Whole-source grouping prevents presenting the fragment as a standalone rule.',
      'Require independently reviewed coverage/completeness improvement afterbudget,acceptable negative handling,storage/latency andactual answer quality. Same-assistant development scores alone do not authorize promotion.']))
    data=json.dumps(records,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    nav='<nav>'+''.join('<a href="#'+id+'">'+label+'</a>' for id,label in [('picture','Overview'),('walkthrough','Real examples'),('results','Results'),('files','Files'),('schema','Schema'),('reproduce','Rebuild'),('risks','Limits'),('owner','Owner review')])+'</nav>'
    style='''body{font:16px/1.6 system-ui,sans-serif;margin:0;background:#f5f7fb;color:#17243b}header,main{max-width:1140px;margin:auto;padding:24px}header{padding-top:46px}h1{font-size:2.3rem;line-height:1.15}h2{margin-top:0}section{background:white;border:1px solid #dce3ef;border-radius:18px;padding:26px;margin:22px 0;scroll-margin-top:20px}nav{display:flex;flex-wrap:wrap;gap:10px}nav a,button{padding:8px 12px;border:1px solid #9badc7;border-radius:8px;background:transparent;color:inherit;text-decoration:none}a{color:#2456a6}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.9rem}td,th{border-bottom:1px solid #dce3ef;padding:12px;text-align:left;vertical-align:top}th{background:#edf2fa}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2fa;border-radius:8px;padding:16px;max-height:520px;overflow:auto;font-size:.85rem}code{overflow-wrap:anywhere;font-size:.9em}summary{cursor:pointer;font-weight:600;padding:9px}details{margin:9px 0;border:1px solid #dce3ef;border-radius:8px;padding:5px 10px}.note{border-left:4px solid #3568bc;padding-left:16px}label{display:inline-block;margin:8px}input,select{font:inherit;max-width:100%;padding:7px}svg{width:100%;height:auto}.diagram{overflow-x:auto}.diagram svg{min-width:900px}li{margin:7px 0}footer{padding:25px;color:#53647c}@media(max-width:600px){header,main{padding:12px}section{padding:16px}h1{font-size:1.8rem}}@media(prefers-color-scheme:dark){body{background:#111827;color:#e7edf8}section{background:#182234;border-color:#35445e}th,pre{background:#202f47}td,th,details{border-color:#35445e}a{color:#9cc0ff}input,select{background:#202f47;color:#e7edf8}}'''
    script='''const rows=JSON.parse(document.getElementById('actual-records').textContent);function show(){const q=document.getElementById('case-search').value.toLowerCase(),v=document.getElementById('variant-filter').value;const hits=rows.filter(r=>(!v||r.variant===v)&&(r.id.toLowerCase().includes(q)||r.question.toLowerCase().includes(q)));document.getElementById('case-count').textContent=hits.length+' matching records;showing at most8. No answers were generated.';const out=document.getElementById('case-output');out.replaceChildren();for(const r of hits.slice(0,8)){const p=document.createElement('pre');p.dir='auto';p.textContent=JSON.stringify(r,null,2);out.appendChild(p)}}document.getElementById('show-cases').addEventListener('click',show);show();'''
    page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PackRAG Labour Pack — Full Learning Handoff</title><style>'+style+'</style></head><body><header><p>LOCAL DEVELOPMENT • FRENCH SOURCE CORPUS • NO GENERATION</p><h1>Understand and rebuild the Labour Code knowledge pack</h1><p>Source-preserving data,measured retrieval andan honest record of what remains unverified.</p>'+nav+'</header><main>'+''.join(sections)+'</main><footer>Local branch labour-pack-v1. Read WORKLOG.md for per-phase commits,commands,failed artifacts andrepair history. No publication.</footer><script type="application/json" id="actual-records">'+data+'</script><script>'+script+'</script></body></html>'
    page=readable_prose(page)
    (out/'LABOUR_PACK_HANDOFF.html').write_text(page,encoding='utf8')
    return page


def main():
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--run',type=Path,required=True)
    a=p.parse_args();render(a.workspace,a.run);print('Offline learning handoff rendered from actual evidence.')


if __name__=='__main__':main()
