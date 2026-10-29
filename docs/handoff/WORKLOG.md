# Labour pack worklog

## Phase0 — 2026-10-29

- Owner authorized the collected corpus in the project directory and the full
  layered development-pack mission after the design review.
- Created local branch labour-pack-v1; no reset,stash,publication or push.
- Preserved initial Git status/tracked patch,320source hashes and preimages;
  existing user docs/m5 edits and unrelated Android changes remain untouched.
- Located the supplied French ZIP,589-record JSON,201-page French reference PDF,
  and earlier156-page Arabic extraction with589records and pinned source hash.
  This is inventory only; corpus acceptance awaits phase1hash validation.
- Baseline command: Python pytest.main(['product/tests','tests','-q','--tb=short',
  '--basetemp',workspace_path,'--junitxml',baseline_xml]) with tempfile.tempdir
  inside the workspace and required hard-link permissions. Result1573passed,
  0failures/errors,50.22s. JUnit:artifacts/labour-pack/2026-10-29-0001/baseline-tests.xml.
- Read PDF skill for read/render workflow; bundled pypdf/pdfplumber/Poppler are
  available,while the inference venv lacks PDF packages. Use separate bundled
  PDF extraction commands; no dependency download or model change needed.
- Added mission copy,design note,ADR-030and source access ledger. Clarified dual
  pack outputs,deterministic offline card authorship,early L0/L1baseline,unverified
  cross-edition comparisons and developer-vs-independent evaluation.
- No corpus mutation,card generation,embeddings or LFM completions in phase0.
- Next: French hash-verified ingest; stop on discrepancy before hierarchy/build.

## Phase1 — 2026-10-29

- Added pure offline checksum/archive/article verification and exclusive-output
  ingest in kpack_builder/labour; no owner input modification or inferred corrections.
- Initial unit run:2failures from the misspelled UTF-8-BOM codec alias; corrected
  to utf-8-sig and preserved the failed JUnit.16unit checks then passed.
- First real ingest stopped at32because the TXT includes its declared editorial
  note after the statutory body. Inspected the exact JSON/TXT difference, added
  explicit declared-note verification (not arbitrary stripping) and a regression.
  Final17unit tests pass. Failed ingest diagnosis is preserved in phase1-first-ingest-failure.json.
- Actual ingest verified605payload hashes,exact ZIP/directory byte equivalence,
  pinned French PDF hash,589numbered records,588statutory bodies+256editorial repeal
  notice,278supplement and documented deviations. Canonical strings/hashes preserved.
- Output:corpus/labour-code/extracted/articles_fr.jsonl and reports/ingest.json;
  local rawZIP/PDF copies support offline rebuild. Binary raw/compiled/images are
  excluded from Git; provenance/text outputs are tracked. No distribution attestation.
- Independently counted43910words,median61.5,p90=130,9articles>250words,maximum586
  at997words;173articles/303reference leads,47penalty,32regulatory,55collective,
  11favourable and15definition markers. These match the supplied preliminary facts.
- Full phase1regression1590passed,0failures/errors,50.25s. JUnit:
  artifacts/labour-pack/2026-10-29-0001/phase1-full.xml. No generation/Android change.
- Next: PDF-derived hierarchy with exact article coverage and boundary review images.

## Phase2 — 2026-10-29

- Implemented PDF font/page-backed hierarchy and589exact article assignments.
- Stopped/repaired missing156body-font label and Article444withoutspace using
  observed source typography/page provenance; regressions added.
- Text audit caught2body cross-references falsely accepted as headings(137nodes);
  preserved attempt under artifacts/labour-pack/2026-10-29-0001/phase2-failed-0003.
  Tightened generic heading delimiter rule and retained inter-font whitespace.
- Final135nodes,589leaf assignments,97rendered boundary pages; no gaps/overlaps.
  Actual image samples11,17,64,65,73,88,100,144,152,197visually inspected.
  Full set awaits owner review; nodes remain extracted_candidate.
- Unit/contracts25passed; full1598passed50.09s,0failures/errors/skips.
  JUnit:phase2-unit-0004.xml and phase2-full-0002.xml in mission artifact folder.
- Exact command: bundled Python -B -X utf8 -m kpack_builder.labour.hierarchy
  --workspace corpus/labour-code --renderer <pinned local pdftoppm.exe>.
  Metadata/Arabic structural crosscheck is not equivalence certification.
- Next phase3Arabic source/snapshot hash verification and comparison signals.

## Phase3 — 2026-10-29

- Reused existing589Arabic article extraction only after checking official PDF,
  raw snapshot bytes,LF-normalized snapshot text,article hashes and every range.
- Initial integrity gate failed:old report hashes LF-memory text,Windows saved
  CRLF. Recorded actual hashes/failure before any outputs; now bind BOTH forms.
  Regression verifies both hashes and rejects conflation. No historical rewrite.
- All589texts reconstruct exactly from recorded spans. RawPDF/snapshot copied
  locally; canonical Arabic and original extraction metadata in articles_ar.jsonl.
- Side-by-side CSV has blank owner decisions;edition-signals.jsonl retains all
  raw numeric spans,word components,paragraph/item/reference/marker candidates.
  483divergent_candidate,105equivalent_candidate,1fr_missing(256editorial repeal).
  These are NOT translation equivalence,legal change or currency conclusions.
- Arabic PDF50visually inspected for152maternity context;this sample does NOT
  close whole-extraction visual acceptance. Old internal spacing defects remain.
- Command:inference Python -m kpack_builder.labour.alignment --workspace
  corpus/labour-code --previous-ar artifacts/m5b/labour-code-corpus-0003.
- Final1604regressions passed50.37s;6new alignment contracts passed.
  Initial and final XML/failure evidence retained in mission artifact folder.
- Next phase4units and actual token/baseline measurement. No completions.

## Phase4 — 2026-10-29

-600contiguous source-bound physical units;588statutory bodies reconstruct exactly.
  Only105,335,361,375,450,462,522,533,586split;256notice not retrievable law.
- Actual pinned Granite+nativeLFMtokenization;1200tokenize calls,0completions.
  First restricted server startup timed out;preserved logs;identical pinned
  server succeeded under local execution permissions. No model change.
- Input audit caught initial raw/breadcrumb-only embeddings violating declared
  document_input contract. Preserved initial units/counts/builds;recomputed exact
  title/section/context/canonical inputs. Spans identical;max439Granite/428LFM.
- Frozen120paired FR/ARdeveloper probes then a new immutable132probe version
  adding8Darija and4article-IDchecks before cards/full-set scores. Primary:
  corpus/labour-code/evaluation/dev-0002;no predicted answers;owner sheetempty.
- Signed development L0/L1compatible1.1packs with public test vector key;no release
  or redistribution attestation.600chunks/588sources each;old strict reader
  authenticates,loads and retrieves actual vectors/canonical text.3smokes/layer
  maternity,duration,278all rank1. Harness article-dedup RRF separate from product.
- Commands:python -m kpack_builder.labour.units --workspace corpus/labour-code
  --run artifacts/labour-pack/2026-10-29-0001/phase4-tokenizers-0003;
  python -m kpack_builder.labour.freeze_eval --workspace corpus/labour-code
  --out corpus/labour-code/evaluation/dev-0002; python -m
  kpack_builder.labour.baseline --workspace corpus/labour-code --run
  artifacts/labour-pack/2026-10-29-0001/phase4-early-baseline-0002 --build-id early-0002.
- Final10phase4contracts(including tamper rejection+strict-reader integration)
  and1614full regressions pass;full48.90s. Earlier success XMLdoes not qualify
  superseded input-contract run. Final report:reports/early-baseline.json.
- Next phase5relations;full frozen-set layer comparisons remain phase11.

## Phase5 — 2026-10-29

- Parsed explicit FR/ARlists/ranges,scope refs,penalty references,definition,
  delegation and qualification markers into2092source-span-bound candidates.
- First4unit checks:1failed because Arabic preposition contraction للمواد was
  not detected. Initial2052rows/output preserved under phase5-failed-0001.
  Added explicit prefixed forms;4contracts now pass;actual2092rows revalidated.
- Arabic article header excluded from its own body references. Source offsets
  still point into untouched original canonical Arabic strings.
- Cross-check184references189/190/192and278penalty links269/270/274/276. External
  code references remain unresolved;no invented decree contents or semantic links.
- ALL0mandatory/0owner_verified;candidate detection alone cannot approve need.
  Worksheet owner columns empty;docs/labour-pack/RELATION_REVIEW_GUIDE.md explains
  direction,applicability,justification and when a dependency may be mandatory.
- Command:python -m kpack_builder.labour.relations --workspace corpus/labour-code.
  Full1618tests pass48.15s,0failures/errors/skips. JUnit:phase5-full.xml.
- Existing signed L0/L1path/data unchanged;no runtime/default/generation edits.
- Next phase6search-only lexicon. Semantic dependency approval remains review
  work,not silently claimed complete by the extraction milestone.

## Owner scope correction during phase6 — 2026-10-29

- Owner:FOCUS ON FRENCH;collected French articles,not Darija/Arabic.
- Stop new bilingual authoring/evaluation. Runtime canonical evidence was already
  French;completed Arabic edition work remains immutable archival comparison.
- Phase6multilingual draft had only run3contracts,not built anylexicon. Preserved
  draft source/test under phase6-pre-french-scope-draft;reduced active table and
  new tests toFrench. Existing historical regression tests are not removed.
- Primary dev-0002multilingual freeze is now historical;prepare a NEW French-only
  >=120question freeze before card generation. No silent edits to old frozen sets.
- This owner instruction overrides earlier pasted bilingual deliverables.

## Immediate clarification of scope interpretation — 2026-10-29

- Owner clarified:French ARTICLES,not an entirely French PackRAG. Assistant had
  overinterpreted the source-language correction as a query/product restriction.
- Preserved that unbuilt French-only lexicon draft,then restored multilingual
  search aliases grounded in French source spans. No app/UI/default was changed.
-132probe dev-0002remains primary;no replacement French-only freeze was created.
- Active canonical evidence stays exclusively French. Historical Arabic edition
  comparison is archival provenance,not an additional active source or translation.
- Questions/answers/UI are not forced toFrench;no generation is performed here.

## Phase6 — 2026-10-29

-98candidate lexical mappings/24concepts,all anchored to exact French canonical
  spans;FR/Arabic/Darija terms are optional search aliases,not corpus substitutions.
- Sparse-only expansion bounded at8terms;original question,dense input and
  generator input unchanged. No exact-ID admission inferred from lay terms.
- Initial4contracts/full1622green but adjacent smoke revealed French phrase
  misses:word_terms sorts/deduplicates tokens,so cannot test ordered phrases.
  Added regression:1failed/4passed,preserved. Switched to existing boundary-aware
  contains_alias(normalized text,normalized alias);5contracts now green.
- New immutable lexicon-sparse-smoke-0002.json confirms4actual sparse smoke
  expansions including Mon solde final and Les heures en plus. Original smoke
  retained;its PASS meant channel isolation,not complete phrase coverage.
- Command:python -m kpack_builder.labour.lexicon --workspace corpus/labour-code.
  Full1623regressions pass47.83s,0failures/errors/skips. JUnit:phase6-full-0002.xml.
- Owner clarification/source-vs-language interpretation and its restoration are
  fully recorded above;no Android/UI/language default changed.
- Next phase7deterministic search-only cards fromFrenchsource only;no completions.

## Phase7 — 2026-10-29

-600cards exclusively fromFrenchunits:literal extract+navigation disclaimer,
  keywords,6template questions each;machine_generated,model=null,method/date.
  Arabic field is navigation metadata,NOT substantive legal translation. No
  Arabic corpus input. Preserve multilingual query support without changing app.
- Freeze132questions checked byhash before authoring. Pure make_card accepts
  ONLYunit+lexicon;no eval text/labels/scores enter authoring.
- First20source reviews found dangling90word prefixes;preserved600card attempt.
  Structural-boundary repair then60source reviews found an orphan3.marker before
  Toutefois;preserved second600card attempt. Excluded numeric/letter marker ends;
  reread changed sample extracts150and533. Source/questions unchanged.
-60assistant source reviews complete in card-assistant-review.csv/card-review.json.
  Important omissions32/184/278/533and generic/duplicate/weak template vocabulary
  remain recorded limitations. Never cite generated summaries as law. Owner blank.
- Actual pinned Granite produced4800mapped rows:600canonical,reused byte-for-byte
  from authenticated L1index;600summary+3600question rows.2238new encoder calls,
  exact-input reuse1962rows. KDX profile,norm,count,mapping verified. No native
  completions. Report:search-vectors.json. Storage/latency measured,not zero-cost.
- Commands:python -m kpack_builder.labour.cards --workspace corpus/labour-code;
  python -m kpack_builder.labour.search_vectors --workspace corpus/labour-code
  --run artifacts/labour-pack/2026-10-29-0001/phase7-vectors.
-4new contracts,1627full regressions pass49.52s. All pre-existing tracked source
  hashes unchanged except STATUS/PLAN/DECISIONS;user edits intact.
- Next phase8topic candidates;layer quality comparisons remain phase11.

## Phase8 — 2026-10-29

-58French-source topic candidates cover all588statutory bodies. Names/ranges
  follow inspected PDF hierarchy;explicit developer core seeds separate from
  related range membership and linked definition/penalty/delegation candidates.
- No Arabic source membership,owner approval,mandatory or automatic sufficiency.
  Broad collective-conflict/syndicate groups are known review/refinement work.
- Topic review CSV owner fields blank;candidate expansion remains harness-only
  and bounded,never inject entire topic or use gold query requirements.
- Command:python -m kpack_builder.labour.topics --workspace corpus/labour-code.
-2new membership/review-boundary contracts,1629full regressions pass48.20s.
  JUnit:phase8-full.xml. Existing L0/L1canonical runtime path unchanged.
- Next phase9source-span rule cards;no native completions.

## Phase9 — 2026-10-29

-100French-source REVIEWcards selected by58topic first seeds,152/184/278and
  explicit procedural/quantity priority list,then core seeds;no eval inputs.
- Rule,subject lead,conditions,exceptions,delegations,quantity value/unit/scope
  all exact canonical source spans+hashes.142quantity candidates. Source span
  tests reject edits;owner_verified remainsfalse and review CSV blank.
- Subject field intentionally UNPARSEDsource lead,not fabricated actor parsing.
  Quantity normalized_values remainnull;fractions,compound numbers andlegal
  applicability require review.100cards does NOT mean100verified semantic rules.
- Inspection152quatorze semaines;184duration ranges;278300à500and20000dirhams.
  Exact edition/canonical wording preserved;linked sanctions still candidates.
- Percent/range/boundary regression prevents missing5%or matching un insideaucun.
- Command:python -m kpack_builder.labour.rules --workspace corpus/labour-code.
-3new contracts,1632full regressions pass48.33s. JUnit:phase9-full.xml.
- Next phase10strict new-schema dev packs+unchanged legacy-compatible projections.

## Phase10 — 2026-10-29

- Added isolated strict1.3enriched SQL,manifest,signature/ZIP/DB/KDXreader and
  separate1.1legacy projection. Original product reader/source files unchanged.
- First realL0build failed old sources/KDXsuffix allow-list;preserved layers-0001
  and failure report.1.3now has explicit root search.kdx,exact3payloads,strict
  metadata/hash/profile/count/row checks. Old path/manifest policy unchanged.
- Isolated archive_v13static record-parser copy body must equal old audit code
  under paritytest;onlyfixedpathvalidator adds search.kdx. Duplication is documented
  debt. No suffix disguise or runtime monkeypatch. ADR-030addendum records it.
- Strict SQLobjects/columns/storage/FKs,canonicalJSON,source spans,card/question
  mapping,topic membership,rule fields,primary/searchvector parity checked.
  Independent legacy projection passes existing full validator.
-9phase10contracts incl existingrelation checks pass. Tests deliberately use
  synthetic constant vectors forformatfixtures;neverreported as model results.
  Authentic re-signed altered spans,unknown views and vector sources rejected.
- Real pinned vectors built5layers,each enriched+compatible signedtestpack.
  Sizesbytes:L0=2703815,L1=2734102,L2=6871880,L3=6882162,L4=7120667.
  All600canonical chunks identical between enriched and compatible perlayer;
  15actual-reader retrievalsmokes pass. Full report:reports/layered-builds.json.
- Command:python -m kpack_builder.labour.enriched --workspace corpus/labour-code
  --out corpus/labour-code/compiled/layers-0002. Full1637tests pass66.03s.
- Activepack hasFrench source edition only. Historical Arabic comparison remains
  archival;multilingual queries/search aids remain possible. No Android/default
  change or answergeneration. New1.3host reader NOTAndroid compatibility claim.
- Next phase11frozen development retrieval and actual prompt-token measurements.

## Phase11 — 2026-10-29

- Frozen132probes ×8predeclared variants=L0/L1/L2a/L2b/L3/L4rel/L4topic/L4combined.
  Actual1056rankings,contexts,canonical source strings,decision logs andtoken costs.
  ZEROanswers/native completions. Gold requirements enter scoring AFTERselection;
  separate required-set token diagnostic never supplies context to an answerer.
- Existing prepare()/officialtemplate used with complete sibling groups.
  4physicalchunks,1200evidence,1024prefill,3072context unchanged. Graph/topic
  promotions max2,candidate-only;canonical-article dedup before fusion/metrics.
- Software pilot8contexts passed;post-selection token-demand2probe pilot passed.
  Adding aggregate fields exposed an outdated minimal test fixture(missingarticles);
  failed XMLpreserved,fixture made realistic;3metric/expansion contracts thenpass.
- Completedrun:artifacts/labour-pack/2026-10-29-0001/phase11-full-0001. Sourcecapsule
  and frozen-input hashes unchanged at completion. Actual native12584apply-template
  +35611tokenize calls;exact-requestcache recorded separately;0completions.
- French58supported:Recall@4L0=86.21%,L1=87.93%,L2b=88.51%,L3=90.23%.
  Complete context43/58(L0),45/58(L1),46/58(L2a/L2b/L3). L4combined41/58;
  candidate graph/topic expansion NOTpromoted. No tuning/retry/architecturechange.
- Five/124supported language probes have required sets intrinsically overcaps.
  Other failures include ranking andcontext competition. All8negatives receive
  experimental context;old uncalibrated exact-alias permission0/8. Notansweraccuracy
  or calibrated sufficiency. Paired-cluster CIs/per-category/language tables saved.
- Reports:RETRIEVAL_RESULTS.md/retrieval-results.json/retrieval-failures.csv and
  separate RETRIEVAL_INTERPRETATION.md/json. All actual context/source records saved.
- Ownerclarification audit:French-only fresh rebuild needed no Arabic source.
  Hierarchy/relations archivalARreads nowexplicitopt-in;real1112FRrelation rebuild
  equals active filtered rows exactly. Completed2092historicalcandidate artifact
  unchanged. Newdefaults affectauthoring source selection,not app/querylanguage.
- Offline handoff helper/2contracts drafted whiledata batchran;no frozen runtime
  source changed during it. Actual HTMLassembly/acceptance remainsphase12.
- Final1644full regressions pass79.79s,0failures/errors/skips. Preservation audit
  rechecked320preexisting source hashes and605ownerpayload hashes;onlystate docs
  changed. Direct audit caller first used relative root andfailedclosed;resolved
  root as CLIrequires,thenallhashes match. No corpus mutation/escape.
- Command:python -m kpack_builder.labour.evaluation --workspace corpus/labour-code
  --run artifacts/labour-pack/2026-10-29-0001/phase11-full-0001;thenresults module.
- Next phase12:final self-contained offline handoff/CSV,visual/data checks.

## Phase12 — 2026-10-29

- Built one offlineHTMLlearninghandoff fromactual corpus/SQLite/KDX/runrecords.
 12sections,glossary,SVGpipeline,152/184/278fulltraces,actual384componentvectors,
 everypublicSQLfield/example,source/decision links,commands,exercises/answers,
 risks,owneractions. All1056actualrecords embedded forsearch/profile review.
- FILES_CHANGED.csv lists authoredfiles/durableoutputs/lines/reasons;separate
 EPHEMERAL_TEST_FILES.csv names disposable test/browserfixtures. Rawinputs,
 failedartifacts/sourcecapsules included ininventory;no weights orprivatecustody.
 ENVIRONMENT.json recordsactual Python/PDF/package/nativepins andassetpaths.
- VisualQA found crampedprose/diagramlabels;fixeddisplaytextonly,protecting
 code/JSON/canonicalquotes. Preservedbefore-images/HTML. Largefile/schema tables
 collapsedfornavigation. CLIfragment screenshots wereblank;real browserDOM
 scrolling/screenshot verifiedresults sectionvisible,nohorizontaloverflow.
- Browserhelper found potentialprofilevalue mismatch when displaylabels became
 readable;explicitoptionvalues preserveexactIDs. Regressionadded. Actual8profile
 filters eachreturnthecorrect savedcase;0JavaScripterrors. Desktop/dark/light
 and390pxnarrow examples inspected. No app/phonefontsize orUIsettingchanged.
- Finalsourceaudit flagged9Article586references41–49:theybelongtothe1946dahir
 citedinrepeallist,butparserdefaultscopeproposeslocalarticles. NewfindingCSV/JSON
 preservesexactsourcequote/offset/hash. No experiment/canonicaltext rewritten.
 Proposednextfix:source-span instrument/scope annotations before graphpromotion;
 notablanket586externalrule,becauseitsarticle3referenceexplicitlymeanspresentlaw.
 Alllinks stillcandidate/nonmandatory;L4unpromoted. Consultownerbeforesemanticschange.
- Final1645full regressions pass76.49s,0failures/errors/skips. JUnit:phase12-final.xml.
 Structural/browser/data checks confirm12sections,1056unalteredrecords,0external
 assets,working8filters,realFrenchsourceexamples.0nativeanswercalls inmission.
- Finalacceptance:corpus/labour-code/reports/final-acceptance.json. User/oldruntime
 and605ownerpayloadhashes preserved;no model/default/pin/Android/publish changes.
- Developerpackmissiondelivered;NOTindependentlegalapproval,productiondependency
 graph,answerqualityqualification orAndroid1.3readiness. Ownerworksheetsblank.
- Finalhandoffcommand:python -m kpack_builder.labour.handoff --workspace
 corpus/labour-code --run artifacts/labour-pack/2026-10-29-0001/phase11-full-0001.
