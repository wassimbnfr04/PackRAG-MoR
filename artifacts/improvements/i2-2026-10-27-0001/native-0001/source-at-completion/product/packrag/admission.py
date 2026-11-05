"""Versioned candidate admission; companions retain their own relevance flags."""
from enum import Enum
from .config import RuntimeContractError


class AdmissionProfile(Enum):
    LEGACY = 'candidate-admission-v1'
    FOCUSED = 'candidate-admission-v2'


def focused_keys(items):
    """Items are (key, canonical-pair, relevant, required-pairs), in pool order.

    Only declared relationships extend positively admitted roots. This cannot
    invent evidence or infer semantic qualifications. Input is already bounded
    by the retrieval pool; cycles terminate and missing companions reject.
    """
    by_key = {key: (pair, relevant, required) for key, pair, relevant, required in items}
    if len(by_key) != len(items):
        raise RuntimeContractError('INVALID_ADMISSION_POOL')
    canonical = {}
    for key, pair, _, _ in items:
        canonical.setdefault(pair, key)
    pending = [key for key, _, relevant, _ in items if relevant]
    admitted = set()
    while pending:
        key = pending.pop()
        if key in admitted:
            continue
        admitted.add(key)
        for pair in by_key[key][2]:
            companion = canonical.get(pair)
            if companion is None:
                raise RuntimeContractError('INCOMPLETE_LEGAL_CONFLICT_EVIDENCE')
            pending.append(companion)
    return tuple(key for key, *_ in items if key in admitted)


def focused_candidates(candidates):
    rows = [(item.origin_key, (item.chunk['sha256_original'], item.chunk['text_sha256']),
             item.relevant, tuple(dict.fromkeys(pair for decision in item.conflicts for pair in decision.required)))
            for item in candidates]
    keys = set(focused_keys(rows))
    return [item for item in candidates if item.origin_key in keys]
