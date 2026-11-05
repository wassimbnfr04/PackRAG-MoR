"""Bounded French quantity recognition; no legal rules or entailment claim."""
from fractions import Fraction
import re
from .ar_quantity import Quantity

UNITS={'jour':'day','jours':'day','mois':'month','an':'year','ans':'year','année':'year','années':'year',
    'heure':'hour','heures':'hour','semaine':'week','semaines':'week','minute':'minute','minutes':'minute',
    'fois':'count','%':'percent','pour cent':'percent'}
SMALL='zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize'.split()
WORDS={word:i for i,word in enumerate(SMALL)};WORDS.update(une=1,zero=0)
for value in range(17,100):
    if value<20:name='dix-'+SMALL[value-10]
    elif value<70:
        tens={20:'vingt',30:'trente',40:'quarante',50:'cinquante',60:'soixante'}[value//10*10]
        name=tens if value%10==0 else tens+(' et un' if value%10==1 else '-'+SMALL[value%10])
    elif value<80:name='soixante et onze' if value==71 else 'soixante-'+next(k for k,v in WORDS.items() if v==value-60)
    else:name='quatre-vingts' if value==80 else 'quatre-vingt-'+next(k for k,v in WORDS.items() if v==value-80)
    WORDS[name]=value
_WORD_PATTERN='|'.join(re.escape(k).replace(r'\ ',r'[\s-]+').replace(r'\-',r'[\s-]+') for k in sorted(WORDS,key=len,reverse=True))
_UNIT_PATTERN='|'.join(re.escape(k) for k in sorted(UNITS,key=len,reverse=True))
_NUMBER=r'[+-]?(?:[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+|[0-9]+)(?:[.,][0-9]+)?'
_HALF=re.compile(r'(?<!\w)(?:un|une)\s+demi[ -]+('+_UNIT_PATTERN+r')(?!\w)',re.I)
_VALUE=re.compile(r'(?<!\w)(?P<number>'+_NUMBER+'|'+_WORD_PATTERN+r')(?:\s+(?:seul|seule)\s+|\s*[ -]?\s*)(?P<unit>'+_UNIT_PATTERN+r')?(?P<half>\s+et\s+demi(?:e)?)?(?!\w)',re.I)


def quantities(text):
    result=[];occupied=[]
    for match in _HALF.finditer(text):
        result.append(Quantity(1,2,UNITS[match[1].lower()],match.start(),match.end(),match[0],False,False));occupied.append(match.span())
    for match in _VALUE.finditer(text):
        if any(a<=match.start()<b for a,b in occupied):continue
        spelling=match['number'].lower();key=re.sub(r'[\s-]+',' ',spelling)
        word_value=next((v for k,v in WORDS.items() if re.sub(r'[\s-]+',' ',k)==key),None)
        if word_value is not None:
            if spelling in ('un','une') and not match['unit']:continue
            value=Fraction(word_value)
        else:value=Fraction(re.sub(r'[ \u00a0\u202f]','',spelling).replace(',','.'))
        if match['half']:value+=Fraction(1,2)
        result.append(Quantity(value.numerator,value.denominator,UNITS.get((match['unit'] or '').lower()),
            match.start(),match.end(),match[0],False,abs(value)>10000))
    return tuple(sorted(result,key=lambda q:q.start))
