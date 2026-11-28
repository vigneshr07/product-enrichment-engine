"""Evidence check: does the model's quote really appear in the source text?

Spec rule 1. Loosened only for spaces/line breaks and upper or lower case.
"""

import re


def _squash(text):
    return re.sub(r"\s+", " ", text or "").strip().lower()


def evidence_found(quote, source_text):
    quote = _squash(quote)
    if not quote:
        return False   # no quote means no evidence
    return quote in _squash(source_text)
