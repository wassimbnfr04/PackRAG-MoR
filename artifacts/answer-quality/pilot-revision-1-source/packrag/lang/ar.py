"""Arabic search/reference helpers v1; quantity parsing is a separate module.

Ta marbuta remains ة: equating it to ه erases distinctions. Search fields contain
both surface and guarded light-clitic forms, not roots. Ambiguous و/ف stripping
can produce false terms (e.g. وفاء); surface terms remain and calibration must
measure its effect. b/l/k strip only before a definite article. No canonical edit.
"""
from dataclasses import dataclass
import re
import unicodedata

from ..query_unicode import nfkc, word_terms

ID = 'ar-norm-v1'
_TRANSLATE = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ى': 'ي'})


def orthographic(text):
    value = nfkc(text).translate(_TRANSLATE)
    return ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                   for c in value if c != 'ـ' and not
                   (0x0610 <= ord(c) <= 0x061a or 0x064b <= ord(c) <= 0x065f
                    or ord(c) == 0x0670 or 0x06d6 <= ord(c) <= 0x06ed)).lower()


def light_form(word):
    value = word
    if len(value) >= 5 and value[0] in 'وف':
        value = value[1:]
    if value.startswith('لل') and len(value) >= 5:
        value = value[2:]
    else:
        if len(value) >= 6 and value[0] in 'بلك' and value[1:3] == 'ال':
            value = value[1:]
        if value.startswith('ال') and len(value) >= 5:
            value = value[2:]
    return value if len(value) >= 3 else word


def search_terms(text, *, morphology=True):
    words = word_terms(orthographic(text))
    return tuple(sorted(set(words) | ({light_form(w) for w in words} if morphology else set())))


def search_text(text, *, morphology=True):
    return ' '.join(search_terms(text, morphology=morphology))


@dataclass(frozen=True)
class Reference:
    kind: str
    identifier: str
    start: int
    end: int
    text: str


def _mapped(text):
    chars, offsets = [], []
    for i, char in enumerate(text):
        for normalized in orthographic(char):
            chars.append(normalized)
            offsets.append(i)
    return ''.join(chars), offsets


_ARTICLE = r'(?<!\w)(?:[وفبلك]{0,3})?(?:ال|لل)?(?:مادة|مادتين|مادتان|مواد)\s*'
_NUMBER = r'[0-9]+(?:\s*[-–]\s*[0-9]+|\s+مكرر(?:ة)?)?'
_REFERENCES = re.compile(_ARTICLE + r'(?P<body>(?:من\s+)?'+_NUMBER+
                         r'(?:\s+(?:الي|حتي)\s+'+_NUMBER+r'|\s*(?:[،,]|و)\s*'+_NUMBER+r')*)')


def parse_references(text):
    value, offsets = _mapped(text)
    result = []
    def add(kind, identifier, start, end):
        a, b = offsets[start], offsets[end-1]+1
        ref = Reference(kind, identifier, a, b, text[a:b])
        if ref not in result:
            result.append(ref)
    for match in _REFERENCES.finditer(value):
        body = match['body']
        numbers = list(re.finditer(_NUMBER, body))
        if re.search(r'\b(?:الي|حتي)\b', body):
            if len(numbers) != 2 or not all(n[0].isdigit() for n in numbers):
                raise ValueError('AMBIGUOUS_REFERENCE_RANGE')
            lo, hi = (int(n[0]) for n in numbers)
            if not 1 <= lo <= hi or hi-lo >= 100:
                raise ValueError('INVALID_REFERENCE_RANGE')
            for n in range(lo, hi+1):
                add('article', str(n), match.start(), match.end())
        else:
            for number in numbers:
                identifier = re.sub(r'\s*[-–]\s*', '-', number[0])
                identifier = re.sub(r'\s+', ' ', identifier)
                if int(re.match(r'\d+', identifier)[0]) < 1:
                    raise ValueError('INVALID_REFERENCE_NUMBER')
                add('article', identifier, match.start(), match.start('body')+number.end())
    for match in re.finditer(r'(?<!\w)(?:[وفبلك]{0,3})?(?:ال)?قانون\s+(?:رقم\s*)?([0-9]+[.][0-9]+)(?!\w)', value):
        add('instrument', match[1], match.start(), match.end())
    return tuple(result)
