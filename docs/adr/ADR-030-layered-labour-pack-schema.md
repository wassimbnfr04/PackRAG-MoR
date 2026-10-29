# ADR-030: Layered legal pack data with a legacy projection

Date:2026-10-29. Status:approved mission design; phases gated by measured results.
Owner approved the full-corpus mission and preceding review adjustments. See
docs/labour-pack/DESIGN_NOTE.md,MISSION.md,SOURCES.json for exact scope and sources.

Problem:9article pilots cannot qualify corpus retrieval. Failed coverage heuristics
must remain immutable; do not adopt another cutoff or change the generator.
Organize the supplied589French records and separate Arabic2021edition into
source-preserving units,hierarchy,reviewed relations and optional search-only aids.
Measure a minimal full-corpus baseline early and each added layer independently.

Decision: isolated schema1.3with exact enriched SQL and signed vector mappings;
compatible schema1.1projection uses existing strict tables/one vector per chunk.
Existing readers stay unchanged and reject unsupported1.3. New rich reader is
harness-only; no Android or product-default promotion. Layer/query APIs operate
on generic unit/parent/relationship/card data; Moroccan rules remain in pack data.

No LFM/native answer completion or external generative API. Offline cards are
explicitly machine_generated deterministic extracts/templates,model=null,with
method/template/date and source spans. No expert-authored/paraphrased Arabic
translation is fabricated. Generated material is indexed/search-only,never legal
evidence or an alternate canonical answer. All quoted evidence retains original
edition,text,offsets and hashes. Only owner actions can set owner_verified.

Mandatory relationships require written review justification and applicability;
mere references and same-topic membership are not sufficient. External decrees
remain unresolved external dependencies,not invented content. Topic expansions
are bounded harness ablations,not the runtime equivalent of SetR. Extra question
vectors collapse to canonical units before ranks/metrics;storage and latency are
measured,not called zero query-time cost.

No changing canonical French to match Arabic2021or inferred current law. Automatic
edition comparisons produce candidate flags,not legal equivalence. Full native
tokenizer/Granite input limits govern splitting;250words is a review heuristic.
Existing budget constraints and complete companion handling remain enforced.

Sources:S1StrucChunk supports legal boundaries;S2contextual FTS/dense;S3generic
search summaries;S4offline question indexes;S5/S6French statutory evaluation;
S7structure;S8-S11honest error/sufficiency/context reporting;S12set coverage;
S13source-linked rule elements;S14not adopted;S15existing RRF;S16FTS/Granite pins.
Their results are not PackRAG performance. Exact URLs/access scopes in SOURCES.json.

Validation:baseline1573host tests passed50.22s. Each phase adds relevant meaningful
contracts/adjacent checks,regressions and actual retrieval smoke once a pack exists.
Freeze dev queries before cards,keep independent-owner worksheet empty,record
all failures and every new artifact hash. Finish with self-contained offline HTML
handoff,actual per-layer results,full file/change table and append-only worklog.

Phase10transport correction:old sources/allow-list has no KDXsuffix;first build
failed before acceptance. New1.3declares ONE additional root data path search.kdx,
strict media/hash/count/mapping checks,using an isolated copy of the unchanged
bounded ZIPrecord parser with its own fixed-path validator. A parity contract
requires the parser body stay identical to the product parser. No monkeypatch,
old allow-list change or misleading .json/.txt disguise. Duplication is explicit
maintenance debt;future parser fixes must update both under the parity test.
Old readers still reject1.3;legacy1.1projection has onlyold payloads/tables.
