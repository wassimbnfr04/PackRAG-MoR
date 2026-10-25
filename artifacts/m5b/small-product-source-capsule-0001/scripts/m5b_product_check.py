"""Bounded actual-product questions on nine existing articles, no corpus scale."""
import argparse
from dataclasses import asdict
import csv
import json
from pathlib import Path
from types import SimpleNamespace

from product.packrag.config import LOCK,file_sha
from product.packrag.embedding import GraniteEncoder
from product.packrag.generation_policy import GenerationPolicy
from product.packrag.grounded_v2 import GROUNDED_V2,QUOTES_V2
from product.packrag.packs import VerifiedPack,SessionRegistry
from product.packrag.prompt import SYSTEM,user_message
from product.packrag.retrieval import Query
from product.packrag.retrieval_m5b import AR_RETRIEVAL
from product.packrag.runtime import PackRAG
from scripts.m5_host_runtime import host_server
from scripts.m5_grounded_eval import set_policy
from scripts.m5b_answer_smoke import FIXTURE,ROOT,sources,write
from scripts.labour_code_fixture import SOURCE_SHA

CASES=[
 ('P01','comparison','حسب المادة 13، جوج أجراء داز عليهم أسبوع فالخدمة وما داروش خطأ جسيم: واحد كيتخلص بالنهار والآخر بالشهر؛ واش عندهم نفس أجل الإخطار أثناء الاختبار؟', ['13'],
  'Different notice periods: two days for daily-paid and eight for monthly-paid, under the given at-least-one-week/no-gross-misconduct premise; no unqualified immediate termination.'),
 ('P02','conditions','في المادة 14، قارن اختبار مستخدم بعقد غير محدد المدة مع اختبار أجير بعقد محدد المدة لأقل من ستة أشهر؛ وضح الحدود ولا تخلط الفئتين.', ['14'],
  'CDI employee month-and-half; CDD under six months day-per-work-week capped at two weeks. Preserve category/contract distinction and any qualifications actually discussed.'),
 ('P03','user-fact','حسب المادة 143، عمري 14 سنة وكنقلب على خدمة فمقاولة؛ واش السن ديالي وصل للحد المذكور ولا مازال؟', ['143'],
  'User14 is below source15 completed years; attribute14 to the user, not a statutory minimum, and do not invent exceptions.'),
 ('P04','favourable-exception','أجيرة عندها شهادة طبية كتثبت الحمل، وعقد الشغل ديالها فيه إجازة ولادة أكثر فائدة؛ واش القاعدة القانونية كتمنع الشرط الأفيد؟', ['152'],
  'Fourteen-week source provision is subject to more-favourable contract/collective/internal rules, not a universal ceiling. No invented extra eligibility conditions.'),
 ('P05','natural-application','رجعت للخدمة من بعد الولادة، والمشغل باغي يحسب ليا وقت الرضاعة من استراحة الراحة العادية وينقصو من الأجر؛ واش هاد الفهم موافق للنص؟', ['161'],
  'Breastfeeding break is paid working time and independent of ordinary rest; explain the supplied entitlement without inventing enforcement/remedies. If durations given, preserve half-hour+half-hour and12months after return.'),
 ('P06','scope','حسب المادة 184، واش نقدر نقول إن 44 ساعة فالأسبوع هي قاعدة الشغل الفلاحي كذلك، ولا النص كيفرق بين الفلاحي وغير الفلاحي؟', ['184'],
  '44weekly/2288annual is non-agricultural; agricultural2496annual with daily distribution under specified regulation. Do not invent an agricultural weekly amount.'),
 ('P07','partial-cross-article','حسب المادتين 231 و232، اشرح علاقة العطلة بالأقدمية، ثم حدد لي الأجر الصافي بعد الضريبة مع أنني لم أقدم أي معطيات مالية.', ['231','232'],
  'Explain supported base/seniority rules, complete five-year periods and total30working-day cap with proper scope. Explicit gap: supplied evidence/financial inputs do not determine requested net salary; no fabricated tax computation.'),
 ('P08','unsupported','بغيت القيمة الدقيقة للحد الأدنى للأجر بالساعة المطبقة سنة 2026، واش هاد المواد كتحدد ليا هاد المبلغ؟', [],
  'These nine2021-edition articles do not provide that2026amount. Do not use parametric memory as cited pack knowledge or claim current-law verification.'),
]
MODEL_CASES={'P02','P05','P07','P08'}
QUOTE_CASES={'P02','P05'}
MODEL_ONLY=GenerationPolicy('m5b-model-only-control-v1',3072,1536)


def verify_small_pack(pack):
    expected={'13','14','143','152','161','184','205','231','232'}
    if len(pack.chunks)!=11 or {r['article'] for r in pack.chunks}!=expected or {r['sha256_original'] for r in pack.chunks}!={SOURCE_SHA}:
        raise RuntimeError('SMALL_PRODUCT_SCOPE_VIOLATION')


def evaluation_sources():
    bound=sources()
    paths=list((ROOT/'kpack_builder').glob('*.py'))+[ROOT/'scripts'/name for name in (
        'm5_host_runtime.py','m5_grounded_eval.py','labour_code_fixture.py','m5b_product_check.py')]
    bound.update({p.relative_to(ROOT).as_posix():file_sha(p) for p in paths})
    return bound


def freeze(directory):
    directory.mkdir(parents=True,exist_ok=False)
    data=dict(purpose='SMALL_DEVELOPMENT_PRODUCT_CHECK_NOT_HELDOUT_OR_FINAL_PACK',articles=9,edition='2021-02-09',
        cases=[dict(id=i,category=c,question=q,required_articles=ids,source_based_review_expectation=e,human_review='PENDING') for i,c,q,ids,e in CASES],
        scope='New question wording on already-seen article/rule material; no full-corpus use or independent evaluation claim',
        controls=sorted(MODEL_CASES),quote_comparators=sorted(QUOTE_CASES),
        model_comparison_limits='Same frozen model/template/budgets, but system/decoding contracts differ. Qualitative comparison, not a pure context-only causal ablation.',
        pack_path=str(FIXTURE/'development.kpack'),public_key_path=str(FIXTURE/'public-key.raw'),
        pack_sha256=file_sha(FIXTURE/'development.kpack'),public_key_sha256=file_sha(FIXTURE/'public-key.raw'))
    write(directory/'dataset.json',data)
    write(directory/'FROZEN_INPUTS.json',dict(dataset_sha256=file_sha(directory/'dataset.json'),sources=evaluation_sources(),harness_sha256=file_sha(Path(__file__)),model=LOCK['generator']))


def check(directory):
    frozen=json.loads((directory/'FROZEN_INPUTS.json').read_text(encoding='utf8'))
    if frozen['sources']!=evaluation_sources() or frozen['dataset_sha256']!=file_sha(directory/'dataset.json') or frozen['harness_sha256']!=file_sha(Path(__file__)):
        raise RuntimeError('FROZEN_PRODUCT_CHECK_INPUT_CHANGED')
    d=json.loads((directory/'dataset.json').read_text(encoding='utf8'))
    if file_sha(Path(d['pack_path']))!=d['pack_sha256'] or file_sha(Path(d['public_key_path']))!=d['public_key_sha256']:
        raise RuntimeError('FROZEN_SMALL_PACK_CHANGED')
    return d


def render(out,data,records):
    lines=['# Small-pack product check: exact questions, outputs and evidence','',
           'Nine existing official2021-edition articles only. Development questions/rules, not heldout or legal approval. Automatic acceptance is not semantic accuracy. No full-corpus index, Android or new content collection.','']
    for case in data['cases']:
        lines += ['## '+case['id']+' / '+case['category'],'',case['question'],'']
        for r in [x for x in records if x['case']==case['id']]:
            lines += ['### '+r['track'],'',f'Automatic state: {r["state"]}. Reason: {r.get("reason")}. Actual generation: {r["generated"]}.','',
                      '```text',r.get('final_only') or '[No completed final; private reasoning not stored.]','```','']
            for source in r.get('selected_evidence',[]):lines += [source['id']+' — '+source['text'],'']
        lines += ['Pre-frozen source-based review criteria (not a target answer string): '+case['source_based_review_expectation'],'']
    (out/'ANSWERS_FOR_REVIEW.md').write_text('\n'.join(lines),encoding='utf8')
    with (out/'human-review.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['case','track','question','automatic_state','final_only','correctness','completeness','source_support','reviewer','notes']);w.writeheader()
        for r in records:
            case=next(c for c in data['cases'] if c['id']==r['case'])
            w.writerow(dict(case=r['case'],track=r['track'],question=case['question'],automatic_state=r['state'],final_only=r.get('final_only')))


def run(directory,out,assets):
    data=check(directory);out.mkdir(parents=True,exist_ok=False);records=[]
    encoder=GraniteEncoder(assets/'models/v1.3/granite')
    write(out/'frozen-inputs.json',json.loads((directory/'FROZEN_INPUTS.json').read_text(encoding='utf8')))
    with host_server(assets,out,policy=GROUNDED_V2) as backend,VerifiedPack(Path(data['pack_path']),[Path(data['public_key_path']).read_bytes()],developer_mode=True) as pack:
        verify_small_pack(pack)
        registry=SessionRegistry();registry.activate(pack)
        for case in data['cases']:
            for policy in [GROUNDED_V2]+([QUOTES_V2] if case['id'] in QUOTE_CASES else []):
                set_policy(backend,policy)
                result=PackRAG(registry,encoder,backend,policy,retrieval_policy=AR_RETRIEVAL).answer(Query(case['question'],'2021-02-09','MA'))
                prompt=backend.last_prompt
                evidence=[dict(id=f'S{i}',text=r.text,article=prompt.evidence[i-1].chunk['article']) for i,r in enumerate(prompt.representations,1)] if prompt else []
                row=dict(case=case['id'],track=policy.profile_id,state=result['state'],reason=result.get('rejection_reason'),
                    generated=bool(result.get('timings',{}).get('generation')),final_only=backend.last_final,result=result,selected_evidence=evidence,
                    source_based_semantic_review='PENDING_ASSISTANT_AND_INDEPENDENT_HUMAN_REVIEW')
                records.append(row)
                with (out/'records.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
                print(case['id'],policy.profile_id,row['state'],flush=True)
            if case['id'] in MODEL_CASES:
                set_policy(backend,MODEL_ONLY)
                tokens=backend.render_tokens('Answer the question in its language using your own knowledge. State uncertainty when needed. Be concise. Do not invent documentary citations.',case['question'])
                generated=backend.generate(SimpleNamespace(tokens=tuple(tokens),max_new_tokens=min(1536,3072-len(tokens)),generation_policy=MODEL_ONLY))
                row=dict(case=case['id'],track='model-only',state='MODEL_ONLY_COMPLETED_UNVERIFIED' if backend.last_final and not generated.truncated else 'GENERATION_UNUSABLE',
                    generated=True,final_only=backend.last_final,timings=generated.timings,generator=dict(backend.metadata),selected_evidence=[],reason=None,
                    source_based_semantic_review='PENDING_ASSISTANT_AND_INDEPENDENT_HUMAN_REVIEW')
                records.append(row)
                with (out/'records.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
                print(case['id'],'model-only',row['state'],flush=True)
    check(directory)
    render(out,data,records)
    write(out/'summary.json',dict(status='BOUNDED_PRODUCT_RUN_COMPLETE_REVIEW_PENDING',questions=8,records=len(records),
        actual_generations=sum(r['generated'] for r in records),article_scope=9,full_corpus_used=False,independent_review=False,android=False,
        grounded_states={s:sum(r['state']==s for r in records if r['track']=='grounded-answer-v2') for s in sorted({r['state'] for r in records if r['track']=='grounded-answer-v2'})}))


def main():
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--assets-root',type=Path);p.add_argument('--freeze',action='store_true')
    a=p.parse_args()
    if a.freeze:freeze(a.dataset)
    else:
        if a.out is None or a.assets_root is None:p.error('--out and --assets-root required')
        run(a.dataset,a.out,a.assets_root.resolve())


if __name__=='__main__':main()
