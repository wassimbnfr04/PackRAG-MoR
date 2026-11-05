"""Bounded Arabic quantity parser v1, preserving original spans and ambiguity.

Supports compositional cardinals <=10000, dual measure nouns and explicit
fractions. Not an Arabic semantic parser: unresolved phrases are returned as
ambiguous, never silently trusted. Search/clitic stemming is not used here.
"""
from dataclasses import dataclass
from fractions import Fraction
import re

from .ar import _mapped, orthographic

ID = 'ar-quantity-v1'
_WORDS = {
    'صفر':0, 'واحد':1, 'واحدة':1, 'احد':1, 'احدي':1,
    'اثنان':2, 'اثنين':2, 'اثنتان':2, 'اثنتين':2, 'اثنا':2, 'اثني':2, 'اثنتا':2, 'اثنتي':2,
    'ثلاث':3, 'ثلاثة':3, 'اربع':4, 'اربعة':4, 'خمس':5, 'خمسة':5,
    'ست':6, 'ستة':6, 'سبع':7, 'سبعة':7, 'ثمان':8, 'ثماني':8, 'ثمانية':8,
    'تسع':9, 'تسعة':9, 'عشر':10, 'عشرة':10,
    'عشرون':20, 'عشرين':20, 'ثلاثون':30, 'ثلاثين':30, 'اربعون':40, 'اربعين':40,
    'خمسون':50, 'خمسين':50, 'ستون':60, 'ستين':60, 'سبعون':70, 'سبعين':70,
    'ثمانون':80, 'ثمانين':80, 'تسعون':90, 'تسعين':90,
    'مية':100, 'مائة':100, 'مئة':100, 'مائتان':200, 'مائتين':200, 'مئتان':200, 'مئتين':200,
    'ثلاثمائة':300, 'ثلاثمئة':300, 'اربعمائة':400, 'اربعمئة':400,
    'خمسمائة':500, 'خمسمئة':500, 'ستمائة':600, 'ستمئة':600,
    'سبعمائة':700, 'سبعمئة':700, 'ثمانمائة':800, 'ثمانمئة':800,
    'تسعمائة':900, 'تسعمئة':900, 'الف':1000, 'الفان':2000, 'الفين':2000, 'الاف':1000,
    'نصف':Fraction(1,2), 'نص':Fraction(1,2), 'ربع':Fraction(1,4),
    'الاولي':1, 'الاول':1, 'الثانية':2, 'الثاني':2, 'الثالث':3, 'الثالثة':3,
    'الرابع':4, 'الرابعة':4, 'الخامس':5, 'الخامسة':5, 'السادس':6, 'السادسة':6,
    'السابع':7, 'السابعة':7, 'الثامن':8, 'الثامنة':8, 'التاسع':9, 'التاسعة':9,
    'العاشر':10, 'العاشرة':10,
}
# Accusative one is common in the actual source (يوما واحدا / شهرا واحدا).
# This restores the declared case-variant contract; it is not a legal rule.
_WORDS.update({'واحدا':1,'احدا':1})
_UNITS = {
    'يوم':'day', 'يوما':'day', 'ايام':'day', 'نهار':'day', 'نهارات':'day',
    'شهر':'month', 'شهرا':'month', 'اشهر':'month', 'شهور':'month',
    'سنة':'year', 'سنوات':'year', 'عام':'year', 'عاما':'year', 'اعوام':'year',
    'ساعة':'hour', 'ساعات':'hour', 'اسبوع':'week', 'اسبوعا':'week', 'اسابيع':'week',
    'دقيقة':'minute', 'دقائق':'minute', 'درهم':'MAD', 'دراهم':'MAD', 'درهما':'MAD',
    'بالمائة':'percent', 'بالمئة':'percent', 'المائة':'percent', 'المئة':'percent',
}
_DUALS = {'يومان':'day','يومين':'day','شهران':'month','شهرين':'month',
          'سنتان':'year','سنتين':'year','عامان':'year','عامين':'year',
          'ساعتان':'hour','ساعتين':'hour','اسبوعان':'week','اسبوعين':'week'}
_TOKEN = re.compile(r'[+\-−]?[0-9]+(?:[.٫][0-9]+)?|[\w]+|[%٪]', re.UNICODE)


@dataclass(frozen=True)
class Quantity:
    numerator: int
    denominator: int
    unit: str | None
    start: int
    end: int
    text: str
    dialect: bool = False
    ambiguous: bool = False

    @property
    def value(self):
        return Fraction(self.numerator, self.denominator)


def _word(token):
    value = token
    if value not in _WORDS and value.startswith('و') and value[1:] in _WORDS:
        value = value[1:]
    return value


def _number(token):
    word = _word(token)
    if word in _WORDS:
        return Fraction(_WORDS[word])
    try:
        return Fraction(token.replace('٫','.').replace('−','-'))
    except ValueError:
        return None


def _unit(token):
    return _UNITS.get(_measure(token))


def _measure(token):
    value=token
    if value.removeprefix('ال') not in _UNITS:
        if value[:1] in 'وفبلك' and value[1:].removeprefix('ال') in _UNITS:
            value=value[1:]
    return value.removeprefix('ال')


def quantities(text):
    value, offsets = _mapped(text)
    tokens = list(_TOKEN.finditer(value))
    result, i = [], 0
    while i < len(tokens):
        token = tokens[i]
        word = token[0]
        dual = word.removeprefix('ال') in _DUALS
        implicit = _unit(word) is not None and _measure(word) in ('يوم','يوما','شهر','شهرا','سنة','عام','عاما','ساعة','اسبوع','اسبوعا','نهار')
        amount = Fraction(2) if dual else _number(word)
        unit, dialect, ambiguous = None, word in ('نهار','نص','مية'), False
        end, j = token.end(), i+1
        if dual:
            unit = _DUALS[word.removeprefix('ال')]
        elif amount is None and implicit:
            following_one=j<len(tokens) and tokens[j][0] in _WORDS and _WORDS[tokens[j][0]]==1
            fraction=j<len(tokens) and tokens[j][0] in ('ونصف','ونص','وربع')
            demonstrative=i>0 and tokens[i-1][0] in ('هذا','هذه')
            if following_one or fraction or demonstrative:
                amount,unit=Fraction(1),_unit(word)
                if following_one:
                    end,j=tokens[j].end(),j+1
        if amount is None:
            i += 1
            continue
        # Canonical composition: teens; unit-and-tens; hundreds/thousands.
        while j < len(tokens) and not re.search(r'[^\s]', value[end:tokens[j].start()]):
            next_word = tokens[j][0]
            following = _number(next_word)
            if following is None:
                break
            attached_and = next_word.startswith('و')
            if not attached_and and following == 10 and 1 <= amount <= 9:
                amount += 10
            elif not attached_and and following in (100,1000) and 3 <= amount <= 10:
                amount *= following
            elif attached_and and (following >= 20 and amount < 10 or
                                   amount >= 100 and following < amount or following < 1):
                amount += following
            else:
                break
            dialect |= next_word in ('نص','ونص','مية')
            end, j = tokens[j].end(), j+1
        if unit is None and j < len(tokens):
            measure = tokens[j][0]
            if _unit(measure):
                unit, end, j = _unit(measure), tokens[j].end(), j+1
                dialect |= measure == 'نهار'
            elif measure in ('%','٪'):
                unit, end, j = 'percent', tokens[j].end(), j+1
        if j < len(tokens) and tokens[j][0] in ('ونصف','ونص','وربع') and not value[end:tokens[j].start()].strip():
            amount += Fraction(1,4) if tokens[j][0] == 'وربع' else Fraction(1,2)
            dialect |= tokens[j][0] == 'ونص'
            end, j = tokens[j].end(), j+1
            # يوم ونصف يوم: repeated measure remains part of the same quantity.
            if j < len(tokens) and _unit(tokens[j][0]) == unit:
                end, j = tokens[j].end(), j+1
        if amount > 10000 or amount < -10000:
            ambiguous = True
        # A neighbouring numeric word not consumed means unsupported composition.
        if j < len(tokens) and _number(tokens[j][0]) is not None and not value[end:tokens[j].start()].strip():
            ambiguous = True
        a, b = offsets[token.start()], offsets[end-1]+1
        result.append(Quantity(amount.numerator, amount.denominator, unit, a, b, text[a:b], dialect, ambiguous))
        i = j
    return tuple(result)
