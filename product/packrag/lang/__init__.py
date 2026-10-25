"""Opt-in, versioned language helpers. Canonical text is never normalized here."""
from . import ar


def for_tag(tag):
    if not isinstance(tag, str) or tag.lower().split('-')[0] != 'ar':
        raise ValueError('UNSUPPORTED_LANGUAGE_MODULE')
    return ar
