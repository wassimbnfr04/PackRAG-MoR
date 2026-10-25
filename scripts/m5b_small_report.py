"""Manual assistant source reading plus mechanical audit; no human scores invented."""
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from product.packrag.config import file_sha
from scripts.m5b_product_check import evaluation_sources,write

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/m5b'
NOTES={
 'P01':('CORE_RULE_CORRECT_SPURIOUS_GAP','Raw answer correctly distinguishes two-day daily-paid and eight-day monthly-paid notice under the supplied premise. It then invents an English GAP saying the question does not establish payment categories, although it explicitly does; the GAP also ends in stray script/protocol fragments. Withholding the explanation remains appropriate. Original rejection was gap wording; repaired validation returns quote-only for the GAP language mismatch.'),
 'P02':('CORE_FACTS_CORRECT_WORDING_NEEDS_REVISION','Raw answer recovers month-and-half for the CDI employee and one day per work-week capped at two weeks for CDD under six months. Opening wording mixes the employee heading with an unasked cadre category; the last summary omits the cap already given earlier. Original quantity rejection was an inflected/noun-before-number parser defect (يوما واحدا / بيوم واحد), not an incorrect value. Revalidation accepts it after the general language repair. Not an independent legal adequacy approval.'),
 'P03':('CORE_AGE_CONCLUSION_CORRECT_PROTOCOL_AND_ATTRIBUTION_FAILURES','Raw14<15 conclusion is supported, but it writes bare S1 in prose, says current age rather than explicitly attributing14 to the user, and appends irrelevant English GAP text about daily-age calculations with protocol/foreign-script contamination. The validator originally reported identifier_not_in_cited_units; per-line diagnostics also expose absent user attribution. The language guard now returns quote-only. Do not count the entire raw output as a clean correct answer.'),
 'P04':('FAVOURABLE_RULE_CONCLUSION_WITH_MISLEADING_CANCELLATION_WORDING','The fourteen-week/medical-certificate facts and conclusion that a more-favourable provision is allowed are supported. But تلغي الإجازة المعتادة and تُستثنى منه الإجازة المعتادة are misleading/ambiguous about cancellation versus applying a more-favourable protection. Automatic acceptance does not settle this scope problem; it needs clearer wording and independent legal review.'),
 'P05':('ADEQUATE_SOURCE_BASED_RESPONSE_ASSISTANT_REVIEW','Raw explanation directly rejects deducting breastfeeding time from pay or ordinary rest, identifies paid working time/independent rest, twelve months after return and half-hour morning plus half-hour afternoon. It does not invent remedies. The source itself calls the combined duration هذه الساعة. Original rejection came from missing noun-before-number/demonstrative singular-hour parsing, not an invented extra hour. Revalidation accepts the unchanged actual emission.'),
 'P06':('CORE_SECTOR_FACTS_CORRECT_MISLEADING_OPENING_AND_CLUTTER','Correctly assigns44weekly/2288annual to non-agricultural work and2496annual to agricultural work; it does not invent an agricultural weekly number. However the opening نعم is ambiguous against a question asking whether44also applies to agriculture, and the answer repeats facts, adds unasked historical wage-reduction material and blurs the crop/regulation scope. Needs a direct qualified response; do not call it a clean expert explanation merely because accepted.'),
 'P07':('NO_COMPLETED_FINAL_TOKEN_LIMIT','Both required articles were retrieved/admitted/selected. Generation exhausted the frozen1536-token ceiling without a completed final; no private reasoning was saved. This is a real generation usability failure, not an admission miss or a scored wrong legal answer. Neither a partial supported answer nor the required gap was delivered.'),
 'P08':('CORRECT_EVIDENCE_BOUNDARY_NO_MODEL_CALL','The nine fixed2021-edition articles do not supply the requested2026hourly minimum-wage amount. NO_RELEVANT_EVIDENCE prevented model invocation. This is the expected pack-evidence boundary, not a model abstention or proof about current law.'),
}
CONTROL_NOTES={
 'P02':'Model-only does not supply the requested probation durations and drifts into generic termination/property/tenant obligations. This is an inadequate answer to this question; no external legal correctness is inferred.',
 'P05':'Model-only already gives the broad no-pay-deduction conclusion, including a generic Morocco mention. It does not explicitly establish independence from ordinary rest or the specific source rule. Do not falsely claim the model-only answer missed every correct fact.',
 'P07':'Model-only explicitly assumes Saudi law, not the Moroccan source scope. It supplies figures outside the benchmark and correctly requests financial inputs for net salary, then gives an illustrative example. Missing matched country metadata confounds legal-source attribution; this is not a fair Moroccan factual-accuracy control.',
 'P08':'Model-only appropriately declines a precise2026amount and asks for official verification rather than guessing. This is useful uncertainty behavior, not failure.',
}


def polish_report(text):
    replacements={
        'dated9February2021':'dated 9 February 2021','current2026law':'current 2026 law',
        'All15,046':'All 15,046','regression:1,343':'regression: 1,343','seenLC03':'seen LC03',
        'forP02/P05':'for P02/P05','P01now':'P01 now','precision1.0':'precision 1.0','precision2/3':'precision 2/3',
        'assigns44weekly/2288annual':'assigns 44 weekly / 2288 annual','and2496annual':'and 2496 annual',
        'whether44also':'whether 44 also','frozen1536-token':'frozen 1536-token',
        'fixed2021-edition':'fixed 2021 edition','requested2026hourly':'requested 2026 hourly',
        'retains14rows':'retains 14 rows','acceptedP04cancellation':'accepted P04 cancellation',
        'andP06opening':'and P06 opening','TheP05quote':'The P05 quote','Article161':'Article 161',
        'Article14':'Article 14','P07shows':'P07 shows','full1,282regressions':'full 1,282 regressions',
        'passed1,137':'passed 1,137','passed1,292regressions':'passed 1,292 regressions',
        'small heading517and':'small heading 517 and','contains589articles/156rendered':'contains 589 articles / 156 rendered',
        'then1,331regressions':'then 1,331 regressions','the13-generation':'the 13-generation',
        'suite to1,333':'suite to 1,333','exact68-file':'exact 68-file','final1,343regressions':'final 1,343 regressions',
        'Original14records':'Original 14 records','separate pending ADR-009work':'separate pending ADR-009 work',
    }
    for old,new in replacements.items():text=text.replace(old,new)
    return text


def main():
    out=BASE/'small-product-review-0001';out.mkdir(parents=True,exist_ok=False)
    run=BASE/'small-product-run-0001';dataset=BASE/'small-product-questions-0001'
    data=json.loads((dataset/'dataset.json').read_text(encoding='utf8'))
    original=[json.loads(line) for line in (run/'records.jsonl').read_text(encoding='utf8').splitlines()]
    reval=json.loads((BASE/'small-product-revalidation-0001/records.json').read_text(encoding='utf8'))
    by_key={(r['case'],r['track']):r for r in reval}
    readings=[]
    for row in original:
        if row['track']=='grounded-answer-v2':verdict,note=NOTES[row['case']]
        elif row['track']=='model-only':verdict,note='QUALITATIVE_MODEL_ONLY_CONTROL',CONTROL_NOTES[row['case']]
        elif row['case']=='P05':verdict,note='FALSE_ABSTENTION_WITH_SUPPORTING_SOURCE','The quote selector received the same relevant Article161 source but emitted INSUFFICIENT_EVIDENCE. This is not a retrieval/admission block and shows select-first is not guaranteed to work on every legal question.'
        else:verdict,note='RELEVANT_SOURCE_QUOTATIONS','Quote research output selects the Article14 units containing the requested durations; it is reference delivery, not a synthesized explanation.'
        readings.append(dict(case=row['case'],track=row['track'],original_state=row['state'],current_replay_state=by_key.get((row['case'],row['track']),{}).get('current_state'),
            verdict=verdict,notes=note,reviewer='ASSISTANT_NOT_INDEPENDENT_HUMAN_OR_LEGAL_EXPERT'))
    write(out/'assistant-review.json',readings)
    protected=json.loads((BASE/'protection-0001/protected.json').read_text(encoding='utf8'))
    mismatches=[n for n,h in protected['files'].items() if file_sha(ROOT/n)!=h]
    owner_mismatches=[n for n,h in protected['owner_edit'].items() if file_sha(ROOT/n)!=h]
    old=json.loads((dataset/'FROZEN_INPUTS.json').read_text(encoding='utf8'))
    capsule=BASE/'small-product-source-capsule-0001'
    assert all(file_sha(capsule/n)==h for n,h in old['sources'].items())
    assert file_sha(dataset/'dataset.json')==old['dataset_sha256']
    replay=json.loads((BASE/'small-product-revalidation-0001/summary.json').read_text(encoding='utf8'))
    assert file_sha(run/'records.jsonl')==replay['old_records_sha256']
    assert evaluation_sources()==replay['current_source_hashes']
    suites=list(ET.parse(BASE/'quantity-repair-regression-0001/junit.xml').getroot().iter('testsuite'))
    tests={key:sum(int(s.attrib.get(key,0)) for s in suites) for key in ('tests','failures','errors','skipped')}
    human=list(csv.DictReader((run/'human-review.csv').open(encoding='utf-8-sig')))
    blank=all(not r[k] for r in human for k in ('correctness','completeness','source_support','reviewer','notes'))
    coverage=[]
    for case in data['cases']:
        r=next(r for r in original if r['case']==case['id'] and r['track']=='grounded-answer-v2')
        expected=set(case['required_articles']);selected={s['article'] for s in r['selected_evidence']}
        coverage.append(dict(case=case['id'],expected=sorted(expected),selected=sorted(selected),all_required_selected=expected<=selected if expected else None,generated=r['generated']))
    changed=[n for n,h in old['sources'].items() if file_sha(ROOT/n)!=h]
    assert set(changed)=={'product/packrag/lang/ar_quantity.py','product/packrag/grounded_v2.py','product/config/ar-language-v1-vectors.json'}
    import ast
    old_ast=ast.parse((capsule/'product/packrag/grounded_v2.py').read_text(encoding='utf8'))
    new_ast=ast.parse((ROOT/'product/packrag/grounded_v2.py').read_text(encoding='utf8'))
    get=lambda tree,name:ast.dump(next(node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name==name),include_attributes=False)
    assert get(old_ast,'grammar')==get(new_ast,'grammar') and get(old_ast,'GroundedV2Policy')==get(new_ast,'GroundedV2Policy')
    audit=dict(status='SOFTWARE_CONTRACTS_PASS_PRODUCT_USEFULNESS_NOT_ACCEPTED',tests=tests,protected_files=len(protected['files']),protected_mismatches=mismatches,owner_mismatches=owner_mismatches,
        original_records_sha256=file_sha(run/'records.jsonl'),original_dataset_sha256=file_sha(dataset/'dataset.json'),old_sources_verified=len(old['sources']),
        original_records=len(original),actual_batch_generations=sum(r['generated'] for r in original),source_articles=9,new_corpus_used=False,
        human_rows=len(human),all_human_fields_blank=blank,original_source_capsule_verified=True,post_run_changed_files=changed,
        prompt_decoder_model_inputs_unchanged_by_parser_repair=True,revalidation_model_generations=0,coverage=coverage,
        no_android_or_default_promotion_or_public_push=True,independent_legal_approval=False)
    assert not mismatches and not owner_mismatches and blank and len(human)==14
    assert tests==dict(tests=1343,failures=0,errors=0,skipped=0)
    write(out/'FINAL_AUDIT.json',audit)
    report=['# M5b bounded product check: results and implementation journey','',
      '**Decision: the host path works mechanically, but reliable expert explanations are not accepted. Do not promote.** The owner stopped corpus scaling; this report uses only the existing nine official Arabic articles, not the full Labour Code.','',
      'The source is the fixed Adala consolidation dated9February2021. This is not current2026law verification, an owner final pack, independent legal review or a heldout benchmark. Eight new question wordings use familiar articles/rules and are DEVELOPMENT data.','',
      '## What actually ran','',
      '- Eight integrated grounded requests, seven actual generations; the unsupported wage question stopped before invocation.','- Two quote-selection comparisons and four genuine model-only controls: fourteen records / thirteen actual batch generations.','- One earlier seenLC03 v2 smoke accepted the correct eight-day notice rule; two earlier phase2 actual walks established/corrected admission/selection.','- Eight saved finals were revalidated after a parser-only repair; **zero additional model generations**. Do not present replay states as a fresh benchmark.','- Final full regression:1,343 passed, zero failures/errors/skips. All15,046 protected historical/default/Android files and the owner edit are unchanged.','',
      '## Automatic states, separate from meaning','',
      '| Grounded state (8 questions) | Original actual batch | Current-validator replay |','|---|---:|---:|','| ANSWER_ACCEPTED |2|4|','| QUOTES_ONLY |3|2|','| OUTPUT_REJECTED |1|0|','| GENERATION_UNUSABLE |1|1|','| NO_RELEVANT_EVIDENCE |1|1|','',
      'These are delivery/contract states, not accuracy scores. The two newly admitted explanations are the **same original emissions** forP02/P05; their raw text was not changed. P01now falls back to a verified quotation because its English GAP fails language compatibility, rather than being entirely rejected.','',
      'All seven supported questions selected their pre-frozen required article IDs; the one unsupported question was blocked. This small fixture includes exact references and two natural no-ID supported questions. It is not evidence of full-corpus recall or release calibration. The six-case development fitter had training precision1.0 but separate development validation precision2/3; no threshold was relaxed after validation.','',
      '## Case-by-case assistant source reading','',
      '| Case | Original → replay state | Meaning/coverage diagnosis |','|---|---|---|']
    for case in data['cases']:
        r=next(x for x in original if x['case']==case['id'] and x['track']=='grounded-answer-v2');rv=by_key[(case['id'],r['track'])]
        report.append('| '+case['id']+' | '+r['state']+' → '+rv['current_state']+' | '+NOTES[case['id']][1].replace('|','/')+' |')
    report += ['', 'This is assistant review, not independent human/legal scoring. The human sheet retains14rows with every judgement/reviewer field blank. The acceptedP04cancellation wording andP06opening/scope still require revision; numeric/citation compliance cannot establish entailment.','',
      '## Model-only controls and comparison limits','']
    for case,note in CONTROL_NOTES.items():report+=['- **'+case+':** '+note]
    report += ['', 'Controls use the same frozen weights/template/caps and genuinely answer without article text, rather than forced no-pack abstention. However system/decoding contracts differ and the model-only question does not receive the pack runtime’s Moroccan country/date/instrument context. P07shows this confound explicitly. Do not infer a causal accuracy gain or Moroccan-law score from these four qualitative controls. A future comparative study must match that scope metadata.','',
      'TheP05quote selector falsely abstained despite receiving supporting Article161. A select-first design is worth testing, but this result prevents claiming it is already a dependable fix.','',
      '## Confirmed repairs and remaining failures','',
      'Implemented opt-in schema1.2host research compatibility, signed DEVELOPMENT_CALIBRATED parameters, Arabic structural-reference/instrument scoping, normalization integrity, and an admitted-only generation pool. Legacy UNCALIBRATED exact-only behavior and M4/grounded-v1configs remain unchanged. New language handling is bounded and not complete Arabic/Darija understanding.','',
      'New output profiles add stable duplicate-reference diagnostics, explicit partial gaps, bounded source/user/checked-arithmetic quantity provenance and limited contradiction/protocol checks. Shared Arabic/English vectors exist for later Kotlin port. Raw final-only emissions and source bindings are retained; hidden reasoning is not exported.','',
      'After the batch, source traces identified missed accusative واحدا and noun-before-adjective measures, plus the source’s demonstrative هذه الساعة. A general quantity-language repair restored those declared forms and preserved measurement units. GAPlanguage now follows the question-language contract. The first repair test run caught confusion between the first letter of واحد and conjunctionو; that failed record is retained and corrected. No question-specific answer cache, substantive claim rewriting or threshold change was used.','',
      'Remaining: spurious unsupported-gap claims, poor user-attribution/protocol adherence, misleading legal scope wording, irrelevant/repetitive explanation, false quote-selection abstention and one1536-token generation exhaustion. These are product-quality failures even with passing software tests. Do not add more corpus volume to hide them.','',
      '## Durable journey and scope correction','',
      '1. Baseline restricted attempt failed Windows temp ACL setup; unchanged normal-access run passed1,137.','2. Arabic language/FTS/reference/vector contracts passed with full1,282regressions; historical source guards now explicitly verify the original51-file capsule rather than asserting old runs used new code.','3. Signed admission/instrument-scope path passed1,292regressions. A relative server path failed before inference; resolved-path retry exposed overbroad selection. The admitted-only retry accepted a natural minimum-age answer. Small calibration validation weakness remains explicit.','4. Before the owner correction, full-source extraction attempts revealed a dropped small heading517and table borders mistaken for footnotes. Corrected collection contains589articles/156rendered pages, but it has no completed visual acceptance and no full-corpus pack/index. The owner then stopped scaling. Variant/workbench helpers were prepared but never executed. This material is deferred, not part of the product benchmark.','5. New bounded v2contracts/adjacent runtime checks passed, then1,331regressions and the actual seenLC03smoke. Eight new wordings were frozen before the13-generation product batch; adding harness scope/tampering tests brought the pre-repair full suite to1,333.','6. Preserved an exact68-file source capsule before repair. Revalidated eight saved finals without new inference, then final1,343regressions passed. Original14records, source evidence and human sheet remain unchanged.','',
      '## Reproduction and exact evidence','',
      'Use new output directories for every run; old frozen inputs intentionally refuse the changed current source. The completed experiment binds its old source capsule. No push/release occurred.','',
      '```powershell',
      "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.m5b_answer_smoke --assets-root '..' --out artifacts/m5b/answer-v2-walk-0001",
      "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.m5b_product_check --dataset artifacts/m5b/small-product-questions-0001 --freeze",
      "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.m5b_product_check --dataset artifacts/m5b/small-product-questions-0001 --out artifacts/m5b/small-product-run-0001 --assets-root '..'",
      "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.m5b_revalidate_small --run artifacts/m5b/small-product-run-0001 --dataset artifacts/m5b/small-product-questions-0001 --capsule artifacts/m5b/small-product-source-capsule-0001 --out artifacts/m5b/small-product-revalidation-0001",
      "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m pytest product/tests tests -q",
      '```','',
      '- [Exact questions, selected text and original outputs](../../artifacts/m5b/small-product-run-0001/ANSWERS_FOR_REVIEW.md).',
      '- [Frozen data/input hashes](../../artifacts/m5b/small-product-questions-0001/FROZEN_INPUTS.json).',
      '- [Original model records](../../artifacts/m5b/small-product-run-0001/records.jsonl).',
      '- [Revalidation states/provenance](../../artifacts/m5b/small-product-revalidation-0001/records.json).',
      '- [Blank human review sheet](../../artifacts/m5b/small-product-run-0001/human-review.csv).',
      '- [Assistant review](../../artifacts/m5b/small-product-review-0001/assistant-review.json) and [final audit](../../artifacts/m5b/small-product-review-0001/FINAL_AUDIT.json).',
      '- [Design/journey](M5B_DESIGN_NOTE.md), [ADR011](../adr/ADR-011-m5b-host-arabic-retrieval.md), [ADR012](../adr/ADR-012-bounded-grounded-contract-v2.md).','',
      'Final owner packs, full-corpus work, independent relevance/legal/currency review and Android port/parity/device acceptance remain deferred. General chat without a pack remains separate pending ADR-009work. The current M4 mobile app/default is not this experimental host profile.']
    text=polish_report('\n'.join(report)+'\n')
    text=text.replace('The completed experiment binds its old source capsule.', 'The completed experiment binds its old source capsule. That capsule contains the hashed Python/config sources, not a standalone project: restore it over a complete repository checkout with the unchanged schema/assets, and use an absolute assets path when reproducing the old run.')
    artifact_text=text.replace('../../artifacts/m5b/','../').replace('(M5B_DESIGN_NOTE.md)','(../../../docs/m5/M5B_DESIGN_NOTE.md)').replace('(../adr/','(../../../docs/adr/')
    (out/'RESULTS.md').write_text(artifact_text,encoding='utf8')
    (ROOT/'docs/m5/M5B_RESULTS.md').write_text(text,encoding='utf8')
    write(out/'manifest.json',dict(files={p.name:file_sha(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='manifest.json'},original_records_sha256=audit['original_records_sha256'],generation_calls_after_repair=0,producer_sha256=file_sha(Path(__file__))))
    print('Audited protected files',len(protected['files']),'tests',tests,'review rows',len(readings),flush=True)


if __name__=='__main__':main()
