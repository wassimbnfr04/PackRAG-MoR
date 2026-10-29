import pytest
from kpack_builder.labour.common import CorpusError,read_jsonl
from kpack_builder.labour.topics import TOPICS,validate_topics
from pathlib import Path


def test_topic_design_is_bounded_and_has_valid_distinct_core_seeds():
    assert len(TOPICS)==58
    for name,start,end,core in TOPICS:
        assert name and start<=end and core and all(start<=n<=end for n in core) and len(core)==len(set(core))


def test_actual_topic_membership_preserves_review_boundary():
    p=Path(__file__).resolve().parents[2]/'corpus/labour-code/extracted'
    rows=read_jsonl(p/'topics.jsonl');articles=read_jsonl(p/'articles_fr.jsonl');validate_topics(rows,articles)
    with pytest.raises(CorpusError,match='REVIEW_BOUNDARY'):
        validate_topics([dict(rows[0],mandatory=True)]+rows[1:],articles)
    with pytest.raises(CorpusError,match='MEMBERS'):
        validate_topics([dict(rows[0],core_articles=[256])]+rows[1:],articles)
