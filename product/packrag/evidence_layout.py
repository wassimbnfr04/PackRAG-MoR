"""Optional complete, span-verified unit layout; no facts or source words are added."""
from dataclasses import dataclass
from hashlib import sha256
from .config import RuntimeContractError


def fingerprint(text):return sha256(text.encode('utf8')).hexdigest()
def letters(text):return ''.join(c for c in text if not c.isspace())


@dataclass(frozen=True)
class UnitLayout:
    text: str
    canonical_sha256: str
    rendered_sha256: str
    spans: tuple
    applied: bool


def render_unit_layout(canonical,units):
    """Separate complete annotated spans; unannotated input retains its full text.

    Annotations must cover every non-whitespace source character in source order.
    Splitting words, dropping a qualification and overlapping spans are errors.
    This view makes no claim that annotations reconstruct original PDF paragraphs.
    """
    if not units:return UnitLayout(canonical,fingerprint(canonical),fingerprint(canonical),(),False)
    ordered=sorted(units,key=lambda u:u.start);cursor=0;pieces=[];spans=[]
    for unit in ordered:
        start,end=unit.start,unit.end
        if type(start) is not int or type(end) is not int or not cursor<=start<end<=len(canonical):
            raise RuntimeContractError('INVALID_UNIT_LAYOUT_SPAN')
        if canonical[cursor:start].strip() or canonical[start:end]!=unit.text or fingerprint(unit.text)!=unit.text_sha256:
            raise RuntimeContractError('UNIT_LAYOUT_SOURCE_MISMATCH')
        for boundary in (start,end):
            if 0<boundary<len(canonical) and canonical[boundary-1].isalnum() and canonical[boundary].isalnum():
                raise RuntimeContractError('UNIT_LAYOUT_SPLITS_WORD')
        pieces.append(unit.text.strip());spans.append((unit.id,start,end,unit.text_sha256));cursor=end
    rendered='\n\n'.join(piece for piece in pieces if piece)
    if canonical[cursor:].strip() or letters(rendered)!=letters(canonical):
        raise RuntimeContractError('INCOMPLETE_UNIT_LAYOUT')
    return UnitLayout(rendered,fingerprint(canonical),fingerprint(rendered),tuple(spans),True)
