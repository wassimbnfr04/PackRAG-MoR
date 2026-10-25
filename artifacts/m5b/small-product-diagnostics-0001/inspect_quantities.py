"""Read-only explanation of contract failures; no regeneration or source edits."""
import json
from dataclasses import asdict
from pathlib import Path
import re
from product.packrag.quantity_provenance import facts,validate_quantities

root=Path(__file__).resolve().parents[3]
records=root/'m5b/small-product-run-0001/records.jsonl'
if not records.exists():
    root=Path.cwd()/'artifacts'
    records=root/'m5b/small-product-run-0001/records.jsonl'
results=[]
dataset=json.loads((Path.cwd()/'artifacts/m5b/small-product-questions-0001/dataset.json').read_text(encoding='utf8'))
for raw in records.read_text(encoding='utf8').splitlines():
    row=json.loads(raw)
    if row['track']!='grounded-answer-v2' or not row.get('final_only'):
        continue
    case=next(c for c in dataset['cases'] if c['id']==row['case'])
    answer=row['final_only'].removeprefix('ANSWER:\n').split('\nGAP:',1)[0].split('\nQUOTES:',1)[0]
    by_id={r['id']:r['text'] for r in row['selected_evidence']}
    for index,line in enumerate(answer.splitlines(),1):
        tail=re.search(r'((?:\[S\d+\])+)$',line)
        if not tail:continue
        ids=re.findall(r'\[(S\d+)\]',tail[0]);prose=line[:tail.start()].strip()
        source='\n'.join(by_id[i] for i in dict.fromkeys(ids) if i in by_id)
        reason,ledger=validate_quantities(prose,source,case['question'])
        if reason:
            results.append(dict(case=row['case'],line=index,prose=prose,reason=reason,
                answer_quantities=[asdict(q) for q in facts(prose)],source_quantities=[asdict(q) for q in facts(source)],ledger=ledger))
out=Path(__file__).with_name('quantity-failure-trace.json')
with out.open('x',encoding='utf8') as saved:
    saved.write(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
for r in results:print(r['case'],r['line'],r['reason'],r['answer_quantities'],flush=True)
