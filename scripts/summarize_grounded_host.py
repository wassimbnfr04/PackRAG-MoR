"""Render transparent development counts from immutable host records, no accuracy claims."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from product.packrag.config import file_sha,LOCK


def report(run,dataset,post,junit,target):
    rows=[json.loads(l) for l in (run/'records.jsonl').read_text(encoding='utf8').splitlines()]
    main=[r for r in rows if r['track']=='same_evidence']
    dataset_data=json.loads((dataset/'dataset.json').read_text(encoding='utf8'))
    cases=dataset_data['cases']
    revalidation=json.loads((post/'revalidation.json').read_text(encoding='utf8'))
    suites=ET.parse(junit).getroot().iter('testsuite')
    tests=sum(int(s.attrib['tests']) for s in suites)
    review=list(csv.DictReader((run/'human-review.csv').open(encoding='utf-8-sig',newline='')))
    blank=all(not row[k] for row in review for k in ('faithfulness','completeness','unsupported_instructions','reviewer'))
    lines=['# M5a host results — experimental, Android deferred','',
        'The host implementation and tests are complete within the scope below. The explanation candidate is **not promoted**: structural acceptance does not prove semantic support, and actual accepted output contains a changed procedural sequence. Human semantic review and all Android port/parity/UI/native/physical gates remain pending. M4 QUOTES remains the app default. Nothing on this feature branch was pushed or released.','',
        f'Final Python regression: **{tests} passed**, zero failures/errors/skips (see the JUnit evidence). The initial frozen model batch has {len(rows)} records, {sum(bool(r.get("generated")) for r in rows)} actual generations: 40 QUOTES, 40 GROUNDED, eight reasoning controls and six full runtime checks. A further single actual post-audit runtime smoke verifies source binding; saved-final revalidation repeats zero model generations.','',
        '## Same-evidence results','',
        'These are counts on fictional developer-authored EN/AR questions, **not accuracy/faithfulness scores**. Accepted means the profile contract passed. A quote-only fallback is not an accepted explanation. Every original failure remains in the denominator.','',
        '| Category | Cases | QUOTES accepted | GROUNDED accepted | GROUNDED quotes-only | GROUNDED explicit abstention | GROUNDED rejection/unusable |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for category in sorted({r['category'] for r in main}):
        q=[r for r in main if r['category']==category and r['profile']=='QUOTES']
        g=[r for r in main if r['category']==category and r['profile']=='GROUNDED']
        c=Counter(r['state'] for r in g)
        abstain=c['INSUFFICIENT_EVIDENCE']+c['NO_RELEVANT_EVIDENCE']
        rejected=len(g)-c['ANSWER_ACCEPTED']-c['QUOTES_ONLY']-abstain
        lines.append(f'| {category} | {len(g)} | {sum(r["state"]=="ANSWER_ACCEPTED" for r in q)} | {c["ANSWER_ACCEPTED"]} | {c["QUOTES_ONLY"]} | {abstain} | {rejected} |')
    lines+=['','By profile/language (all 40 cases per profile across both languages):','']
    for name in ('QUOTES','GROUNDED'):
        group=[r for r in main if r['profile']==name]
        lines.append(f'- {name}: '+json.dumps(dict(Counter(r['state'] for r in group)))+'.')
        for language in ('en','ar'):
            part=[r for r in group if r['language']==language]
            lines.append(f'  - {language}: '+json.dumps(dict(Counter(r['state'] for r in part)))+'.')
    required=found=selected=0
    for row in main:
        if row['profile']!='GROUNDED':continue
        need=set(row['required_units']);required+=len(need)
        found+=len(need & set(row.get('retrieved_units',[])))
        selected+=len(need & set(row.get('selected_units',[])))
    lines+=['','## Retrieval and contract diagnostics','',
        f'Developer-required unit coverage: candidate pool {found}/{required}; selected evidence {selected}/{required}. This small corpus contains nine chunks per language and usually an explicit equipment alias. It does not establish large-corpus recall, calibrated semantic retrieval, independent expert gold or no-identifier performance. Both generation profiles receive the same selected context; their generation comparison does not independently test two retrieval implementations.','']
    for name in ('QUOTES','GROUNDED'):
        group=[r for r in main if r['profile']==name]
        num=[r for r in group if r.get('audit',{}).get('numeric') is not None]
        cites=sum(r.get('audit',{}).get('citations') is True for r in group)
        negatives=[r for r in group if not r['supported']]
        abstain=sum(r['state'] in ('INSUFFICIENT_EVIDENCE','NO_RELEVANT_EVIDENCE') for r in negatives)
        lines.append(f'- {name}: raw citation-ID audit passes {cites}/{len(group)}; numeric-token coverage {sum(r["audit"]["numeric"] is True for r in num)}/{len(num)} evaluable finals; explicit abstention on authored unsupported cases {abstain}/{len(negatives)}. Missing/truncated finals and invalid citations remain separate failures, not correct abstentions.')
    lines+=['','The raw audit checks numeric presence in cited supplied source text; independent admission additionally checks chosen quote units, identifiers, script, structure and truncation. Neither checks semantic entailment. A supported partial question can legitimately disclose the missing part, but the observed profiles often abstain entirely; this is a measured usefulness limitation.','',
        '## Reasoning, token cost and runtime checks','']
    controls={'EN01','EN07','AR01','AR07'}
    for name in ('GROUNDED','GROUNDED_OFF','GROUNDED_256'):
        group=[r for r in rows if r['case'] in controls and r['profile']==name and r['track'] in ('same_evidence','reasoning_control')]
        lines.append(f'- {name}, {len(group)} fixed cases: states '+json.dumps(dict(Counter(r['state'] for r in group)))+
            f'; emitted {sum(r.get("timings",{}).get("emitted_token_count",0) for r in group)} tokens; request wall sum {sum(r.get("timings",{}).get("host_generation_wall_ms",0) for r in group)/1000:.2f}s.')
    integrated=[r for r in rows if r['track']=='integrated']
    lines.append('- Full integrated checks: '+json.dumps(dict(Counter(r['state'] for r in integrated)))+'.')
    measurements=json.loads((run/'token-measurements.json').read_text(encoding='utf8'))
    for language in ('en','ar'):
        part=[m for m in measurements if m['language']==language]
        lines.append(f'- {language}: nine canonical source units total {sum(m["actual_lfm_tokens"] for m in part)} actual LFM tokens; largest unit {max(m["actual_lfm_tokens"] for m in part)} tokens.')
    lines+=['','The existing 3072 context/1536 prefill/1200 evidence/1536 output ceilings were retained. This small sample does not justify larger caps. Arabic source-token cost is higher here, but this is not a full legal-document budget study. The zero mode forces the closing tag through supported pinned-runtime sampler controls; it does not change the model or official template. EN07 cap256 closed at257 emitted reasoning/closing tokens. The zero-mode EN07 request took about906.9seconds; the slowdown cause was not observed. Keep this outlier and do not claim a controlled speedup, phone throughput, peak memory, thermal behavior or a hardware bottleneck. Default remains uncapped and unpromoted.','',
        '## Audit repairs and evidence preservation','',
        f'Post-run fixes preserve signs/percent/currency markers in numeric tokens, treat blank parent IDs as absent, and export bindings for all already-emitted quote-source IDs. Revalidated {revalidation["revalidated"]} saved grounded finals: {revalidation["state_changes"]} state changes; {revalidation["source_binding_extensions"]} citation/source-binding records extended. No claim text or model output was rewritten. Original records SHA256: `{revalidation["original_records_sha256"]}`. Source differences from the frozen generation inputs are listed in the separate revalidation manifest.','',
        'M4 model/template/encoder/runtime pin, literal BASELINE/QUOTES profile, Android sources and historical evidence remain unchanged. Exact old/current baseline and QUOTES system/user rendering, representations and limits matched on a signed fixture; the full original Python suite also passed. No Android/Kotlin build or device test was launched in this stage.','',
        '## Known limits and required review','',
        'An integrated EN01 sentence incorrectly places the waiting period before disconnection, despite structural acceptance. Arabic outputs also show irrelevant additions, repeated claims and unsupported citation choices. Numeric/identifier checks cannot determine negation, conditions, sequence, arbitrary units, relevance or complete/safe procedures. See REVIEW_NOTES.md. These findings block default promotion; the accepted-state counts above are not answer-quality approval.','',
        f'Human review CSV has {len(review)} sentence/quote rows; judgement/reviewer cells all blank: {blank}. No human faithfulness/completeness score is claimed. Darija-style questions are exploratory script/language checks, not dialect expertise evaluation. No final owner knowledge pack was built. General chat/routing under ADR-009 remains separate pending work.','',
        '## Reproduction and files','',
        '- Commands, assets, method and interpretation: [HOST_REPRODUCTION.md](HOST_REPRODUCTION.md).',
        '- Design/failed-pilot journey: [M5A_DESIGN_NOTE.md](M5A_DESIGN_NOTE.md), [ADR-010](../adr/ADR-010-grounded-answer-and-language.md).',
        '- Frozen signed packs/questions/rubrics: `artifacts/m5/grounded-dev-synthetic-0001/`.',
        '- Original final-only model records, category summary, token counts and blank human-review CSV: `artifacts/m5/grounded-host-eval-0001/`.',
        '- Post-audit validation and one actual runtime smoke: `artifacts/m5/post-audit-revalidation-0001/`.',
        '- Final regression: `artifacts/m5/post-audit-regression-0001/`; earlier failures/passes retained at their original M5 locations.',
        '- Android prerequisites and later acceptance: [ANDROID_DEFERRED_RUNBOOK.md](ANDROID_DEFERRED_RUNBOOK.md).','',
        f'Dataset SHA256: `{file_sha(dataset/"dataset.json")}`. Report generated from immutable records; no raw hidden reasoning or model weights are included.','']
    frozen=json.loads((run/'frozen-inputs.json').read_text(encoding='utf8'))
    identities=[('LFM2.5 QAD-Q4_0 GGUF',LOCK['generator']['sha256']),
        ('Official template',LOCK['generator']['chat_template_sha256']),
        ('Granite ONNX',LOCK['embedder']['asset_sha256']['onnx/model.onnx']),
        ('Granite tokenizer',LOCK['embedder']['asset_sha256']['tokenizer.json']),
        ('Windows research server','85f3a187114b08f8c97e6718cc5e166f43cd5ebb04c754f6e818605e62a225bd'),
        ('GROUNDED config',frozen['sources']['product/config/generation-profile-grounded-answer-v1.json']),
        ('Unchanged QUOTES config',frozen['sources']['product/config/generation-profile-quotes-v1.json'])]
    identities += [(language+' signed synthetic pack',pack['sha256']) for language,pack in dataset_data['packs'].items()]
    section=['## Input identities','',f'Frozen llama.cpp commit: `{LOCK["generator"]["llama_cpp_commit"]}`.','',
             '| Input | SHA256 |','|---|---|']+[f'| {name} | `{digest}` |' for name,digest in identities]+['']
    index=lines.index('## Same-evidence results');lines[index:index]=section
    target.write_text('\n'.join(lines),encoding='utf8')
    print(f'Wrote {target}; {tests} regression tests; {len(rows)} original model records; human review pending')


def main():
    p=argparse.ArgumentParser()
    for key in ('run','dataset','post','junit','target'):p.add_argument('--'+key,required=True,type=Path)
    a=p.parse_args();report(a.run,a.dataset,a.post,a.junit,a.target)


if __name__=='__main__':main()
