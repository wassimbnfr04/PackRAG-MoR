# TASK: Build the Moroccan Labour Code Knowledge Pack (structured, layered, measurable)

You are continuing PackRAG (offline Android RAG; one frozen generator LFM2.5-2.6B; signed data-only .kpack files).
Read first: STATUS.md, PLAN.md, DECISIONS.md, docs/adr/*, docs/m5/*, the latest retrieval/coverage reports
(COVERAGE_CONTEXT_GATE_2026-10-29.md, COVERAGE_V2_RESULTS_2026-10-29.md, retrieval-scope audit 2026-10-28),
kpack_builder/schema.sql, product/packrag/*.py. Work on a new branch `labour-pack-v1`. Do not push.

The owner wants to LEARN and fully understand everything you build. The handoff document (Phase 12) is a
first-class deliverable, not an afterthought. Comment code to explain WHY, not just what.

## 0. Inputs

1. French corpus (owner-collected, 26 Oct 2026): `Code_du_travail_Maroc_FR_MaLoi_Adala_20261026.zip`
   - `articles.json` (589 entries: 588 texts + explicit repealed notice for Art. 256), `articles/article_NNN.txt`,
     `code_du_travail_fr.txt`, `sources/` (Ma Loi originals + manifest, Adala PDF reference), `audit/`
     (Art. 278 supplement, annotation removals, validation, corrections.csv), `SHA256SUMS.json`, `LIRE_MOI.txt`.
   - Primary text: Ma Loi. Comparison/supplement: Adala French PDF
     https://adala.justice.gov.ma/api/uploads/2024/04/30/code%20du%20travail-1714463246806.pdf
     (SHA256 91c67dd23c5a2d9aa01c997542ed547b4077135c2528baf74e2a385ea5dfc8f3), cover says
     "Version consolidée en date du 26 octobre 2011".
   - Preserved divergences documented in LIRE_MOI (Art. 219 first paragraph, Art. 222, typos in 219/303/472,
     Art. 32 point 1). Do NOT silently correct them.
2. Arabic official text: Adala Arabic PDF, consolidation 2021-02-09
   (SHA256 853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af), already used in the 9-article pilot.
3. Measured facts about the French corpus (verify them yourself): median article ≈62 words, p90 ≈130, only 9 > 250
   words (largest Art. 586, list of repealed texts, ≈997 words); whole code ≈44k words; 173 articles contain 303
   explicit "article(s) N" references; 47 penalty articles ("amende de"); 32 mention "voie réglementaire";
   55 "convention collective"; 11 "plus favorable"; ≈15 definition patterns ("on entend par", "est considéré").
   No Livre/Titre/Chapitre/Section headings are present in the extracted articles.

## 1. Why this design — read these sources before implementing (cite them in the ADR and handoff)

| # | Source | What we take from it |
|---|---|---|
| S1 | StrucChunk: Structure-Aware Retrieval for Legal Document RAG — https://arxiv.org/html/2610.26313 | Keep legal units whole (article = unit), split only oversized ones at structural boundaries, prepend a hierarchy breadcrumb, append short summaries of cited provisions. Reported Recall@5 0.557→0.804 (CrPC); 97.6% cross-reference preservation. |
| S2 | Anthropic, Contextual Retrieval — https://www.anthropic.com/news/contextual-retrieval | Add chunk-specific context before embedding AND before BM25 indexing (failures −35% embeddings only, −49% with contextual BM25, −67% with reranking). We apply context in `search_text`, never in canonical text. |
| S3 | Towards Reliable Retrieval in RAG Systems for Large Legal Datasets (Summary-Augmented Chunking) — https://arxiv.org/abs/2510.06999 | Document-level retrieval mismatch is common in legal corpora; generic summaries attached to chunks reduce it and beat expert-targeted summaries. |
| S4 | Hypothetical Prompt Embeddings (HyPE) — https://arxiv.org/html/2607.29402 | Generate likely questions per chunk OFFLINE, embed them, map back to the chunk: question-to-question matching, zero query-time cost (claim recall 53.6→71.5, context precision 42.3→63.5). Watch its noted risk: duplicate hits/noise. |
| S5 | BSARD: A Statutory Article Retrieval Dataset in French — https://arxiv.org/abs/2108.11792 (code: https://github.com/maastrichtlawtech/bsard) | Lay vs statutory vocabulary gap is the core difficulty; 1,100+ jurist-labelled French questions over 22,600 articles; usable as an external method check (check dataset license; academic use). |
| S6 | LLeQA (Interpretable Long-Form Legal QA) — https://arxiv.org/abs/2309.17050 | French statutory long-form QA with expert annotations; reference for answer structure and evaluation. |
| S7 | G-DSR: Finding the Law (graph-augmented statute retrieval) — https://arxiv.org/abs/2301.12847 | An article's meaning depends on the structure of the statute; structure/graph information improves retrieval. Justifies hierarchy + relations as pack data. |
| S8 | Hallucination-Free? Assessing Leading AI Legal Research Tools — https://arxiv.org/abs/2405.20362 | Commercial legal RAG still hallucinates 17–33%. Failure modes to design against: misgrounding, outdated authority, false premises, similar-but-irrelevant retrieval, longer answers. |
| S9 | The Power of Noise — https://arxiv.org/abs/2401.14887 | Related-but-non-answering passages hurt most (one distractor: 0.564→0.428 accuracy); position matters. Justifies curated bundles over "send everything". |
| S10 | Lost in the Middle — https://aclanthology.org/2024.tacl-1.9/ | Position of evidence affects use; put strongest evidence nearest the question. |
| S11 | Sufficient Context (ICLR 2025) — https://arxiv.org/abs/2411.06037 | Relevance ≠ sufficiency ≠ answer support; measure separately. |
| S12 | SetR (ACL 2025) — https://arxiv.org/abs/2507.06838 and GeoRAG / Covering the Unseen — https://arxiv.org/html/2606.29328 | Select evidence sets that cover the question's information needs, not a similarity ranking. Our offline equivalent: curated topic bundles. |
| S13 | IRAC semi-structured legal dataset — https://arxiv.org/abs/2406.13217 | Rule elements (rule, conditions, exceptions, application) as structured data; basis for rule cards. |
| S14 | Adaptive-k — https://arxiv.org/abs/2506.08479 | Context only: score-gap cutoffs; NOT adopted here (unreliable on multi-part questions). |
| S15 | Reciprocal Rank Fusion (Cormack et al., SIGIR 2009) — https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf | Background for the existing hybrid fusion. |
| S16 | SQLite FTS5 — https://www.sqlite.org/fts5.html ; Granite embedding model card — https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2 | Technical references for the index and embedder already pinned. |

If a source cannot be reached, say so in the handoff; do not paraphrase it from memory as if verified.

## 2. Hard constraints

1. Do not change the generator, chat template, llama.cpp pin, Granite embedder, sampling, or any product default.
   No generator calls in this task (retrieval/context only). No Android changes.
2. Canonical legal text is never rewritten. Everything generated (summaries, questions, cards, lexicon entries,
   topic mappings) is stored in separate fields/tables, labelled `machine_generated` with method/model/prompt/date,
   used ONLY for search or review, never cited as law.
3. Never fabricate verification. Statuses: `extracted_candidate` → `dev_reviewed` (assistant, with written
   justification) → `owner_verified` (only the owner sets this). Legal currency is never inferred from a website.
4. Runtime stays domain-neutral. Law-specific knowledge lives in pack data.
5. Schema/manifest changes are a NEW pack schema version with an ADR and DECISIONS entry; old packs and the
   existing runtime path must keep working (populate the existing `chunks`/`chunks_fts`/vectors so the current
   runtime can still load the pack). Record the full test count first; keep it green; never skip/delete tests.
6. Historical artifacts are immutable; outputs go to new versioned directories. The collection-stage corpus stays
   separate from the compiled pack (rebuildable without re-downloading).
7. Any question set used for evaluation must be frozen BEFORE you generate article-card questions, and the
   card generator must never see evaluation questions (prevents leakage).

## 3. Phases (one commit per phase; tests after each; stop and report on failure)

### Phase 0 — Design note + ADR draft
`docs/labour-pack/DESIGN_NOTE.md` + ADR "Layered legal knowledge pack schema". Map each layer below to the sources
(§1), list schema changes, back-compat plan, and what is deliberately NOT done. Stop on any constraint conflict.

### Phase 1 — Ingest and validate the French corpus
Workspace: `corpus/labour-code/` with `raw/` (copied ZIP + hashes), `extracted/`, `reports/`.
Verify SHA256SUMS, 588 texts + Art. 256 repealed notice, numbering 1–589, Art. 278 supplement, documented
divergences preserved. Output `extracted/articles_fr.jsonl` (stable ids e.g. `MA-65-99:fr:2011-10-26:art152`).

### Phase 2 — Hierarchy extraction (the biggest cheap win)
From the Adala French PDF (and Arabic PDF for cross-check), extract Livre / Titre / Chapitre / Section headings
with article ranges. Every article must map to exactly one leaf; report gaps/overlaps. Output
`extracted/hierarchy.jsonl` and a breadcrumb per article (e.g. "Code du travail › Livre II › Titre … ›
Chapitre … › Article 152"). Include rendered page images for every heading boundary in `reports/` for review.

### Phase 3 — Arabic alignment and edition comparison
Extract all Arabic articles from the 2021 Adala PDF (same rules: original wording, documented whitespace/footnote
normalisation). Align FR(2011) ↔ AR(2021) by article number. Automatic comparison signals: presence, paragraph/
item counts, all quantities (digits and number words, FR and AR), referenced article numbers, key markers.
Status per article: `equivalent_candidate | divergent_candidate | ar_missing | fr_missing`. Produce
`reports/fr_ar_divergence.csv` with side-by-side text for review. Never decide legal currency; divergent articles
get a flag the app can use to show Arabic and warn.

### Phase 4 — Units
One unit per article. Split only articles > ~250 words (verify the 9) at numbered-clause/paragraph boundaries,
linked to the parent; Art. 586 handled as a reference list. Measure actual LFM2.5 tokens (native tokenizer) and
Granite tokens per unit; `reports/token_lengths.csv`.

### Phase 5 — Relations (candidates + review)
Extract and type candidates:
- `references` (all explicit article refs incl. lists/ranges, "livre II", "présente loi" scope refs),
- `penalty_for` (penalty article → rule articles it sanctions),
- `defines` (definition articles → term),
- `delegates_to` (external: "voie réglementaire", decree, convention collective; record what is delegated),
- `exception_of` / `condition_of` candidates from markers (sauf, toutefois, sous réserve, à condition,
  par dérogation, nonobstant, plus favorable; Arabic equivalents) — review aids only.
Output `extracted/relations_candidates.jsonl` + `reports/relations_review.csv` (blank owner decision columns)
+ an annotation guide (when a reference is mandatory vs merely related). Mark `dev_reviewed` only with a
written justification; `mandatory=true` only for reviewed exception/condition/definition/penalty links.

### Phase 6 — Lexicon
`extracted/lexicon.jsonl`: lay / Darija / Arabic / French-legal term mappings (e.g. renvoi→licenciement,
préavis, indemnité de licenciement, SMIG, CNSS, heures supplémentaires, congé payé, période d'essai, CDD/CDI),
each with target articles/topics, language, provenance and status. Used for query expansion in FTS only.

### Phase 7 — Article cards + hypothetical questions (search-only)
For every unit: a 2-sentence generic summary (FR and AR) and 5–8 likely user questions (French formal, French lay,
MSA, Darija, Arabic lay), plus keywords. Record generator, prompt, date. Spot-check ≥60 cards against the
canonical text and log errors. Store cards in their own table; each question gets its own vector mapped to its
unit (HyPE). Also produce a `search_text` per unit = breadcrumb + summary + keywords + canonical text
(contextual BM25 per S2). Canonical text untouched.

### Phase 8 — Topic bundles (issue spotting)
40–60 labour-law topics (embauche, période d'essai, CDD/CDI, suspension, licenciement (procédure, préavis,
indemnités, recours), démission, congés payés, maternité/allaitement, durée du travail, heures supplémentaires,
repos hebdomadaire, jours fériés, salaire/SMIG, mineurs, femmes, santé-sécurité, médecine du travail,
représentants du personnel, syndicats, conventions collectives, conflits du travail, inspection, sanctions…).
Each: core articles, related articles, linked definitions/penalties/delegations, status `extracted_candidate`
until reviewed. Output `extracted/topics.jsonl` + review CSV.

### Phase 9 — Rule cards for ~100 high-value articles
Choose articles by topic importance (document the choice). Fields: subject (who), rule, conditions, exceptions,
quantities (value, unit, applies_to), linked sanction, delegation, source span offsets into canonical text.
Every field must point to a span of the canonical text. Status `dev_reviewed` at most; owner review CSV.

### Phase 10 — Schema v-next and builder
New schema version (ADR) adding, alongside the existing tables: `instruments`, `editions`, `hierarchy_nodes`,
`units` (or extend chunks with parent/hierarchy ids), `unit_versions` (fr/ar, edition, divergence flag),
`search_cards`, `search_vectors` (vector_row → unit_id, kind: unit|question|summary), typed `relations`
(type, mandatory, verification_status, provenance, justification), `lexicon`, `topics`, `topic_members`,
`rule_cards`. Second vector index file for search vectors (or a documented KDX extension). Validators in
kpack_builder (Python) + shared test vectors. Existing runtime must still load and answer from `chunks`.
Measure pack size.

### Phase 11 — Layered packs + retrieval evaluation (no generation)
Build signed DEVELOPMENT packs (test key), same canonical text, adding one layer at a time:
L0 raw article units → L1 +breadcrumb search_text → L2 +article cards & question vectors →
L3 +lexicon expansion → L4 +relation/topic bundle expansion (evaluation-harness profile only).
Question sets (frozen and hashed BEFORE Phase 7):
- DEV: ≥120 developer-authored French + Arabic questions (direct, lay/Darija, no article number, compound,
  exception, penalty, definition, delegated-to-decree, unanswerable), each with ALL required article ids.
- OPTIONAL external method check: a BSARD subset (license permitting), clearly separated.
- HOOK for the owner's independent set (empty template + annotation guide; never tune on it).
Metrics per layer: Recall@1/4/8 of ALL required articles, MRR, context precision, false admission on
unanswerables, context tokens, latency. Report with bootstrap CIs and per-category tables.

### Phase 12 — Learning handoff (required deliverable)
Write `docs/handoff/LABOUR_PACK_HANDOFF.html`: ONE self-contained HTML page (inline CSS, no external assets,
readable offline, light/dark friendly). NOT a raw Markdown dump. Plain, friendly explanatory style for an
engineering student who must be able to rebuild everything by hand. Required sections:
1. The big picture in 10 lines + a diagram (inline SVG) of the pipeline: raw → extracted → reviewed → pack → runtime.
2. Glossary (every term: unit, breadcrumb, FTS5, BM25, dense vector, RRF, HyPE, relation types, statuses…).
3. Walkthrough with REAL data: trace Art. 152, Art. 184 and one penalty article through every phase, showing the
   actual JSON/SQLite rows, the search_text, its questions, its relations, its topic bundle and its vectors.
4. File-by-file table: every file created or modified — path, NEW/MODIFIED, purpose, what changed and WHY,
   how to run/test it. Link each to the design decision and source (S1–S16) that motivated it.
5. Data model: every table and field, with an example row and why it exists.
6. Decisions and rejected alternatives (e.g. why not fixed-size chunks, why no score filter, why cards are
   search-only), each with its source.
7. Results: layer-by-layer retrieval tables with plain-language interpretation and honest limits.
8. Reproduce by hand: exact commands in order, expected outputs, how long each step takes.
9. Exercises to learn by doing (with answers at the end): e.g. add a relation and rebuild; add a lexicon entry and
   see a query change; find why a given question fails; verify one rule card against the PDF.
10. Technical-debt and risk register: every shortcut, unverified item, known bug, and what it would take to fix.
11. Owner action list: what needs the owner's review/verification and the exact files to review.
12. Reading guide: which source to read for which part of the code, in recommended order.
Also produce `docs/handoff/FILES_CHANGED.csv` (path, status, lines added/removed, one-line reason) and keep a
running `docs/handoff/WORKLOG.md` appended after each phase (what was done, commands, results, surprises).

## 4. Acceptance
- Full test suite green (count recorded); old packs/runtime unchanged (parity proven).
- Every FR article ingested and mapped to the hierarchy; FR/AR divergence report produced.
- Relations, lexicon, topics, cards and rule cards exist with honest statuses and review CSVs.
- Layered signed dev packs build and validate; sizes measured.
- Layer-by-layer retrieval report on the frozen DEV set (plus optional BSARD check).
- Handoff HTML, FILES_CHANGED.csv and WORKLOG.md complete and consistent with the actual code.
- No claim of legal correctness, currency, owner verification, or answer quality.

## 5. Working style
Small commits per phase on `labour-pack-v1`. Ask the owner before any change outside this scope. On any failure:
stop dependent work, record it, fix, rerun; keep failed records. Final message: short summary + link to the handoff.