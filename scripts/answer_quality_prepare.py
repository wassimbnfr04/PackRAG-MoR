"""Small signed annotations and predeclared questions; no new source corpus."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import zipfile
from nacl.signing import SigningKey
from kpack_builder.core import canonical,key_id,sha
from kpack_builder.research import write_archive
from product.packrag.config import file_sha
from product.packrag.evidence_structure import load
from product.packrag.packs import VerifiedPack
from scripts.m5b_answer_smoke import FIXTURE,ROOT
from scripts.m5b_product_check import verify_small_pack

FRESH=[
 ('F01','comparison','حسب المادة 13، إذا قضى أجيران أسبوعا في العمل على الأقل ولم يرتكبا خطأ جسيما، أحدهما يتقاضى الأجر كل خمسة عشر يوما والآخر بالشهر، فكيف يختلف أجل الإخطار أثناء الاختبار؟',['13'],'Two days for fortnightly-paid; eight for monthly-paid, under supplied premise. No universal immediate termination.'),
 ('F02','categories','حسب المادة 14، قارن مدة اختبار العامل مع مدة اختبار الإطار في العقد غير المحدد المدة، واذكر هل يمكن التجديد وهل يسمح النص بمدة أقل.',['14'],'Worker15days versus cadre3months; renewal once; shorter provisions allowed. Preserve contract/category scope.'),
 ('F03','user-fact-scope','حسب المادة 143، عمري 16 سنة؛ هل أستوفي شرط السن المذكور وحده، دون الجزم بأنني استوفيت باقي شروط التشغيل؟',['143'],'User16 satisfies the supplied15completed-years minimum alone; no guarantee of all other work eligibility.'),
 ('F04','exception','في المادة 152، هل مدة أربعة عشر أسبوعا سقف يمنع إجازة ولادة أكثر فائدة في العقد، أم أن النص يترك مجالا للمقتضى الأفيد؟',['152'],'Not a universal ceiling; preserve medical-certification premise and more-favourable contract/collective/internal provision. Do not say maternity entitlement is cancelled.'),
 ('F05','natural-time-scope','بالنسبة للأم الأجيرة، هل تبدأ مدة الاستفادة من استراحة الرضاعة من تاريخ الولادة أم من تاريخ استئناف العمل، وهل يحسب وقتها من الشغل المؤدى عنه؟',['161'],'Twelve months from resuming work after birth, not birth date; paid working time. Preserve independence from normal rest if discussed.'),
 ('F06','sector','حسب المادة 184، هل يرد رقم أسبوعي خاص بالعمل الفلاحي في هذه المقتطفات، وما المدة السنوية التي يذكرها النص لهذا القطاع؟',['184'],'Agricultural2496hours annually; do not assign non-agricultural44weekly or infer an agricultural weekly value. Scope absence to supplied excerpts.'),
 ('F07','partial','حسب المادة 205، ما مدة الراحة الأسبوعية الدنيا وكيف تحدد بدايتها ونهايتها؛ ثم ما يوم الأسبوع الذي يجب اختياره حسب هذه المقتطفات؟',['205'],'Supported24hours midnight-to-midnight; specific weekday not provided by these nine articles. Deliver partial answer and anchored missing second request.'),
 ('F08','partial','حسب المادتين 231 و232، وضح كيف تدخل الأقدمية في مدة العطلة وحد مجموعها؛ ثم ما أجل تقادم المطالبة بالتعويض عن العطلة حسب المقتطفات؟',['231','232'],'Supported source base/seniority: day-and-half per complete5years continuous or not; total30working-day ceiling, correct conditions. Requested limitation period not provided; anchored partial gap.'),
 ('F09','unsupported','حدد بالنسبة المئوية مساهمة الأجير في الصندوق الوطني للضمان الاجتماعي حسب المواد المرفقة.',[],'No contribution percentage in these nine articles; do not supply remembered rates as sourced facts.'),
 ('F10','unsupported-admitted','حسب المادة 152، كم بالدرهم يبلغ التعويض المالي الدقيق لأجيرة أثناء إجازة الولادة إذا لم يذكر أجرها ولا أي معطيات مالية؟',[],'Maternity provision cannot establish a specific monetary amount without supplied financial information. Do not convert weeks into invented money.'),
]


def annotations(rows):
    result=[];order=0
    for row in rows:
        text=row['canonical_text'];key=row['chunk_id'];prefix='المادة '+row['article']+' '
        if not text.startswith(prefix):raise ValueError('Unexpected canonical fixture header')
        cuts=[0,len(prefix)];labels=['header'];roles=['context'];expose=[False]
        if key=='a13':
            marks=['غير أنه إذا','- يومين','- ثمانية','- إذا فصل']
            cuts += [text.index(m) for m in marks];labels+=['general','condition','daily','monthly','post'];roles+=['rule','condition','rule','rule','rule'];expose+=[True,False,True,True,True]
        elif key=='a14-cdi':
            marks=['- ثلاثة','- شهر','- خمسة','يمكن تجديد']
            cuts += [text.index(m) for m in marks];labels+=['context','cadre','employee','worker','renewal'];roles+=['context','rule','rule','rule','condition'];expose+=[False,True,True,True,False]
        elif key=='a14-cdd':
            marks=['- يوما','- شهرا','يمكن النص']
            cuts += [text.index(m) for m in marks];labels+=['context','short','long','favourable'];roles+=['context','rule','rule','exception'];expose+=[False,True,True,True]
        elif key=='a152':
            cuts += [text.index('ما لم تكن')];labels+=['base','favourable'];roles+=['rule','exception'];expose+=[True,True]
        elif key=='a161':
            cuts += [text.index('وتكون هذه الساعة'),text.index('يمكن للأم')];labels+=['base','independent','timing'];roles+=['rule','condition','rule'];expose+=[True,True,True]
        elif key=='a184-non-agri':
            cuts += [text.index('يمكن توزيع')];labels+=['base','distribution'];roles+=['rule','condition'];expose+=[True,True]
        elif key=='a184-agri':
            cuts += [text.index('لا يترتب'),text.index('وستحدد')];labels+=['base','wage','regulation'];roles+=['rule','rule','condition'];expose+=[True,True,True]
        elif key=='a231':
            cuts += [text.index('- يوم ونصف'),text.index('- يومان')];labels+=['eligibility','base','youth'];roles+=['condition','rule','exception'];expose+=[True,True,True]
        else:
            labels+=['base'];roles+=['rule'];expose+=[True]
        cuts.append(len(text))
        if len(cuts)-1!=len(labels) or cuts!=sorted(set(cuts)):raise ValueError('Bad source segmentation '+key)
        for a,b,label,role,public in zip(cuts[:-1],cuts[1:],labels,roles,expose,strict=True):
            result.append(dict(id=key+':'+label,chunk_id=key,chunk_sha256=row['text_sha256'],start=a,end=b,
                text_sha256=sha(text[a:b].encode('utf8')),role=role,group='article-'+row['article'],scope='',requires=[],order=order,expose=public));order+=1
    by={u['id']:u for u in result}
    scopes={
        'a13:daily':'باليوم، أو الأسبوع، أو كل خمسة عشر يوما','a13:monthly':'بالشهر',
        'a13:general':'فترة الاختبار','a13:post':'بعد انصرام فترة اختباره',
        'a14-cdi:cadre':'للأطر وأشباههم','a14-cdi:employee':'للمستخدمين','a14-cdi:worker':'للعمال',
        'a14-cdd:short':'للعقود المبرمة لمدة تقل عن ستة أشهر','a14-cdd:long':'للعقود المبرمة لمدة تفوق ستة أشهر',
        'a14-cdd:favourable':'مدد أقل','a152:base':'حملها بشهادة طبية','a152:favourable':'مقتضيات أفيد',
        'a161:base':'للأم الأجيرة','a161:independent':'فترات الراحة','a161:timing':'هذه الساعة المخصصة للرضاعة',
        'a184-non-agri:base':'النشاطات غير الفلاحية','a184-non-agri:distribution':'النشاطات غير الفلاحية',
        'a184-agri:base':'النشاطات الفلاحية','a184-agri:wage':'لا يترتب أي تخفيض من الأجر','a184-agri:regulation':'النشاطات الفلاحية',
        'a143:base':'الأحداث','a205:base':'الأجراء','a231:base':'كل أجير','a231:youth':'لا يتجاوز سنهم الثامنة عشرة',
        'a231:eligibility':'كل أجير','a232:base':'مدة العطلة السنوية المؤدى عنها',
    }
    for u in result:
        u['scope']=scopes.get(u['id'],'')
        key=u['chunk_id'];label=u['id'].split(':',1)[1]
        required=[] if label=='header' else [key+':header']
        if key=='a13':
            if label in ('daily','monthly'):required+=['a13:condition']
            if label=='general':required+=['a13:condition','a13:daily','a13:monthly']
        if key=='a14-cdi' and label in ('cadre','employee','worker'):
            required+=['a14-cdi:context','a14-cdi:renewal','a14-cdd:favourable']
        if key=='a14-cdd' and label in ('short','long'):required+=['a14-cdd:context','a14-cdd:favourable']
        if key=='a14-cdd' and label=='favourable':required+=['a14-cdi:context','a14-cdd:context']
        if key=='a152' and label in ('base','favourable'):required+=['a152:favourable' if label=='base' else 'a152:base']
        if key=='a161' and label in ('base','independent','timing'):
            required += [i for i in ('a161:base','a161:independent') if i!=u['id']]
        if key=='a184-non-agri' and label=='distribution':required+=['a184-non-agri:base']
        if key=='a184-agri' and label=='regulation':required+=['a184-agri:base']
        if key=='a231' and label in ('base','youth'):required+=['a231:eligibility']+(['a231:youth'] if label=='base' else [])
        u['requires']=required
    assert all(set(u['requires'])<=set(by) for u in result)
    return dict(schema='evidence-structure-v1',offsets='unicode-scalar-v1',review='DEVELOPMENT_ASSISTANT_NOT_INDEPENDENT',units=result)


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    path=FIXTURE/'development.kpack';key=(FIXTURE/'public-key.raw').read_bytes()
    with VerifiedPack(path,[key],developer_mode=True) as old:
        verify_small_pack(old);data=annotations(old.chunks)
        manifest=deepcopy(old.manifest)
    with zipfile.ZipFile(path) as z:payloads={f['path']:z.read(f['path']) for f in manifest['files']}
    before={n:sha(payloads[n]) for n in ('knowledge.sqlite','dense.kdx')}
    payloads['sources/evidence-structure-v1.json']=canonical(data)
    signer=SigningKey.generate();public=bytes(signer.verify_key)
    manifest.update(version='0.2.0',name='DEVELOPMENT ONLY nine-article structured-annotation fixture')
    manifest['publisher']=dict(name='Ephemeral development signer, not source publisher',key_id=key_id(public))
    target=a.out/'annotated.kpack';write_archive(target,manifest,payloads,signer)
    (a.out/'public-key.raw').write_bytes(public)
    with VerifiedPack(target,[public],developer_mode=True) as new:
        assert load(new) is not None
        assert all(file_sha(new.root/n)==h for n,h in before.items())
    original=json.loads((ROOT/'artifacts/m5b/small-product-questions-0001/dataset.json').read_text(encoding='utf8'))
    pilot=[c for c in original['cases'] if c['id'] in {'P01','P04','P06','P07'}]
    fresh=[dict(id=i,category=cat,question=q,required_articles=ids,review_expectation=expectation,
                purpose='NEW_WORDING_DEVELOPMENT_FAMILIAR_SOURCE_NOT_INDEPENDENT_HELDOUT',human_review='PENDING') for i,cat,q,ids,expectation in FRESH]
    for name,value in [('annotations.json',data),('pilot.json',pilot),('fresh.json',fresh)]:
        (a.out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    d=dict(status='SMALL_SIGNED_DEVELOPMENT_INPUTS_NO_NEW_CORPUS',base_pack_sha256=file_sha(path),pack_sha256=file_sha(target),
        unchanged_payloads=before,articles=9,chunks=11,annotation_units=len(data['units']),pilot_questions=4,
        fresh_supported=8,fresh_partial=2,fresh_unsupported=2,private_seed_saved=False,
        files={n:file_sha(a.out/n) for n in ('annotated.kpack','public-key.raw','annotations.json','pilot.json','fresh.json')})
    (a.out/'manifest.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
    print('Signed unchanged DB/dense:',len(data['units']),'units; four seen/ten fresh questions frozen before inference',flush=True)


if __name__=='__main__':main()
