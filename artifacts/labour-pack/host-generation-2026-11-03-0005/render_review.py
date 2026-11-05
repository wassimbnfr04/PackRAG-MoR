import json
from pathlib import Path
base=Path('artifacts/labour-pack')
notes={
'explicit': 'Correct on fourteen weeks and the more-favourable terms exception. The explanation omitted pregnancy attested by a medical certificate. The runtime returned the source quote instead of accepting the explanation.',
'natural': 'Correct and sufficient for the question. Article 52 says six months in the same enterprise and the answer preserved both. The article also says the mode and frequency of payment do not change eligibility, which the question did not ask about.',
'compound': 'Article 53 supports all four rates and brackets. Article 52 was missing from the selected context. The answer conflated how the amount is calculated with eligibility and omitted six months in the same enterprise. The validator also rejected the duplicate U1 reference.',
'unsupported': 'Correct abstention. The supplied article does not contain a Wi-Fi code.'}
lines=['# Host generation and source review','',
'Four development probes, no target answer strings or article passages inserted into the prompt by the harness. The explicit question includes an article number as a user would type it. Other questions use ordinary wording. The generator is hash-pinned LFM2.5 on the existing Windows CPU research backend. Granite and the actual PackRAG retrieval path supply evidence. This is a source-text review, with no independent legal review or device run.','',
'Runs 0001 and 0002 could not complete the local server startup in the sandbox. Runs 0003 through 0005 use local execution with loopback access. Run 0003 uses the QUOTES profile and focused admission with a host-validated schema 1.0 projection. Run 0004 uses the schema 1.1 French-source projection and existing grounded profile with the 256-token reasoning cap, retaining focused admission. Run 0005 changes admission to the existing experimental coverage v2 profile. The Android source requires schema 1.0 and an English generator representation. No product or APK change was made.','']
for number in (3,4,5):
    run=f'host-generation-2026-11-03-000{number}'
    lines += [f'## Run {number:04d}','']
    for line in (base/run/'records.jsonl').read_text(encoding='utf8').splitlines():
        r=json.loads(line)
        lines += [f'### {r["case"]} / {r["state"]}','',r['query']['raw'],'',
                  'Top retrieved articles in order — '+', '.join(c['article'] for c in r['candidates'][:6]),'']
        for s in r['selected']:
            lines += [f'**{s["id"]} / Article {s["article"]}**','',s['canonical_text'],'']
        if r['generated']:
            g=r['timings']['generation']
            lines += ['**Exact model final**','','```text',r['final_only'] or '[No final]','```','',
                      f'**Source review.** {notes[r["case"]]}',
                      f'Emitted {g["emitted_token_count"]} tokens including {g["reasoning_token_count"]} in the reasoning partition. Host generation wall time {g["host_generation_wall_ms"]/1000:.1f}s.','']
        else:
            lines += ['No model call.','']
(base/'host-generation-2026-11-03-0005/ANSWER_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
