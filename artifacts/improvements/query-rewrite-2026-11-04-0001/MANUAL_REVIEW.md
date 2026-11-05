# Manual review of the query wording run

This source-based developer review uses `run-0004`. Full original questions, emitted rewrites and exact selected chunk IDs are in `run-0004/records.jsonl`. Model text below is paraphrased in English where appropriate. The review judges the rewrite as a search query, separately from whether the prompt happened to contain its labeled evidence. No final answer was generated. Coverage counts show the number of required evidence groups present for original / terminology / model.

| Case | Coverage | Manual observation |
|---|---|---|
| L01 | 1/1 · 1/1 · 1/1 | French rewrite preserves the monthly wage, service longer than one week and absence of serious misconduct. Both alternate searches bring the notice provision from third to first. |
| L02 | 1/1 · 1/1 · 1/1 | The rewrite retains proof of a work relationship without a signed contract. The provision reaches every prompt. |
| L03 | 1/1 · 1/1 · 0/1 | Reorder-only paraphrase keeps meaning but drops the hiring-disclosure provision from second to seventh. This is a ranking regression even with preserved intent. |
| L04 | 1/1 · 1/1 · 1/1 | Model copied the question. The duration and extension provision was already present. |
| L05 | 0/2 · 0/2 · 0/2 | Model mixes French and English but retains base leave and seniority topics. Both target articles appear in each shortlist. First two arms stop at missing companion evidence. The model arm packs unrelated leave, penalty and payment articles without either target. |
| L06 | 1/2 · 2/2 · 1/2 | Model preserves both requests. Curated search phrases bring both hearing and notification into the prompt. Read Article 62 for the hearing and Article 63 for delivery of the decision. |
| L07 | 1/1 · 1/1 · 1/1 | Model copied the original, including Article 13 and its stated conditions. Exact citation remains first. |
| L08 | Unsupported | Model drops the statutory framing and at-home qualifier. The packed provisions offer no fixed monthly home internet amount. |
| L09 | Unsupported | Equivalent wording. The packed labor and tax-adjacent passages do not specify laptop VAT. |
| R01 | 1/1 · 1/1 · 1/1 | Model added numbering, expanded to two questions and dropped the before-opening purpose from the output. The numeric guard used original search, which found shutdown and LED verification. |
| R02 | 2/2 · 2/2 · 2/2 | Short rewrite omits the explicit without-yanking constraint. The packed original connector handling and brush instructions cover both requests in all arms. |
| R03 | 1/1 · 1/1 · 1/1 | Model copied the request. The pack's Input Cover placement and flush-corner check survived. |
| R04 | 1/1 · 1/1 · 1/1 | Model changes removing the wheel, which has a quick release and caliper brake, into removing the quick release and brake. The existing original search still supplies the wheel-removal passage. |
| R05 | 1/2 · 2/2 · 2/2 | Model writes Chinese and substitutes an air container for inner tube. Original retains tube removal. Both additions surface the separate inspection/debris passage. All three also admit a laptop passage. |
| R06 | 1/1 · 1/1 · 1/1 | Model writes Chinese and loses the while-inflating condition. Every arm retains the slow-inflation check and also admits unrelated laptop text. |
| R07 | Unsupported | Equivalent wording. The pack explicitly says it gives no exact pressure. The other selected passages describe removal or inflation procedure. |
| R08 | Unsupported | Paraphrase retains Framework Laptop 16 and torque. Every arm nevertheless supplies only Laptop 12 excerpts. They do not establish the requested specification. |
| R09 | 1/2 · 1/2 · 1/2 | Rewrite drops the already-off qualifier. Actual evidence says to check each bottom screw if the cover resists. A different chunk refers to T5 fan fasteners, but the specified T5 Torx bit for preparation and the bottom screws is not packed. |
| S01 | 0/1 · 0/1 · 0/1 | Model writes Chinese but preserves the single-GPU intent. It raises the right passage to fourth. The actual prompt omits it in all arms. |
| S02 | 1/1 · 1/1 · 1/1 | An added numeral from list formatting triggers original-search fallback. All arms contain the build setting. |
| S03 | 1/1 · 1/1 · 1/1 | Model writes Chinese and risks changing user-only scope into one-file wording. The Windows user-level configuration remains in all prompts. |
| S04 | 1/1 · 1/1 · 1/1 | Model copied the request. The custom split recipe and argument reference were already present. |
| S05 | 1/1 · 1/1 · 1/1 | Model copied the request. The packed n-gram map-key method and occurrence threshold address it. |
| S06 | 2/2 · 2/2 · 2/2 | The rewrite introduces list numerals. The guard falls back to the original. A single chunk covers the NDK environment variable and ABI. |
| S07 | 1/1 · 1/1 · 1/1 | Equivalent question. The Winget command survives in each arm. |
| S08 | Unsupported | Model copies the question. The returned installation passages describe other platforms or package systems and do not establish the requested FreeBSD apt command. |
| S09 | Unsupported | Model inserts an unrequested date. Original search fallback retrieves container documentation but no measurement for the requested configuration. |

The reviewed top-six and prompt-coverage research is a separate earlier experiment. These prompt counts use this run's native four-chunk budget and its own frozen case set.
