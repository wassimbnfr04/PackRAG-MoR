"""Small JSON protocol. Contract validity never establishes semantic truth."""
from dataclasses import dataclass
import json
import re
import unicodedata

from .config import RuntimeContractError
from .grounded_validation import identifiers,script_language
from .quantity_provenance import validate_quantities


@dataclass(frozen=True)
class QuestionPart:
    id: str
    start: int
    end: int
    text: str


def question_parts(question):
    # Only explicit request boundaries. Keep all original characters, including
    # scenario/preamble; never ask the model to invent or count source spans.
    pattern=r'(?:[،,؛;]\s*(?=(?:ثم\s|وما\s|وكم\s|وهل\s|وكيف\s|ومتى\s|وواش\s|وشحال\s|then\s|and what\s)))|(?:[?؟]\s+(?=(?:ما|كم|هل|كيف|متى|what|how|when)\b))'
    starts=[0]+[m.end() for m in re.finditer(pattern,question,re.I)][:3]
    return tuple(QuestionPart('Q'+str(i+1),a,b,question[a:b])
                 for i,(a,b) in enumerate(zip(starts,starts[1:]+[len(question)])))


def _pairs(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('DUPLICATE_JSON_KEY')
        result[k]=v
    return result


def decode(buffer,truncated):
    if truncated or buffer.count('</think>')!=1:
        raise RuntimeContractError('GENERATION_UNUSABLE')
    final=buffer.split('</think>',1)[1].strip()
    if not final or len(final.encode('utf8'))>32768:
        raise RuntimeContractError('INVALID_STRUCTURED_OUTPUT')
    try:
        obj=json.loads(final,object_pairs_hook=_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('NONFINITE_JSON')))
    except (ValueError,TypeError,RecursionError) as error:
        raise RuntimeContractError('INVALID_STRUCTURED_JSON') from error
    return obj,final


def _ids(values,allowed,nonempty=True):
    if type(values) is not list or len(values)>32 or nonempty and not values or any(type(v) is not str or v not in allowed for v in values):
        raise RuntimeContractError('UNKNOWN_OR_INVALID_EVIDENCE_REFERENCE')
    return tuple(dict.fromkeys(values))


def validate_selection(obj,parts,bundles):
    if type(obj) is not dict or set(obj)!={'selections','missing'}:
        raise RuntimeContractError('INVALID_SELECTION_FIELDS')
    if type(obj['selections']) is not list or len(obj['selections'])>4:
        raise RuntimeContractError('INVALID_SELECTION_COUNT')
    known={p.id for p in parts};allowed={b.id for b in bundles};selected={}
    for row in obj['selections']:
        if type(row) is not dict or set(row)!={'part','ids'} or type(row['part']) is not str or row['part'] not in known or row['part'] in selected:
            raise RuntimeContractError('INVALID_SELECTION_PART')
        selected[row['part']]=_ids(row['ids'],allowed)
    missing=_ids(obj['missing'],known,False)
    if len(missing)!=len(obj['missing']) or set(selected)&set(missing) or set(selected)|set(missing)!=known:
        raise RuntimeContractError('INCOMPLETE_OR_CONFLICTING_QUESTION_COVERAGE')
    return selected,missing


@dataclass(frozen=True)
class StructuredOutput:
    state: str
    text: str | None=None
    citations: tuple=()
    claims: tuple=()
    missing: tuple=()
    reason: str | None=None
    provenance: tuple=()
    bundle_ids: tuple=()


def validate_answer(obj,question,parts,bundles,selection=None):
    if type(obj) is not dict or set(obj)!={'claims','missing'} or type(obj['claims']) is not list or len(obj['claims'])>8:
        raise RuntimeContractError('INVALID_ANSWER_FIELDS')
    known={p.id:p for p in parts};by_id={b.id:b for b in bundles}
    missing=_ids(obj['missing'],known,False)
    if len(missing)!=len(obj['missing']):raise RuntimeContractError('DUPLICATE_MISSING_PART')
    seen=set();citations=[];claims=[];ledger=[];used=[]
    target='ar' if script_language(question)=='ar' else script_language(question)
    for claim in obj['claims']:
        if type(claim) is not dict or set(claim)!={'part','text','ids'} or type(claim['part']) is not str or claim['part'] not in known:
            raise RuntimeContractError('INVALID_CLAIM_FIELDS')
        part=claim['part'];text=claim['text'];ids=_ids(claim['ids'],by_id)
        if part in missing or selection is not None and (part not in selection or not set(ids)<=set(selection[part])):
            raise RuntimeContractError('CLAIM_OUTSIDE_SELECTED_SUPPORT')
        if type(text) is not str or not text.strip() or len(text)>1600:
            raise RuntimeContractError('INVALID_CLAIM_TEXT')
        if any(token in text for token in ('<|','<think>','</think>')) or any(unicodedata.category(c)=='Cf' for c in text):
            raise RuntimeContractError('CONTROL_IN_CLAIM')
        if re.search(r'\[(?:S|U|B|Q)\d+\]|\b(?:ANSWER|GAP|QUOTES|SOURCE|QUOTE_UNITS)\s*:|\b[SUBQ][1-9][0-9]*\b',text):
            raise RuntimeContractError('PROTOCOL_IN_CLAIM')
        if script_language(text)!=target:
            raise RuntimeContractError('CLAIM_LANGUAGE_MISMATCH')
        normalized=lambda s:' '.join(unicodedata.normalize('NFKC',s).split()).strip(' .!?؟')
        if normalized(text)==normalized(known[part].text):
            raise RuntimeContractError('QUESTION_ECHO_NOT_ANSWER')
        support='\n'.join(b.text for bid in ids for b in (by_id[bid],))
        reason,proof=validate_quantities(text,support,question)
        if reason:raise RuntimeContractError(reason)
        if not identifiers(text)<=identifiers(support):raise RuntimeContractError('IDENTIFIER_NOT_SUPPORTED')
        source_ids=tuple(dict.fromkeys(s for bid in ids for s in by_id[bid].sources))
        # Source IDs are rendered solely from the bundle IDs the model emitted.
        claims.append(dict(part=part,text=text,ids=list(ids),sources=list(source_ids)))
        ledger.extend(proof);citations.extend(source_ids);used.extend(ids);seen.add(part)
    if seen&set(missing) or seen|set(missing)!=set(known):
        raise RuntimeContractError('INCOMPLETE_QUESTION_COVERAGE')
    if selection is not None and set(missing)!=set(known)-set(selection):
        raise RuntimeContractError('EXPLANATION_CHANGED_MISSING_PARTS')
    answer='\n'.join(c['text']+' '+''.join('['+s+']' for s in c['sources']) for c in claims)
    if missing:
        # Quote exact user-request fragments as data, not generated legal claims.
        spans='؛ '.join(known[k].text.strip().replace('[','［').replace(']','］') for k in missing)
        gap=('لا تتوفر في المصادر المرفقة إجابة عن هذا الجزء من سؤالك: ' if target=='ar' else
             'The supplied sources do not answer this part of your question: ')+spans
        answer+=(('\n\n' if answer else '')+gap)
    state='ANSWER_PARTIAL' if claims and missing else 'ANSWER_ACCEPTED' if claims else 'INSUFFICIENT_EVIDENCE'
    return StructuredOutput(state,answer,tuple(dict.fromkeys(citations)),tuple(claims),missing,None,tuple(ledger),tuple(dict.fromkeys(used)))


def grammar(parts,bundles,selection=False):
    literal=lambda s:json.dumps(s,ensure_ascii=False)
    q=' | '.join(literal(literal(p.id)) for p in parts)
    b=' | '.join(literal(literal(x.id)) for x in bundles)
    # Free JSON strings: punctuation and Arabic prose are not grammar-clipped.
    rules=[r'ws ::= [ \t\n\r]*',r'string ::= "\"" chars "\""',
           r'chars ::= ([^"\\\x00-\x1f] | "\\" (["\\/bfnrt] | "u" [0-9a-fA-F]{4}))*',
           'qid ::= '+q,'bid ::= '+b,
           'qids ::= "[" ws (qid (ws "," ws qid){0,3})? ws "]"',
           'bids ::= "[" ws bid (ws "," ws bid){0,31} ws "]"']
    if selection:
        rules+=['item ::= "{" ws "\\"part\\"" ws ":" ws qid ws "," ws "\\"ids\\"" ws ":" ws bids ws "}"',
                'items ::= "[" ws (item (ws "," ws item){0,3})? ws "]"',
                'root ::= "</think>" ws "{" ws "\\"selections\\"" ws ":" ws items ws "," ws "\\"missing\\"" ws ":" ws qids ws "}" ws']
    else:
        rules+=['item ::= "{" ws "\\"part\\"" ws ":" ws qid ws "," ws "\\"text\\"" ws ":" ws string ws "," ws "\\"ids\\"" ws ":" ws bids ws "}"',
                'items ::= "[" ws (item (ws "," ws item){0,7})? ws "]"',
                'root ::= "</think>" ws "{" ws "\\"claims\\"" ws ":" ws items ws "," ws "\\"missing\\"" ws ":" ws qids ws "}" ws']
    return '\n'.join(rules)+'\n'
