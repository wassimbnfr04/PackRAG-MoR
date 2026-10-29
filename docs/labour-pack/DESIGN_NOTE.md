# Layered Moroccan Labour Code development pack

Date:2026-10-29. Owner approved starting from
`../Code_du_travail_Maroc_FR/`. Branch:`labour-pack-v1`; no push.
The full user mission is preserved in MISSION.md; source checks and the exact
scope actually read are in SOURCES.json. Research results motivate experiments,
not promises about this model/corpus. Read WORKLOG and STATUS for current progress.

Owner source clarification during phase6:active evidence and pack source content
must come from the collected FRENCH articles. Arabic2021comparison remains archived
as completed comparison work;it must not populate active canonical evidence or
search summaries as if it were a translation of French2011. Multilingual questions,
lay aliases and search-only metadata are allowed;do not force PackRAG/UI/answers to
French. No app language/default changes are part of this task. dev-0002remains the
primary132probe French-source evaluation. This clarifies source selection rather
than changing the domain-neutral schema or generator.

## Objective and boundary

Build an inspectable full589-entry French corpus and Arabic edition comparison,
then measure search layers against frozen development requirements. This replaces
the earlier nine-article restriction for THIS authorized development pack only.
The app/default generator,template,native/Granite pins,sampling and token limits
remain unchanged. No LFM answer completion,Android change or publication.
Any future generated answer still requires manual source review before judgment.

No generator calls means no LFM2.5(or other inference API) completion calls. Offline
cards will be transparent deterministic extractive summaries/question templates,
not unreported LLM inference. They record method,template,date,model=null and
machine_generated=true. The owner approved the preceding review's offline-authoring
clarification. Such cards are unverified search aids and may have poor coverage;
we measure that and do not manufacture an improvement. No claimed free-text
translation or expert legal summary is produced by a template.

## Incremental order and gates

Use the mission's phase labels and one local commit per completed phase. Add an
EARLY L0/L1 walking baseline after units/minimal builder exist; do not wait for all
cards/rule cards to complete before real full-corpus retrieval. Independent review
and final owner approval cannot be manufactured. Gated phases:

| Phase | Deliverable | Acceptance |
|---|---|---|
|0|Design/ADR/source ledger/worklog|Baseline1573tests pass; explicit conflict decisions; no dirty-file loss|
|1|French ingest and raw hashes|All manifest files match;589ids;588texts+256notice;278/known divergences preserved|
|2|French PDF hierarchy|Every article has exactly one recorded leaf; gaps/overlaps fail; boundary PNGs and review provenance|
|3|Arabic alignment|Pinned PDF/extraction identities;589article alignment; quantity/reference/marker signal report; no equivalence certification|
|4|Units and EARLY L0/L1|Exact canonical offsets/hashes;token-safe structural splits;real embedding/index retrieval;frozen dev questions before any cards|
|5|Relations|Explicit references/ranges resolved or flagged;typed candidate review;mandatory only justified applicable links|
|6|Lexicon|Provenance/status/target validation;FTS-only opt-in expansion;no generator language claim|
|7|Cards/questions|No eval input to pure card-builder;separate search-only data;>=60manual source spot-checks;errors recorded|
|8|Topics|40-60source-backed topic groups with core/related membership;candidate status;no whole-topic injection by default|
|9|Rule cards|~100documented choices;every substantive value links exact source span/hash;owner fields blank|
|10|Layered schema/builder|Strict new validator+signed development enriched pack;legacy compatible projection;old reader remains strict|
|11|Layered evaluation|>=120frozen FR/AR development queries;Recall1/4/8,precision,MRR,complete pre/post-budget coverage,negatives,cost,CIs|
|12|Offline learning handoff|Real examples152/184/penalty;complete file/schema/source mapping;commands,results,exercises,risks,owner tasks|

Relevant unit/interface/adjacent/regression checks apply after each code phase;
failures stop dependent work. Ordinary implementation bugs within this design may
be repaired with failed evidence preserved. New architecture/default/budget/model
decisions or semantic policy repairs outside this scope come back to the owner.

## Data ownership and provenance

`corpus/labour-code/raw/` holds copied ZIP and pinned reference PDFs; `extracted/`
holds rebuildable text-only records; `reports/` holds measurements/review queues;
`compiled/` holds data-only signed packs and vectors. The owner's collection is
read-only and remains independently hashable. Canonical French text is the exact
articles.json body, not a rewritten PDF transcription; raw article files retain
their original header/line endings. The256notice is editorial/repealed metadata,
not invented active statutory text. Cross-language dates are separate editions.

Statuses:extracted_candidate,dev_reviewed with assistant justification,owner_verified
only via owner-supplied review decisions. No fabricated verification,current-law
claim,translation equivalence or redistribution approval. Signed development
packs use the public interop TEST key only and clearly say NOT RELEASE.

Article ids:`MA-65-99:fr:2011-10-26:art152`; physical units add stable part suffixes
and Unicode-scalar source offsets. French and Arabic editions never silently
overwrite each other. Per-article automatic comparison detects discrepancies;
matching numbers/counts is not proof of equivalent meaning.

## Layers and source mapping

L0=canonical article units (S1,S5,S16); L1=verified PDF hierarchy breadcrumbs in
both search_text and explicit embedding_input (S1,S2). Canonical display unchanged.
L2a=extractive generic search summaries/keywords (S3); L2b=offline question vectors
mapped/deduplicated to canonical units before ranking metrics/fusion (S4).
L3=FTS-only lexicon expansion (S5,S16); L4a=reviewed relation completion (S7);
L4b=bounded topic-group experiments (S12/12b). Split those ablations so benefits
are attributable; all use the same canonical text,query set,model pins and budgets.
Rule-card provenance uses source spans inspired by S13; no rule card is cited as law.
S8-S11 motivate separate error/coverage reports. S14is NOT adopted. Existing RRF
from S15 remains the basic fusion, with one canonical unit vote per search channel.

At most4physical context chunks,1200evidence cap,1024full French prefill and the
same native LFM tokenizer. Report when complete requirements do not fit; do not
silently increase budgets or claim a universal hardest-question chunk count.
Each question's all-required article/token demand is measured from evaluation
labels ONLY for scoring; the live retriever never sees those labels or gold text.

## Compatibility and schema decision

The existing Python reader accepts1.0-1.2and enforces an exact DB schema; the
current Android reader cannot be assumed to accept v-next. Do NOT weaken those
validators. Add an isolated strict layered schema1.3 reader/validator for the
evaluation harness, and build a compatible1.1French-only projection with existing
tables and one vector per chunk. The enriched SQLite adds instruments,editions,
hierarchy_nodes,units,unit_versions,search_cards,search_vectors,typed relations,
lexicon,topics,topic_members,rule_cards. Signed manifest and exact SQL/index mapping
are checked by the new validator. A second signed search-vector payload is mapped
to canonical unit ids; vectors never become citeable evidence.

Old runtimes load the compatibility projection, not schema1.3. Experimental host
evaluation loads the validated richer layers explicitly. This meets backward
operation without claiming the new schema already works in the unchanged app.
Arabic edition data remains comparison/search metadata; compatibility evidence
targets the stated French edition. Arabic/Darija queries do not qualify generation.

## Evaluation and review integrity

Freeze>=120developer queries,source labels,category,language and edition BEFORE
card generation. Card code is a pure corpus/template transformation with no eval
input and a source capsule proving its inputs. Never use evaluation questions as
hypothetical card queries. The independent owner set is an EMPTY template and
annotation guide; do not create fake held-out approval. BSARD is optional; LLeQA
is gated and overlaps BSARD, so neither is required or downloaded silently.

Report macro article recall,complete-required query coverage,source/context
precision separately,MRR,unsupported context admission,token demand and actual
post-budget coverage. Bootstrap paired query/category groups and disclose that
confidence intervals do not correct assistant label bias. Count canonical articles,
not duplicate question-vector hits. Layout/hierarchy and meaningful derived records
receive explicit manual source review; owner decision columns remain blank.

## Git and initial state

The working repository starts dirty from earlier authorized experiments. Initial
HEAD,tracked patch,status and320source hashes are preserved under
`artifacts/labour-pack/2026-10-29-0001/`. Two pre-existing user edits in docs/m5 are
preserved. Phase commits stage explicit mission-owned paths only, not weights,
private keys,old artifacts or unrelated Android work. This branch is a local
incremental working branch, not a clean release/publication claim. The handoff
documents reproduction prerequisites and this baseline state honestly.
