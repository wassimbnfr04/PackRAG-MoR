"""Conservative parent completion from the already admitted retrieval pool only.

Never graph-retrieve a discarded row or infer document order from dense_row.
Completeness is relative to signed declared parent metadata, not a whole manual.
"""
from dataclasses import dataclass, replace
from .evidence import own


@dataclass(frozen=True)
class ParentGroup:
    key: tuple
    rows: tuple


@dataclass(frozen=True)
class ParentDecision:
    root: str
    state: str
    members: tuple[str, ...] = ()


def group_key(identity, row):
    article, section = row.get('article'), row.get('parent_section_id')
    article = article if isinstance(article, str) and article.strip() else None
    section = section if isinstance(section, str) and section.strip() else None
    parent = ('article', article) if article is not None else (
        ('section', section) if section is not None else None)
    if parent is None:
        return None
    return tuple(identity), row['source_id'], row['sha256_original'], parent


def capture_groups(candidates):
    groups = {}
    for item in candidates:
        key = group_key(item.pack.identity, item.chunk)
        if key is not None and key not in groups:
            rows = tuple(own(row) for row in item.pack.chunks if group_key(item.pack.identity, row) == key)
            groups[key] = ParentGroup(key, rows)
    return tuple(groups.values())


def expand(selected, candidates, groups, measure, *, chunk_cap, evidence_cap, prefill_cap):
    """Try an atomic full group; otherwise retain selected evidence and mark partial."""
    by_key = {group_key(item.pack.identity, item.chunk): group for group in groups for item in candidates
              if group_key(item.pack.identity, item.chunk) == group.key}
    available = {(item.pack.identity, item.chunk['chunk_id']): item for item in candidates}
    selected = [replace(item, parent_scope='partial') for item in selected]
    decisions, processed = [], set()
    for root in tuple(selected):
        key = group_key(root.pack.identity, root.chunk)
        if key is None:
            decisions.append(ParentDecision(root.origin_key, 'NO_PARENT_METADATA'))
            continue
        if key in processed:
            continue
        processed.add(key)
        group = by_key[key]
        rows = group.rows
        if not rows or any(row.get('character_start') is None or row.get('character_end') is None for row in rows):
            decisions.append(ParentDecision(root.origin_key, 'UNKNOWN_DOCUMENT_ORDER'))
            continue
        rows = sorted(rows, key=lambda row: (row['character_start'], row['chunk_id']))
        if any(a['character_end'] > b['character_start'] for a, b in zip(rows, rows[1:])):
            decisions.append(ParentDecision(root.origin_key, 'OVERLAPPING_DOCUMENT_OFFSETS'))
            continue
        members = [available.get((root.pack.identity, row['chunk_id'])) for row in rows]
        if any(item is None or item.chunk != row for item, row in zip(members, rows)):
            decisions.append(ParentDecision(root.origin_key, 'PARENT_MEMBER_NOT_ADMITTED'))
            continue
        if any(not conflict.resolved for item in members for conflict in item.conflicts):
            decisions.append(ParentDecision(root.origin_key, 'UNRESOLVED_PARENT_CONFLICT'))
            continue
        members = [replace(item, parent_scope='complete-declared-parent') for item in members]
        trial, emitted = [], False
        for item in selected:
            if group_key(item.pack.identity, item.chunk) == key:
                if not emitted:
                    trial.extend(members); emitted = True
            else:
                trial.append(item)
        cost = measure(trial) if len(trial) <= chunk_cap else None
        if cost is None or cost[0] > evidence_cap or cost[1] > prefill_cap:
            decisions.append(ParentDecision(root.origin_key, 'PARENT_OVER_BUDGET'))
            continue
        selected = trial
        decisions.append(ParentDecision(root.origin_key, 'COMPLETE_DECLARED_PARENT', tuple(item.origin_key for item in members)))
    return tuple(selected), tuple(decisions)
