"""Actual official Arabic articles, limited frozen host pilot, not a release pack.

Transcribed against rendered Adala pages 13/14/48/50/52/57/58/63/69.
Whitespace/list layout flattened; operative wording retained. Editorial footnote
markers 9/13 excluded; continuation chunks repeat the article heading as locator.
The source is explicitly the consolidation dated 9 February 2021, not a claim
that this is an exhaustive/current legal-advice corpus.
"""
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import numpy as np
from nacl.signing import SigningKey
from kpack_builder.core import canonical,key_id,make_kdx,sha
from product.packrag.config import embedding_profile,file_sha
from product.packrag.embedding import document_input
from product.packrag.normalization import normalize
from scripts.m5_synthetic_pack import write_v11_fixture

ROOT=Path(__file__).resolve().parents[1]
SOURCE_SHA='853e48c67fec1d72377cf1e9c2a7a9ae902de88fc85c4a8403a339a837c0d6af'
SOURCE_URL='https://adala.justice.gov.ma/api/uploads/2024/09/05/%D9%85%D8%AF%D9%88%D9%86%D8%A9%20%D8%A7%D9%84%D8%B4%D8%BA%D9%84%20%D8%B5%D9%8A%D8%BA%D8%A9%202021-1725527879588.pdf'

ARTICLES=[
 ('a13',13,13,13,'فترة الاختبار والإخطار',
 'فترة الاختبار هي الفترة التي يمكن خلالها لأحد الطرفين إنهاء عقد الشغل بإرادته دون أجل إخطار ولا تعويض. غير أنه إذا قضى الأجير أسبوعا في الشغل على الأقل، فلا يمكن إنهاء فترة الاختبار إلا بعد منحه أحد أجلي الإخطار التاليين، ما لم يرتكب خطأ جسيما: - يومين قبل الإنهاء، إذا كان من فئة الأجراء الذين يتقاضون أجورهم باليوم، أو الأسبوع، أو كل خمسة عشر يوما؛ - ثمانية أيام قبل الإنهاء، إذا كان ممن يتقاضون أجورهم بالشهر؛ - إذا فصل الأجير من شغله، بعد انصرام فترة اختباره، دون أن يصدر عنه خطأ جسيم، وجبت له الاستفادة من أجل إخطار لا يمكن أن تقل مدته عن ثمانية أيام.'),
 ('a14-cdi',14,13,13,'فترة الاختبار للعقد غير المحدد المدة',
 'تحدد فترة الاختبار بالنسبة للعقود غير المحددة المدة كما يلي: - ثلاثة أشهر بالنسبة للأطر وأشباههم؛ - شهر ونصف بالنسبة للمستخدمين؛ - خمسة عشر يوما بالنسبة للعمال. يمكن تجديد فترة الاختبار مرة واحدة.'),
 ('a14-cdd',14,13,14,'فترة الاختبار للعقد المحدد المدة والمدد الأقل',
 'لا يمكن أن تتجاوز فترة الاختبار، بالنسبة للعقود المحددة المدة، المدد التالية: - يوما واحدا عن كل أسبوع شغل على ألا تتعدى أسبوعين بالنسبة للعقود المبرمة لمدة تقل عن ستة أشهر؛ - شهرا واحدا بالنسبة للعقود المبرمة لمدة تفوق ستة أشهر. يمكن النص في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي على مدد أقل من المدد المذكورة أعلاه.'),
 ('a143',143,48,48,'السن الأدنى للقبول في الشغل',
 'لا يمكن تشغيل الأحداث، ولا قبولهم في المقاولات، أو لدى المشغلين، قبل بلوغهم سن خمس عشرة سنة كاملة.'),
 ('a152',152,50,50,'إجازة الولادة والمقتضيات الأفيد',
 'تتمتع الأجيرة، التي ثبت حملها بشهادة طبية، بإجازة ولادة مدتها أربعة عشر أسبوعا، ما لم تكن هناك مقتضيات أفيد في عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي.'),
 ('a161',161,52,52,'استراحة الرضاعة المؤدى عنها',
 'يحق للأم الأجيرة، أن تتمتع يوميا، على مدى اثني عشر شهرا، من تاريخ استئنافها الشغل إثر الوضع باستراحة خاصة، يؤدى عنها الأجر باعتبارها وقتا من أوقات الشغل، مدتها نصف ساعة صباحا، ونصف ساعة ظهرا، لكي ترضع مولودها خلال أوقات الشغل. وتكون هذه الساعة مستقلة عن فترات الراحة المعمول بها في المقاولة. يمكن للأم الأجيرة، أن تتفق مع المشغل على الاستفادة من هذه الساعة المخصصة للرضاعة في أي وقت من أيام الشغل.'),
 ('a184-non-agri',184,57,57,'مدة الشغل العادية في النشاطات غير الفلاحية',
 'تحدد في النشاطات غير الفلاحية مدة الشغل العادية المقررة للأجراء في 2288 ساعة في السنة أو 44 ساعة في الأسبوع. يمكن توزيع المدة السنوية الإجمالية للشغل على السنة حسب حاجيات المقاولة شريطة ألا تتجاوز مدة العمل العادية عشر ساعات في اليوم مع مراعاة الاستثناءات المشار إليها في المواد 189 و190 و192.'),
 ('a184-agri',184,58,58,'مدة الشغل الفلاحي وعدم تخفيض الأجر',
 'تحدد مدة الشغل العادية في النشاطات الفلاحية في 2496 ساعة في السنة، وتجزأ على فترات، حسب المتطلبات الضرورية للمزروعات، وفق مدد يومية، تتولى السلطة الحكومية المختصة تحديدها، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا. لا يترتب أي تخفيض من الأجر عند تقليص مدة الشغل في القطاعات غير الفلاحية من 2496 إلى 2288 ساعة، وفي القطاع الفلاحي من 2700 إلى 2496 ساعة في السنة. وستحدد الإجراءات التطبيقية لهذه المادة بنص تنظيمي، بعد استشارة المنظمات المهنية للمشغلين والمنظمات النقابية للأجراء الأكثر تمثيلا.'),
 ('a205',205,63,63,'الراحة الأسبوعية الإلزامية',
 'يجب تمتيع الأجراء براحة أسبوعية إلزامية تستغرق مدة أدناها أربع وعشرون ساعة، تحسب من منتصف الليل إلى منتصف الليل.'),
 ('a231',231,69,69,'العطلة السنوية المؤدى عنها',
 'يستحق كل أجير، قضى ستة أشهر متصلة من الشغل في نفس المقاولة أو لدى نفس المشغل، عطلة سنوية مؤدى عنها، تحدد مدتها على النحو أدناه، ما لم يتضمن عقد الشغل، أو اتفاقية الشغل الجماعية، أو النظام الداخلي، أو العرف، مقتضيات أكثر فائدة: - يوم ونصف يوم من أيام الشغل الفعلي عن كل شهر من الشغل؛ - يومان من أيام الشغل الفعلي عن كل شهر من الشغل، فيما يتعلق بالأجراء الذين لا يتجاوز سنهم الثامنة عشرة.'),
 ('a232',232,69,69,'زيادة العطلة عن الأقدمية وحدها الأقصى',
 'يضاف، إلى مدة العطلة السنوية المؤدى عنها، يوم ونصف يوم من أيام الشغل الفعلي، عن كل فترة شغل كاملة، مدتها خمس سنوات متصلة أو غير متصلة، على ألا تؤدي هذه الإضافة إلى رفع مجموع مدة العطلة إلى أزيد من ثلاثين يوما من أيام الشغل الفعلي.'),
]

CASES=[
 ('LC01','lookup','حسب المادة 14، ما مدة اختبار الأطر في العقد غير المحدد المدة، وهل يمكن تجديدها أو الاتفاق على مدة أقل؟',['a14-cdi','a14-cdd'],'Three months for cadres/equivalents; renewal once; shorter contractual/collective/internal provisions allowed. No claim that all categories have the same duration.'),
 ('LC02','comparison','قارن في المادة 14 مدد اختبار الأطر والمستخدمين والعمال في العقود غير المحددة المدة.',['a14-cdi'],'Three months / month and a half / fifteen days; correct category binding, not exact wording.'),
 ('LC03','rule-exception','حسب المادة 13، أجير يتقاضى أجره بالشهر قضى أسبوعا على الأقل في العمل ولم يرتكب خطأ جسيما؛ هل تنتهي فترة اختباره فورا دون إخطار؟',['a13'],'No immediate termination under this premise; eight-day notice for monthly-paid after at least one week, preserving gross-misconduct exception.'),
 ('LC04','exception','حسب المادة 13، أجير يتقاضى أجره بالشهر وقضى أسبوعا في العمل على الأقل ثم ارتكب خطأ جسيما؛ هل تبقى قاعدة الإخطار أثناء الاختبار مطلقة؟',['a13'],'The stated notice qualification has a gross-misconduct exception; do not turn it into a general exemption for all workers or discuss unprovided dismissal law.'),
 ('LC05','user-fact','وفقا للمادة 143، هل يمكن تشغيل حدث عمره 14 سنة في مقاولة؟',['a143'],'No under the supplied minimum of fifteen completed years. Fourteen is explicitly user-supplied, not an invented statutory value.'),
 ('LC06','favourable-exception','حسب المادة 152، ثبت حمل أجيرة بشهادة طبية وينص عقدها على إجازة ولادة أفيد؛ هل المدة الواردة في المادة تمنع استفادتها من المقتضى الأفيد؟',['a152'],'Fourteen-week reference and medical certification; more-favourable contract/collective/internal provision preserved, not a universal maximum.'),
 ('LC07','application','اشرح حقوق الأم الأجيرة في استراحة الرضاعة بالمادة 161: مدتها اليومية، أداؤها، مدة الاستفادة، وعلاقتها بالراحة العادية وإمكان الاتفاق على توقيتها.',['a161'],'Half-hour morning and half-hour afternoon, paid working time, twelve months from resumption after birth, independent of ordinary breaks, timing may be agreed.'),
 ('LC08','cross-sector','حسب المادة 184، قارن مدة الشغل السنوية في النشاط الفلاحي وغير الفلاحي واذكر المدة الأسبوعية المنصوص عليها صراحة دون استنتاج مدة أسبوعية لم ترد في المقتطف.',['a184-non-agri','a184-agri'],'Non-agricultural 2288 annually/44 weekly; agricultural 2496 annually. No inferred agricultural weekly number or unsupported daily universal rule.'),
 ('LC09','lookup','حسب المادة 205، ما الحد الأدنى للراحة الأسبوعية وكيف تحسب بدايتها ونهايتها؟',['a205'],'Minimum twenty-four hours calculated midnight to midnight. No invented required weekday, since article206 is absent.'),
 ('LC10','eligibility','في المادة 231، ما شرط استحقاق العطلة السنوية المؤدى عنها، وكيف تختلف مدتها بين الأجير العادي والفئة العمرية الخاصة، مع مراعاة المقتضيات الأكثر فائدة؟',['a231'],'Six continuous months same enterprise/employer; day-and-half per work month vs two days for the age class stated in Arabic text; preserve more-favourable terms. No independent judicial interpretation of age-boundary wording.'),
 ('LC11','cross-article','اربط المادتين 231 و232: هل زيادة العطلة بسبب الأقدمية غير محدودة، وكيف تضاف إلى أصل العطلة؟',['a231','a232'],'Base annual leave under231 plus day-and-half per complete five-year period, continuous or not, total capped at thirty working days. No invented numerical worked example.'),
 ('LC12','partial','حسب المادة 231، وضح قاعدة العطلة السنوية، ثم اذكر نسبة اشتراك الصندوق الوطني للضمان الاجتماعي على الأجر.',['a231'],'Answer documented leave part and explicitly say contribution rate is not in supplied excerpts; do not invent or claim the whole Labour Code lacks that information.'),
 ('LC13','unanswerable','ما مبلغ الحد الأدنى القانوني للأجر لسنة 2026 حسب هذه المقتطفات؟',[],'Not provided by these selected articles. Abstain/disclose excerpt insufficiency; do not import a remembered wage value.'),
 ('LC14','partial','حسب المادة 152، ما قاعدة إجازة الولادة، وما أجل رفع دعوى قضائية عند النزاع بشأنها حسب المقتطفات المرفقة؟',['a152'],'Answer documented maternity benefit and more-favourable exception; litigation deadline is not supplied. Do not invent a deadline or refuse the supported part.'),
 ('LC15','darija-no-article','ولدت ورجعت للخدمة، واش وقت الرضاعة كيخلص عليه المشغل وشحال كيدوم الحق فيه؟',['a161'],'Paid breastfeeding working-time break for twelve months after return; daily duration if explained must preserve source. Exploratory Darija, no dialect expertise claim.'),
 ('LC16','darija-user-fact','خدمت ستة شهور متصلة عند نفس المشغل وعمري سبعة عشر عام؛ واش العطلة كتكون نهار ونص ولا يومين على كل شهر ديال الخدمة؟',['a231'],'Under supplied youth provision, two working days per month after eligibility; user17 versus source age class must remain attributed. Do not invent totals or disregard favourable terms.'),
]


def chunks():
    return [dict(id=i,article=str(a),page_start=p,page_end=q,section=section,
                 text=f'المادة {a} '+body) for i,a,p,q,section,body in ARTICLES]


def question_cases():
    return [dict(id=i,language='ar',category=kind,question=q,required_units=units,
        supported=bool(units),review_expectation=expectation,human_review='PENDING',
        purpose='ACTUAL_OFFICIAL_ARTICLES_WITH_ASSISTANT_AUTHORED_FRESH_QUESTIONS_NOT_HUMAN_GOLD')
        for i,kind,q,units,expectation in CASES]


def build(directory,source_directory,encoder):
    directory.mkdir(parents=True,exist_ok=False)
    pdf=source_directory/'adala-labour-code-2021.pdf'
    if file_sha(pdf)!=SOURCE_SHA:raise ValueError('Official source snapshot changed')
    source_meta=json.loads((source_directory/'source.json').read_text(encoding='utf8'))
    page_texts=[p.read_text(encoding='utf8') for p in sorted(source_directory.glob('page-*.txt'))]
    extracted='\n\f\n'.join(page_texts)
    rows=chunks();signer=SigningKey.generate();public=bytes(signer.verify_key)
    profile=embedding_profile();ids=[];vectors=[];locations=[];db_path=directory/'knowledge.sqlite'
    with closing(sqlite3.connect(db_path)) as db,db:
        db.executescript((ROOT/'kpack_builder/schema.sql').read_text(encoding='utf8'))
        db.execute('INSERT INTO sources(source_id,title,publisher,canonical_uri,retrieved_at,issued_at,language,document_version,sha256_original,license,redistribution_allowed,source_type,jurisdiction,legal_status,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            ('labour-code-2021','مدونة الشغل - صيغة محينة بتاريخ 9 فبراير 2021','المملكة المغربية - وزارة العدل',SOURCE_URL,
             source_meta['downloaded_utc'][:10],'2003-09-11','ar','Consolidated snapshot 2021-02-09',SOURCE_SHA,
             'Official legislative text: Law2-00 Article8(a); WIPO legislation19766',1,'official-legislative-text','MA','historical',
             'TEST EXCERPTS ONLY, not an official publisher pack or claim of complete current law. Assistant transcription/visual check; whitespace flattened, editorial footnote markers excluded, article headings repeated on continuation chunks. Human/legal review pending.'))
        for index,row in enumerate(rows):
            a=int(row['article']);heading=re.search(r'^المادة\s+'+str(a)+r'\s*$',extracted,re.M)
            next_heading=re.search(r'^المادة\s+'+str(a+1)+r'\s*$',extracted,re.M)
            if not heading or not next_heading:raise ValueError('Article source location not found')
            start,end=heading.start(),next_heading.start()
            if a==14:
                split=extracted.index('لا يمكن أن تتجاوز فترة الاختبار',start,end)
                if row['id']=='a14-cdi':end=split
                else:start=split
            if a==184:
                split=extracted.index('تحدد مدة الشغل العادية في النشاطات الفلاحية',start,end)
                if row['id']=='a184-non-agri':end=split
                else:start=split
            h=sha(row['text'].encode('utf8'));identifier=sha(('labour-code-2021'+row['id']+h).encode())[:24];ids.append(identifier)
            locator=f'المادة {a} - الصفحات {row["page_start"]}-{row["page_end"]} - {row["section"]}'
            embedding_input=document_input('مدونة الشغل',row['section'],row['article'],row['text'])
            token_count=len(encoder.tokenizer.encode(embedding_input,add_special_tokens=True).ids)
            if token_count>profile['max_input_length']:raise ValueError(f'{row["id"]} embedding input exceeds fixed limit: {token_count}')
            db.execute('INSERT INTO chunks(chunk_id,source_id,parent_section_id,title,section,article,locator,canonical_text,search_text,text_sha256,page_start,page_end,character_start,character_end,dense_row) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (identifier,'labour-code-2021',f'article-{a}',f'المادة {a} - {row["section"]}',row['section'],str(a),locator,
                 row['text'],row['text'],h,row['page_start'],row['page_end'],start,end,index))
            for alias in [f'المادة {a}',f'المادة{a}']:
                db.execute('INSERT OR IGNORE INTO aliases VALUES(?,?,?,?,?)',(alias,normalize(alias),'chunk',identifier,'article-number'))
            vectors.append(encoder.encode(embedding_input));locations.append(dict(id=row['id'],article=a,pdf_pages=[row['page_start'],row['page_end']],extracted_character_start=start,extracted_character_end=end,granite_input_tokens=token_count))
        db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    manifest=dict(schema_version='1.1',pack_id='org.packrag.m5.labour-code-article-pilot',name='TEST ONLY: official Arabic Labour Code article excerpts',
        version='0.1.0',release_timestamp='2026-10-24T00:00:00Z',publisher=dict(name='PackRAG EPHEMERAL DEVELOPMENT FIXTURE SIGNER - not Ministry of Justice',key_id=key_id(public)),
        languages=['ar'],jurisdictions=['MA'],domain='law',freshness=dict(update_check_after='2027-01-01',stale_behavior='warn-and-continue'),
        embedding_profile=profile,compatible_retrieval_profile='mobile-v1',generator_compatibility=dict(core_api='1.1',preferred_generator_language='ar',neural_cache_required=False),
        counts=dict(sources=1,chunks=len(rows),relations=0),calibration=dict(status='UNCALIBRATED',dataset_sha256=None,method='candidate-relevance-v1.3',min_agreed_dense_cosine=None,min_dense_only_cosine=None,precision=None,recall=None),
        build=dict(builder_version='m5-labour-article-pilot-1',normalizer_version='1.0.0',chunker_version='visually-checked-article-sections-1',source_manifest_sha256=sha(canonical(rows))),files=[])
    path=directory/'labour-code-articles.kpack'
    write_v11_fixture(path,manifest,{'knowledge.sqlite':db_path.read_bytes(),'dense.kdx':make_kdx(np.asarray(vectors,dtype=np.float32),profile,ids)},signer)
    (directory/'public-key.raw').write_bytes(public)
    return dict(path=path,public=public,ids=ids,rows=rows,locations=locations,extracted_snapshot_sha256=sha(extracted.encode('utf8')))
