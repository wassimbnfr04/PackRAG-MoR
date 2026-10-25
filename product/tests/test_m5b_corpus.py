"""Source boundary/offset contracts before full PDF extraction."""
from scripts.m5b_labour_corpus import parse_snapshot,sha,body_fragment,footnote_rule


def test_article_body_hierarchy_paragraphs_and_cross_page_offsets():
    text='الكتاب الأول: الشغل\nالمادة 1\nهذا نص المادة الأولى.\n- شرط أول؛\n\f\n- شرط ثان.\nالباب الأول: أحكام\nالمادة 2\nهذا نص ثان.\n'
    split=text.index('\f')
    rows=parse_snapshot(text,[dict(page=1,start=0,end=split),dict(page=2,start=split+1,end=len(text))])
    assert [r['id'] for r in rows]==['1','2']
    assert rows[0]['page_start']==1 and rows[0]['page_end']==2
    assert 'الباب' not in rows[0]['text']
    assert rows[1]['hierarchy']['الباب']=='الباب الأول: أحكام'
    assert rows[0]['text_sha256']==sha(rows[0]['text'].encode('utf8'))
    assert len(rows[0]['paragraphs'])==3
    for row in rows:
        assert all(row['start']<=p['start']<p['end']<=row['end'] for p in row['paragraphs'])
        assert row['verification']=='UNREVIEWED_EXTRACTION'


def test_inline_reference_is_not_a_heading_and_suffix_preserved():
    text='المادة 1\nتحيل إلى\nالمادة 2 أعلاه ولا تنشئ مادة جديدة.\nالمادة 2 مكرر\nنص المادة المكررة.\n'
    rows=parse_snapshot(text,[dict(page=1,start=0,end=len(text))])
    assert [r['id'] for r in rows]==['1','2 مكرر']
    assert 'المادة 2 أعلاه' in rows[0]['text']


def test_font_size_alone_cannot_remove_small_operative_headings():
    assert body_fragment(12.96,444.29,150)
    assert not body_fragment(12.96,120,150)
    assert not body_fragment(10.56,500,150)
    assert not body_fragment(15.96,43,50)


def test_actual_footnote_rule_geometry_does_not_confuse_table_borders():
    assert footnote_rule(dict(x0=380.47,x1=524.49,top=666.7,bottom=667.3),595.28)
    assert not footnote_rule(dict(x0=298.01,x1=435.31,top=327.41,bottom=328.01),595.28)
