"""Evidence check: does the model's quote really appear in the source text?

Spec rule 1. Loosened only for spaces/line breaks, upper or lower case, and
typographic look-alikes (curly vs straight quotes, long vs short dashes),
which models routinely swap. Words and numbers must still match exactly.
"""

import re

LOOK_ALIKES = str.maketrans({"”": '"', "“": '"', "″": '"', "’": "'", "‘": "'",
                             "′": "'", "–": "-", "—": "-", " ": " "})


def _squash(text):
    text = (text or "").translate(LOOK_ALIKES)
    return re.sub(r"\s+", " ", text).strip().lower()


def evidence_found(quote, source_text):
    quote = _squash(quote)
    if not quote:
        return False   # no quote means no evidence
    return quote in _squash(source_text)
