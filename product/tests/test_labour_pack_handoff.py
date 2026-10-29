import json
from html.parser import HTMLParser
from pathlib import Path
from kpack_builder.labour.handoff import readable_prose,FIELD_WHY


def test_prose_spacing_cannot_rewrite_code_json_or_canonical_quotes():
    page='<html><p>600units</p><pre>600units</pre><code>L2b</code><script type="application/json">{"text":"600units"}</script></html>'
    result=readable_prose(page)
    assert '<p>600 units</p>' in result and '<pre>600units</pre>' in result
    assert '{"text":"600units"}' in result and '<code>L2b</code>' in result


def test_readable_profile_labels_preserve_exact_filter_values():
    result=readable_prose('<select><option value="L4combined">L4combined</option></select>')
    assert 'value="L4combined"' in result and '>L4 combined<' in result


def test_public_sql_fields_have_concrete_learning_descriptions():
    import sqlite3
    from kpack_builder.labour.enriched import schema_sql
    with sqlite3.connect(':memory:') as db:
        db.executescript(schema_sql())
        for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'chunks_fts_%'"):
            assert all(row[1] in FIELD_WHY for row in db.execute('PRAGMA table_info('+name+')'))
