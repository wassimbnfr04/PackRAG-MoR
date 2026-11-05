"""Bounded quantity contracts, not semantic entailment or legal approval."""
from dataclasses import asdict,replace
from fractions import Fraction
import re
import unicodedata

from .lang.ar import orthographic,parse_references
from .lang.ar_quantity import Quantity,quantities as arabic_quantities
from .grounded_validation import script_language,numeric_form

_ENG_UNITS={'day':'day','days':'day','month':'month','months':'month','year':'year','years':'year',
            'hour':'hour','hours':'hour','week':'week','weeks':'week','minute':'minute','minutes':'minute','%':'percent'}
_ENG_NUMBERS={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,
              'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,
              'eighteen':18,'nineteen':19,'twenty':20,'thirty':30,'half':Fraction(1,2),'quarter':Fraction(1,4)}
_N=r'[+\-]?[0-9]+(?:\.[0-9]+)?'
_EXPR=re.compile(r'(?<![\w.])(?P<a>'+_N+r')\s*(?P<op>[+*×÷/−-])\s*(?P<b>'+_N+r')\s*=\s*(?P<r>'+_N+r')(?![\w.])')
_REVERSE=re.compile(r'(?<![\w.])(?P<r>'+_N+r')\s*=\s*(?P<a>'+_N+r')\s*(?P<op>[+*×÷/−-])\s*(?P<b>'+_N+r')(?![\w.])')


def quantities(text,*,language=None):
    if language=='fr':
        from .lang.fr_quantity import quantities as french_quantities
        # Keep legacy digit/currency and English-source units for multilingual
        # evidence. The longer French span wins decimal/fraction overlaps.
        pool=sorted((*french_quantities(text),*quantities(text)),key=lambda q:(q.start,-(q.end-q.start)))
        result=[]
        for q in pool:
            if not any(q.start<other.end and other.start<q.end for other in result):result.append(q)
    elif script_language(text)=='ar':
        result=list(arabic_quantities(text))
    else:
        chars=[];offsets=[]
        for i,char in enumerate(text):
            for normalized in numeric_form(char):chars.append(normalized);offsets.append(i)
        normalized_text=''.join(chars)
        pattern=re.compile(r'(?<!\w)('+_N+'|'+ '|'.join(_ENG_NUMBERS)+r')(?:\s*[- ]?\s*(days?|months?|years?|hours?|weeks?|minutes?|%))?(?!\w)',re.I)
        result=[]
        for m in pattern.finditer(normalized_text):
            amount=Fraction(_ENG_NUMBERS[m[1].lower()]) if m[1].lower() in _ENG_NUMBERS else Fraction(m[1])
            start,end=offsets[m.start()],offsets[m.end()-1]+1
            result.append(Quantity(amount.numerator,amount.denominator,_ENG_UNITS.get((m[2] or '').lower()),start,end,text[start:end],False,abs(amount)>10000))
    adjusted=[]
    for q in result:
        left=text[:q.start].rstrip();right=text[q.end:].lstrip()
        currency=left[-1] if left and unicodedata.category(left[-1])=='Sc' else right[0] if right and unicodedata.category(right[0])=='Sc' else None
        adjusted.append(replace(q,unit='currency:'+currency) if currency else q)
    return tuple(adjusted)


def _references(text):
    if script_language(text)=='ar':
        return parse_references(text)
    return ()


def facts(text,*,language=None):
    refs=_references(text)
    return tuple(q for q in quantities(text,language=language) if not any(r.start<=q.start and q.end<=r.end for r in refs))


def user_relation(text,q,*,language=None):
    if language=='fr':
        before=text[max(0,q.start-80):q.start].lower()
        if re.search(r'(?:document|texte|extrait|source|citation).*(?:dit|indique|prévoit|stipule|affirme)',before):return None
        if re.search(r"(?:j'ai|vous avez|vous indiquez avoir|âgé[e]? de|âge (?:est|de)|salarié[e]? a)(?: exactement)?\s*$",before) and q.unit=='year':return 'age'
        if re.search(r"(?:j'ai travaillé|vous avez travaillé|vous indiquez|vous déclarez)(?: pendant)?\s*$",before):return 'work-duration'
        if re.search(r'(?:salarié|salariée|je |vous ).*',before) and q.unit in ('day','month','year') and re.search(r'(?:service|travail)',text[q.end:q.end+60],re.I):return 'work-duration'
        return None
    before=orthographic(text[max(0,q.start-55):q.start])
    if re.search(r'(?:تقول الوثيقة|في النص التالي|النص التالي|اقتباس|document says|following text|quote)',before):
        return None
    if re.search(r'(?:عمري|عمرك|عمره|عمرها|ابلغ|عمر هذا الحدث|your age(?: is)?|i am|aged)\s*$',before):
        return 'age'
    if re.search(r'(?:خدمت|عملت|اشتغلت|مدة عملك|مده عملك|you worked(?: for)?|i worked(?: for)?)\s*$',before):
        return 'work-duration'
    return None


def _rate(text,q,*,language=None):
    if language=='fr':
        found=re.search(r'\bpar\s+(mois|an|année|jour|heure|semaine)\b',text[q.end:q.end+60],re.I)
        if found:
            from .lang.fr_quantity import UNITS
            return UNITS[found[1].lower()]
        return None
    suffix=orthographic(text[q.end:q.end+100])
    pattern=r'(?:عن\s+كل|لكل|per|each)\s+(?:ال)?(شهر|سنة|عام|يوم|ساعة|month|year|day|hour)'
    found=re.search(pattern,suffix)
    if not found:return None
    return {'شهر':'month','سنة':'year','عام':'year','يوم':'day','ساعة':'hour',**{u:u for u in ('month','year','day','hour')}}[found[1]]


def _derived_unit(a,b,op):
    if op in ('+','-','−'):
        return (a['unit'],True) if a['unit']==b['unit'] else (None,False)
    if op in ('*','×'):
        if a['denominator_unit'] and a['denominator_unit']==b['unit']:
            return a['unit'],True
        if b['denominator_unit'] and b['denominator_unit']==a['unit']:
            return b['unit'],True
        if a['unit'] is None:return b['unit'],True
        if b['unit'] is None:return a['unit'],True
        return None,False
    if a['unit']==b['unit']:return None,True
    if b['unit'] is None:return a['unit'],True
    return None,False


def validate_quantities(prose,cited_text,question,*,language=None):
    """Return (reason or None, provenance ledger); never repairs a claim."""
    try:
        source=facts(cited_text,language=language);user=[q for q in facts(question,language=language) if user_relation(question,q,language=language)]
        answer=facts(prose,language=language)
        source_refs={(r.kind,r.identifier) for r in _references(cited_text)}
        if any((r.kind,r.identifier) not in source_refs for r in _references(prose)):
            return 'reference_not_in_cited_units',()
    except ValueError:
        return 'unsupported_reference_or_quantity',()
    if any(q.ambiguous for q in (*source,*answer)):
        return 'ambiguous_quantity',()
    ledger=[];covered=set()
    available=[dict(value=q.value,unit=q.unit,denominator_unit=_rate(cited_text,q,language=language),origin='SOURCE',text=q.text) for q in source]
    available += [dict(value=q.value,unit=q.unit,denominator_unit=None,origin='USER',text=q.text) for q in user]
    normalized=numeric_form(prose)
    expressions=list(_EXPR.finditer(normalized))+list(_REVERSE.finditer(normalized))
    if len(expressions)>8:return 'arithmetic_expression_cap',()
    for expr in expressions:
        a,b,result=(Fraction(expr[name]) for name in ('a','b','r'))
        if max(abs(a),abs(b),abs(result))>1000000:return 'arithmetic_bound',()
        op=expr['op']
        try:
            actual=a+b if op=='+' else a-b if op in ('-','−') else a*b if op in ('*','×') else a/b
        except ZeroDivisionError:
            return 'invalid_arithmetic',()
        if actual!=result:return 'invalid_arithmetic',()
        result_q=next((q for q in answer if q.start<=expr.start('r')<q.end),None)
        possible=[]
        for x in available:
            for y in available:
                if x['value']==a and y['value']==b:
                    unit,valid=_derived_unit(x,y,op)
                    if valid and result_q and result_q.unit==unit:possible.append((x,y,unit))
        if not possible:return 'unsupported_arithmetic_operands_or_units',()
        x,y,unit=possible[0]
        ledger.append(dict(origin='DERIVED',expression=expr[0],numerator=result.numerator,denominator=result.denominator,unit=unit,
                           operands=[dict(origin=v['origin'],text=v['text'],unit=v['unit']) for v in (x,y)]))
        for i,q in enumerate(answer):
            if expr.start()<=q.start<expr.end():covered.add(i)
    for i,q in enumerate(answer):
        if i in covered:continue
        if any(q.value==s.value and q.unit==s.unit for s in source):
            origin='SOURCE'
        elif user_relation(prose,q,language=language) and any(q.value==u.value and q.unit==u.unit and user_relation(prose,q,language=language)==user_relation(question,u,language=language) for u in user):
            origin='USER'
        else:return 'quantity_not_supported_with_unit_or_user_attribution',tuple(ledger)
        ledger.append(dict(origin=origin,numerator=q.numerator,denominator=q.denominator,unit=q.unit,start=q.start,end=q.end,text=q.text))
    # An equality/operator that could not be parsed is never silently accepted.
    if '=' in prose and not expressions:return 'unsupported_arithmetic_syntax',tuple(ledger)
    return None,tuple(ledger)
