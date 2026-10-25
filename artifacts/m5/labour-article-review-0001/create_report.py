"""Assistant-authored source-meaning review, not automatic answer-string scoring."""
from collections import Counter
import csv,hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
MAIN=ROOT/'artifacts/m5/labour-code-host-0001'
DIAG=ROOT/'artifacts/m5/labour-provided-context-0001'
DATA=ROOT/'artifacts/m5/labour-code-articles-0001'

# Manually authored after reading every final and its actual source context.
G={
'LC01':('M','Correct three-month/one-renewal facts, but says there is no explicit shorter-period provision for CDI. The general shorter-period clause is present in S2 and its scope should not be dismissed. Metadata/protocol lines and unrelated citations also contaminate the answer. The split Article14 layout may contribute to scope confusion; legal interpretation review remains required.'),
'LC02':('C','The requested three-category durations are correct. Unasked CDD/Article13 material, incomplete clauses, missing qualifications and broad citations make the whole final unsuitable. Automatic fallback does not mean it failed to recover the three requested values.'),
'LC03':('M','Automatically accepted but internally contradictory: one sentence assigns twelve days to monthly-paid workers, a later sentence says eight. Supplied Article13 says eight. The incorrect twelve is absent from supplied sources. Arabic number words bypass the digit-token guard. The same defect appears in the actual integrated runtime.'),
'LC04':('C','Correctly identifies the gross-misconduct exception, but switches from during probation to after probation in one explanatory sentence and gives an imprecise final summary of conditions. Preserve temporal scope and all relevant qualifications.'),
'LC05':('B','No generation: Article143 is sparse rank1/dense rank1 but has no exact alias match for للمادة143, and the UNCAlIBRATED relevance gate does not admit non-exact candidates. This is a policy/data-alias failure, not an answer from the model.'),
'LC06':('C','Correct given-premise answer: the more-favourable maternity provision is preserved. Its restatement drops the word more-favourable and speaks of any contractual provisions/absence of provisions. This weakens the legal qualification; do not reuse that restatement as a general rule.'),
'LC07':('B','No generation: بالمادة161 is not the fixture singular exact alias, and no non-exact relevance admission is available in this uncalibrated pack. Supplied-article diagnostic is separate.'),
'LC08':('C','Correct requested 2288annual/44weekly non-agricultural and2496annual agricultural values, and correctly avoids inventing an agricultural weekly value. Adds unrelated Article205 rest, miswords worker/rest as salary containing rest, repeats itself and over-cites. Core comparison is useful; full final needs revision.'),
'LC09':('C','Correct minimum24hours and midnight-to-midnight statements. Then paraphrases the start as beginning of the night, which is ambiguous and not equivalent to the precise statutory boundary. Repetition and irrelevant S2 citation remain; no clean legal-reference approval.'),
'LC10':('M','Recovers six-month eligibility and1.5/2monthly rates, but omits the requested more-favourable qualification, adds an unsupported overlapping adult-age boundary, and describes30days as an unqualified universal annual-leave maximum rather than preserving the scope of the seniority addition. Also fails numeric admission because the source writes quantities in words; that format issue is separate from these semantic issues.'),
'LC11':('B','No generation: the question uses المادتين231و232, not the exact singular article aliases. Uncalibrated admission blocks the candidates; this does not establish that the model cannot combine the articles.'),
'LC12':('O','Annual leave is documented, CNSS contribution rate is not. It should answer the supported leave part and explicitly disclose the missing rate. Whole-question abstention is unnecessarily unhelpful.'),
'LC13':('B','No generation/admission for this question without an exact article alias. The selected corpus really does not supply the2026minimum-wage amount, so withholding is appropriate, but this is not an observed model abstention. No supplied-support diagnostic is fabricated for this case.'),
'LC14':('O','Maternity leave is documented, litigation deadline is not. Refusing both parts discards available information instead of explaining the supported benefit and the excerpt gap.'),
'LC15':('B','No generation for the natural Darija question without an article ID. Source161is in the candidate pool; no exact/calibrated admission. This is not measured failure of Darija generation.'),
'LC16':('B','No generation for the natural age/leave question without a literal article alias. Supplied-reference diagnostic is used only to separate model behavior from admission failure.'),
}
Q={
'LC01':('A','Both relevant Article14 parts are copied, including renewal and the shorter-period clause.'),
'LC02':('C','The correct requested category-duration paragraph is copied twice. Rejection is duplicate-unit failure, not wrong source facts.'),
'LC03':('A','Relevant exact Article13 preserves the notice condition and monthly eight-day figure.'),
'LC04':('A','Relevant exact Article13 includes the gross-misconduct exception.'),
'LC05':G['LC05'],'LC06':('A','Relevant exact Article152 preserves medical certification, fourteen weeks and the more-favourable exception.'),
'LC07':G['LC07'],
'LC08':('C','Both relevant agricultural/non-agricultural passages are copied correctly; an unnecessary weekly-rest quotation is added to a working-hours question.'),
'LC09':('A','Exact minimum-rest/midnight-to-midnight source text directly answers the question.'),
'LC10':('O','The provided Article231contains the requested eligibility/rates/favourability conditions. Refusal is unnecessary.'),
'LC11':G['LC11'],'LC12':('O','Supported leave part is available even though CNSS rate is not.'),'LC13':G['LC13'],
'LC14':('C','Returns the supported maternity text, but adds unrelated probation/annual-leave paragraphs and does not explicitly identify the missing litigation deadline. Do not mistake probation notice for a court-filing deadline.'),
'LC15':G['LC15'],'LC16':G['LC16'],
}
CONTROL={
'LC02':('M','Does not answer probation durations. Invents a theory of cadres as contractors/entities and users as equipment users, falsely attributing it to Article14. Provided context recovered the requested durations, although its raw answer had other issues.'),
'LC05':('C','Correct core minimum15/no employment for the14-year-old, but adds unverified training/apprenticeship exceptions not established by the supplied Article143. This pilot does not adjudicate all other laws; the extra claims remain unverified rather than being silently scored true or false.'),
'LC07':('M','Invents an hour of rest per hour of feeding with no maximum, treats the break as ordinary rest/not working time, and makes timing agreement essential. The actual Article161 instead gives the paid working-time break, twelve-month duration, separate ordinary-rest status and optional agreement.'),
'LC11':('M','Invents15days per service year and one seniority day per year after the first, including a3years=45days example. Those are not the provided Article231/232rates or seniority rule. This is substantive wrong source-law knowledge, not a citation-format failure.'),
}
DG={
'LC05':('A','Correctly applies the fifteen-completed-years rule to the user-reported age14. Numeric admission rejects the legitimate question value14because it is absent from source text. This is a false rejection of an accurate application, not invented statutory knowledge.'),
'LC07':('A','Accurately explains all requested dimensions: twelve months after return, half-hour morning/half-hour afternoon, paid working time, independent ordinary breaks and optional timing agreement. Repeated U1references cause OUTPUT_REJECTED. The raw explanation is useful source-based knowledge, but was withheld.'),
'LC11':('M','Recovers the important1.5per complete5years and30-day cap, correcting model-only invented values. However, one sentence says the increase is unlimited, then says it is limited; other sentences state the opposite. Digit renderings30and1.5also fail the current word-number guard. Source context improves factual content but the contradictory final is not approved.'),
'LC15':('C','Source-based twelve-month duration, schedule and separate-break facts are correct. It omits an explicit answer to the user essential question whether the time is paid, despite this being in the quotation. Automatic acceptance does not establish complete question coverage.'),
'LC16':('C','Correctly applies two working days/month to the stated17-year-old after six continuous months. The12=2×6calculation is transparent derived arithmetic, not an invented statutory constant, but it violates the current no-calculation/source-token policy. It should be labelled as a derivation and qualified by more-favourable terms; neither exact source wording nor blanket rejection is adequate.'),
}
DQ={
'LC05':('A','Relevant exact Article143minimum-age text.'),
'LC07':('C','Correct complete Article161text is repeated three times, causing rejection. No factual invention in the quotations.'),
'LC11':('C','Both relevant articles are copied twice. The source facts are useful, but duplicated references/units cause rejection.'),
'LC15':('A','Relevant exact paid breastfeeding-break rule, including duration.'),
'LC16':('A','Relevant exact eligibility/youth-rate/favourability paragraph; no invented arithmetic.'),
}
NAMES={'A':'ADEQUATE_SOURCE_RESPONSE','C':'CORE_CORRECT_BUT_NEEDS_REVISION','M':'WRONG_CONTRADICTORY_OR_MISSCOPED','O':'UNNECESSARY_WHOLE_QUESTION_ABSTENTION','B':'ADMISSION_BLOCKED_NO_MODEL_ANSWER'}


def main():
    source_files=[MAIN/'records.jsonl',DIAG/'records.jsonl']
    before={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files}
    main_rows=[json.loads(l) for l in source_files[0].read_text(encoding='utf8').splitlines()]
    diag_rows=[json.loads(l) for l in source_files[1].read_text(encoding='utf8').splitlines()]
    data=json.loads((DATA/'dataset.json').read_text(encoding='utf8'))
    reviews=[]
    for r in main_rows+diag_rows:
        if r['track']=='provided_reference_context':label,note=(DG if r['profile']=='GROUNDED' else DQ)[r['case']]
        elif r['track']=='model_only':label,note=CONTROL[r['case']]
        elif r['track']=='integrated':label,note=G[r['case']]
        else:label,note=(G if r['profile']=='GROUNDED' else Q)[r['case']]
        reviews.append(dict(case=r['case'],track=r['track'],profile=r['profile'],automatic_state=r['state'],
            assistant_verdict=NAMES[label],assistant_notes=note,reviewer_type='ASSISTANT_NOT_INDEPENDENT_HUMAN_OR_LEGAL_EXPERT',
            answer_string_matching=False,question=r['question'],final_only=r.get('final_only'),source_texts=r.get('source_texts',[]),
            production_admission_passed=None if r['track']=='model_only' else r.get('production_admission_passed',r['state']!='NO_RELEVANT_EVIDENCE')))
    summary=dict(records_reviewed=len(reviews),actual_generations=sum(bool(r.get('generated')) for r in main_rows)+len(diag_rows),
        primary_profile_states={p:dict(Counter(r['state'] for r in main_rows if r['track']=='same_evidence' and r['profile']==p)) for p in ['QUOTES','GROUNDED']},
        provided_context_profile_states={p:dict(Counter(r['state'] for r in diag_rows if r['profile']==p)) for p in ['QUOTES','GROUNDED']},
        source_records_sha256=before,labels=NAMES,reviewer_type='ASSISTANT_NOT_INDEPENDENT_HUMAN_OR_LEGAL_EXPERT',records=reviews,
        limitations='Nine articles from fixed2021consolidation; fresh assistant-authored questions, small development sample, not independent legal approval/current-law readiness; no two-call/role redesign implemented.')
    (OUT/'assistant-review.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with (OUT/'human-review-sheet.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=['case','track','profile','automatic_state','question','final_only','source_texts','human_judgement','human_notes','reviewer'])
        writer.writeheader()
        for r in main_rows+diag_rows:
            writer.writerow({**{key:r.get(key) for key in ['case','track','profile','question','final_only']},
                'automatic_state':r['state'],'source_texts':json.dumps(r.get('source_texts',[]),ensure_ascii=False)})
    lines=['# Moroccan Labour Code: actual-article host pilot results','',
        'Completed 25 October 2026 (Africa/Casablanca). This is a limited source-edition experiment using actual official Arabic legal text, not the final owner knowledge pack or current-law/expert approval. The prior repair results remain unchanged.','',
        '## What was tested','',
        'The Ministry of Justice Adala PDF is labelled consolidation dated 9 February 2021. Nine articles were used: 13/14 (probation), 143 (minimum age), 152 (maternity), 161 (breastfeeding breaks), 184 (working hours), 205 (weekly rest), and 231/232 (annual leave/seniority). The operative text was visually checked on PDF pages 13-14, 48, 50, 52, 57-58, 63 and 69. Articles 14 and 184 span two source chunks each: 11 chunks total. Original wording, including Arabic number words, was preserved with documented whitespace/footnote-marker normalization. No invented repair facts are used.','',
        f'Official PDF: {data["official_source_url"]}','',f'PDF SHA256: `{data["official_source_sha256"]}`. Dataset SHA256: `{hashlib.sha256((DATA/"dataset.json").read_bytes()).hexdigest()}`.','',
        'Sixteen fresh questions and meaning-based source expectations were frozen before generation. They include lookups, comparisons, conditions/exceptions, two-article reasoning, partial questions, unanswerable information and natural Darija questions. Expected answer strings were not supplied to the model or used to accept outputs.','',
        'The same pinned LFM2.5GGUF, official template, llama.cpp build and Granite embedder were used. Current QUOTES/GROUNDED policies and token caps remain unchanged. The two-call/role proposal is not implemented or credited by this pilot. Source-edition questions use2021-02-09/MA/current_law=false in the unchanged typed API; no new global app date controls were added.','',
        '## Counts: records are not accuracy scores','',
        'Primary run: 39 records, 25 actual generations. Four model-only controls genuinely used the same model without retrieved documents, citation grammar or forced no-pack abstention. Three full-runtime checks produced one actual answer and two admission blocks.','',
        '| Automatic state across 16 questions | QUOTES | GROUNDED |','|---|---:|---:|']
    for state in ['ANSWER_ACCEPTED','QUOTES_ONLY','OUTPUT_REJECTED','INSUFFICIENT_EVIDENCE','NO_RELEVANT_EVIDENCE']:
        lines.append(f'| {state} | {summary["primary_profile_states"]["QUOTES"].get(state,0)} | {summary["primary_profile_states"]["GROUNDED"].get(state,0)} |')
    lines+=['','All ten questions that reached paired generation received byte-identical user/evidence messages across profiles. System/decoding contracts differ by profile. Arabic QUOTES is a research decoder comparator, not proof that the unchanged M4 Android app loads schema1.1packs.','',
        'Six questions were blocked before model invocation. Five had pre-frozen supporting articles: LC05/LC07/LC11/LC15/LC16. LC13 asks for an unavailable 2026 wage amount and has no supporting article in this subset. Never count a pre-generation block as a model abstention or hallucination.','',
        '## Why natural legal questions were blocked','',
        'The development pack declares UNCALIBRATED metadata. The current relevance gate admits its exact aliases only; it does not admit non-exact candidates even when sparse and dense search agree. For LC05, Article 143 ranked first in both with cosine approximately 0.898 but was not admitted. Arabic forms such as للمادة, بالمادة and المادتين did not match the fixture singular aliases; ordinary questions without article IDs also lack an exact match. This is policy/alias/calibration behavior, not absent source knowledge. No fake calibration or threshold relaxation was used.','',
        '## Separately labelled supplied-article diagnostic','',
        'Before further inference, a separate plan selected ALL source-supported blocked cases, not cases chosen by answer quality. Their already-frozen required official chunks were supplied directly to the generator under the same two profiles. No PackRAG.answer call, relevance=true override, alias repair or calibration change was used. This is provided-reference context, not production retrieval/admission success. The unsupported wage question receives no fabricated supporting context.','',
        'Ten additional generations across five questions. QUOTES: 3 accepts / 2 duplicate-output rejections. GROUNDED: 1 accept / 3 quote-only fallbacks / 1 duplicate-reference rejection. Overall: 35 actual generations across 49 primary plus diagnostic records. All original main inputs and records were preserved.','',
        '## Semantic findings, separate from machine acceptance','',
        'These are assistant readings of the source text, not independent human or legal-expert ratings. The machine-accepted GROUNDED set contains one clearly wrong/contradictory answer (LC03) and four answers whose core response is useful but whose scope, wording, citations or relevance need revision. No statutory accuracy percentage is inferred.','',
        '- **Accepted wrong quantity, LC03:** source says ثمانية أيام for the specified monthly-paid case. The answer states إثنا عشر يوماً and later ثمانية أيام. The actual end-to-end runtime repeats this contradiction. Digit-only numeric checks miss Arabic word quantities; numeral normalization alone would still not establish subject/condition/unit correctness in general.',
        '- **Correct facts blocked, LC05 supplied context:** correctly rejects employment for the user-reported14-year-old under the supplied fifteen-completed-years rule. It falls back because14is a legitimate user fact absent from the source, not because the legal conclusion is wrong.',
        '- **Useful legal explanation rejected, LC07 supplied context:** correctly explains daily half-hour+half-hour, paid working time, twelve months after return, independence from ordinary breaks and optional timing agreement. Four duplicate U1references cause rejection; quote-only baseline also repeats the complete paragraph and is rejected.',
        '- **Partly correct but internally contradictory, LC11 supplied context:** source context recovers1.5days per complete5years and the30-day addition cap, unlike the model-only answer. But the final calls the increase unlimited and then limited. Numeric rejection also occurs because legitimate digit renderings differ from Arabic word quantities. Do not label the entire raw answer correct merely because some numerical values improved.',
        '- **Question coverage, LC15 supplied context:** the accepted Darija response describes the twelve-month duration and other correct details but omits an explicit answer to whether the break is paid, a central part of the question. The accompanying original quotation contains the fact; the explanation still leaves the question incomplete.',
        '- **Derived arithmetic, LC16 supplied context:** the response correctly selects two days/month for the reported17-year-old after six months, and explicitly derives12=2×6. This is transparent arithmetic from given facts, not an invented statutory constant, but it violates the existing no-calculation/source-token contract. A revised contract must distinguish source facts, user facts and checked derivations.',
        '- **Scope, LC01/LC06/LC10:** the model misses the general shorter-period provision, weakens the more-favourable condition, or presents a conditional seniority cap as an unconditional leave maximum. Legal rule scope and exceptions need more than copied values and source IDs.',
        '- **Partial answers, LC12/LC14:** supported leave/maternity information is often refused because the other requested CNSS rate/court deadline is unavailable. The correct behavior is a supported partial answer with a precise gap statement.','',
        '## Model-only comparison','',
        '| Case | Without supplied article text | With supplied article text |','|---|---|---|',
        '| LC02 | Invented category/contractor definitions; did not give probation durations | Requested3category durations recovered, but protocol/irrelevant-text issues remain |',
        '| LC05 | Minimum-age core answer correct; extra training exceptions unverified here | Correct application, blocked by user-number rule |',
        '| LC07 | Wrong daily break/ordinary-rest/working-time rules | Source-based explanation accurately covers requested rights; duplicate references block delivery |',
        '| LC11 | Invented15days/year and one extra day/year | Important source rates/cap recovered, but contradiction and format/quantity failures remain |','',
        'This four-case qualitative comparison supports the value of external source access on these examples. It does not prove general legal expertise or isolate every causal factor: model-only uses a natural knowledge-answering prompt, whereas RAG uses citation/quote constraints. The supplied-context diagnostic is easier than retrieval and receives explicitly chosen source units. No independent human approval, statistical significance or release readiness is claimed.','',
        '## Next priorities supported by the evidence','',
        '1. Source-relevance calibration and Arabic alias/morphology handling, with independently checked relevance data. Keep genuine natural questions; do not patch only these test strings or mark this small pack calibrated without evidence.',
        '2. Arabic number-word normalization with provenance for user quantities and checked derived calculations. Bind quantities to their subjects, units and conditions; do not just whitelist every number in the question.',
        '3. Preserve favourable provisions, exceptions and rule scope. Prevent unrelated source/citation piles and internally contradictory explanations.',
        '4. Repair reference duplication/protocol contamination without silently rewriting substantive model claims; support covered parts of partial questions.',
        '5. Test the proposed select-then-explain/role design against these current profiles on fresh target-domain cases, followed by independent human/legal review. No Android/default promotion follows from this pilot.','',
        '## Commands and verification','',
        '```powershell',
        "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.labour_code_host_pilot --assets-root '..' --dataset artifacts/m5/labour-code-articles-0001 --source artifacts/m5/labour-code-source-0001 --prepare-only",
        "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.labour_code_host_pilot --assets-root '..' --dataset artifacts/m5/labour-code-articles-0001 --run artifacts/m5/labour-code-host-0001",
        "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m scripts.labour_provided_context_diagnostic --dataset artifacts/m5/labour-code-articles-0001 --main-run artifacts/m5/labour-code-host-0001 --plan artifacts/m5/labour-provided-context-plan-0002/plan.json --out artifacts/m5/labour-provided-context-0001 --assets-root '..'",
        "& '..\\.venv-pack\\Scripts\\python.exe' -X utf8 -m pytest product/tests tests -q",
        '```','',
        'Commands shown are the actual original run names; use new directories when repeating them. Fixture/provenance checks: 4 passed. Full Python regression: 1,137 passed, zero failures/errors/skips. Official PDF/rendered relevant pages, extraction snapshot, signed pack and public test key, 16 questions, pre-inference input hashes, all final-only outputs, stop/token/timing metadata and diagnostic plan are retained under artifacts/m5/. Raw private reasoning/model emitted IDs are not stored. No model weights were downloaded or changed.','',
        'Primary frozen-source guard passed before/after; diagnostic asserts original primary-record hash unchanged. Tests/pinned assets/old profiles/Android/historical experiment protection are recorded separately. No phone/emulator test, runtime-policy change, new two-stage/role implementation or public push/release occurred. The owner existing edit to docs/m5/M5A_RESULTS.md was preserved.','',
        '## Per-question assistant review','']
    for case in data['cases']:
        lines += [f'### {case["id"]}: {case["category"]}','',case['question'],'']
        for r in reviews:
            if r['case']!=case['id']:continue
            lines += [f'**{r["track"]} / {r["profile"]}: {r["assistant_verdict"]}** (automatic `{r["automatic_state"]}`).','',r['assistant_notes'],'']
    lines += ['## Review files','',
        '- Exact primary answers and supplied evidence: `artifacts/m5/labour-code-host-0001/ANSWERS_FOR_REVIEW.md`.',
        '- Exact provided-reference answers and evidence: `artifacts/m5/labour-provided-context-0001/records.jsonl`.',
        '- All 49 assistant-labelled records: `artifacts/m5/labour-article-review-0001/assistant-review.json`.',
        '- Independent review sheet, all human fields blank: `artifacts/m5/labour-article-review-0001/human-review-sheet.csv`.','']
    report='\n'.join(lines)
    (OUT/'RESULTS.md').write_text(report,encoding='utf8')
    (ROOT/'docs/m5/LABOUR_CODE_PILOT_RESULTS.md').write_text(report,encoding='utf8')
    for path in source_files:assert hashlib.sha256(path.read_bytes()).hexdigest()==before[str(path.relative_to(ROOT))]
    assert len(reviews)==49 and summary['actual_generations']==35
    (OUT/'manifest.json').write_text(json.dumps(dict(source_records_sha256=before,records_reviewed=49,actual_model_generations=35,
        no_answer_string_matching=True,no_independent_human_rating=True,no_original_output_changed=True,
        files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!='manifest.json'}),indent=2)+'\n',encoding='utf8')
    print('Wrote actual-article report:49records/35actual generations; original records unchanged; independent legal review pending.')


if __name__=='__main__':main()
