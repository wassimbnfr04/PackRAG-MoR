"""Buffered structural validation. Citation syntax alone does not prove factual support."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidatedOutput:
    state: str
    text: str | None
    citations: tuple[str, ...] = ()
    reason: str | None = None


def validate_output(buffer: str, supplied: set[str], *, truncated: bool = False,nonclaim_paragraph=None) -> ValidatedOutput:
    if truncated or buffer.count("</think>") != 1:
        return ValidatedOutput("GENERATION_UNUSABLE", None, reason="unfinished_reasoning_or_truncated")
    final = buffer.split("</think>", 1)[1].strip()
    return validate_final(final,supplied,nonclaim_paragraph=nonclaim_paragraph)


def validate_final(final: str,supplied: set[str],*,truncated=False,nonclaim_paragraph=None) -> ValidatedOutput:
    """Validate an already separated final, without inventing a reasoning token.

    Production callers must separately establish their model's emission contract.
    The LFM buffer entry point above still requires one real closing delimiter.
    """
    if truncated:return ValidatedOutput('GENERATION_UNUSABLE',None,reason='unfinished_reasoning_or_truncated')
    if not final or any(tag in final for tag in ('<think>','</think>','<|')):
        return ValidatedOutput("GENERATION_UNUSABLE", None, reason="empty_or_malformed_final")
    if final == "INSUFFICIENT_EVIDENCE":
        return ValidatedOutput("INSUFFICIENT_EVIDENCE", None)
    citations = re.findall(r"\[S[^\]\n]*\]", final)
    ids = tuple(dict.fromkeys(value[1:-1] for value in citations))
    if not ids or any(not re.fullmatch(r"S[1-9]\d*", value) or value not in supplied for value in ids):
        return ValidatedOutput("OUTPUT_REJECTED", None, reason="missing_or_unknown_citation")
    if "[S" in re.sub(r"\[S[1-9]\d*\]", "", final):
        return ValidatedOutput("OUTPUT_REJECTED", None, reason="malformed_citation")
    # Conservative structural rule: each nonempty paragraph must contain a supplied
    # citation. No automated assertion of semantic entailment or support is made.
    if any(not re.search(r"\[S[1-9]\d*\]", paragraph) and not (nonclaim_paragraph is not None and nonclaim_paragraph(paragraph))
           for paragraph in re.split(r"\n\s*\n", final)):
        return ValidatedOutput("OUTPUT_REJECTED", None, reason="uncited_paragraph")
    return ValidatedOutput("ANSWER_ACCEPTED", final, ids)
