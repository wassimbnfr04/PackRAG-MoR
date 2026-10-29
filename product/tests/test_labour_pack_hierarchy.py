import pytest
from kpack_builder.labour.common import CorpusError
from kpack_builder.labour.hierarchy import append_fragment,derive_hierarchy,load_ar_crosscheck


def lines(*texts):
    return [dict(text=t,page=1,line=i,y=700-i*20,page_height=842,sizes=[15 if t.startswith('Article') else 16]) for i,t in enumerate(texts,1)]


def test_hierarchy_continuations_nesting_and_exact_single_assignment():
    data=lines('Livre premier : Conventions','Titre premier : Contrats',
        'Chapitre I : Formation','et conditions','Article premier','Body.',
        'Section I : Conditions','Article 2','Body.','Chapitre II : Rupture','Article 3','Body.')
    nodes,rows=derive_hierarchy(data,article_count=3)
    assert [r['article'] for r in rows]==[1,2,3]
    assert nodes[2]['label']=='Chapitre I : Formation et conditions'
    assert nodes[2]['first_article']==1 and nodes[2]['last_article']==2
    assert rows[1]['leaf_node_id']==nodes[3]['id']
    assert rows[2]['hierarchy_path'][-1]==nodes[4]['id'] and nodes[3]['id'] not in rows[2]['hierarchy_path']


def test_body_references_do_not_become_article_headings():
    data=lines('Livre premier : Code','Article premier','Article 9','More body.','Article 2')
    data[2]['sizes']=[14.04]
    _,rows=derive_hierarchy(data,article_count=2)
    assert len(rows)==2


def test_missing_or_duplicate_article_labels_fail():
    with pytest.raises(CorpusError,match='PDF_ARTICLE_SEQUENCE'):
        derive_hierarchy(lines('Livre premier : Code','Article premier','Article 3'),article_count=3)
    with pytest.raises(CorpusError,match='HIERARCHY_ARTICLE_COVERAGE'):
        derive_hierarchy(lines('Livre premier : Code','Article premier'),article_count=2)


def test_subsections_are_retained_as_explicit_source_structure():
    nodes,rows=derive_hierarchy(lines('Livre premier : Code','Titre I : Work','Section I : Election',
        'Sous-section I : Listes','Article premier','Sous-section II : Candidatures','Article 2'),article_count=2)
    assert nodes[-1]['level']==4 and rows[0]['leaf_node_id']!=rows[1]['leaf_node_id']


def test_body_font_label_requires_provenance_page_and_expected_sequence():
    data=lines('Livre premier : Code','Article premier','Article 2','Article 3')
    data[2]['sizes']=[14.04]
    with pytest.raises(CorpusError,match='PDF_ARTICLE_SEQUENCE'):
        derive_hierarchy(data,article_count=3)
    _,rows=derive_hierarchy(data,article_count=3,article_pages={2:[1,1]})
    assert rows[1]['typography_review'].startswith('BODY_FONT_LABEL')
    with pytest.raises(CorpusError,match='PDF_ARTICLE_SEQUENCE'):
        derive_hierarchy(data,article_count=3,article_pages={2:[2,2]})


def test_operative_label_without_space_is_retained_verbatim():
    _,rows=derive_hierarchy(lines('Livre premier : Code','Article premier','Article2'),article_count=2)
    assert rows[1]['pdf_article_label']=='Article2'


def test_inline_book_and_title_references_do_not_mutate_hierarchy():
    nodes,rows=derive_hierarchy(lines('Livre II: Conditions','Titre I: General',
        'Article premier','livre II de la présente loi.','Article 2',
        'titre I du livre III de la présente loi.','Article 3'),article_count=3)
    assert len(nodes)==2 and nodes[0]['last_article']==3
    assert len({r['leaf_node_id'] for r in rows})==1


def test_pdf_whitespace_runs_are_kept_without_footnote_content():
    pieces=[];sizes=[];ys=[]
    for text,size in [('Des',16),(' ',12),('garanties',16),('footnote',10)]:
        append_fragment(pieces,sizes,ys,text,size,700)
    assert ''.join(pieces)=='Des garanties' and sizes==[16,16]


def test_french_build_does_not_read_archival_arabic_without_explicit_flag(tmp_path):
    missing=tmp_path/'no-arabic-corpus.json'
    assert load_ar_crosscheck(missing)==[]
    with pytest.raises(FileNotFoundError):load_ar_crosscheck(missing,True)
