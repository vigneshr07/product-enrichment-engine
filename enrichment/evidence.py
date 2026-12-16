"""Evidence check: does the model's quote really appear in the source text?

Spec rule 1. Loosened only for spaces/line breaks, upper or lower case, and
typographic look-alikes (curly vs straight quotes, long vs short dashes),
which models routinely swap. Words and numbers must still match exactly.

4b (VR, 2026-12-15): label separators (colon, bullet, pipe) count as a space. A spec
table cell break becomes a line break in the text, and models write "Case Color: Raven
black" for "Case Color / Raven black". Quote marks are NOT ignored: an inch mark carries
meaning. extended_quote(): a quote cut off just before its unit ("Diagonal 21.5" on a page
saying 'Diagonal 21.5", 54.6cm') may run on to the next comma, semicolon or line break.
"""

import re

from enrichment import fixes

LOOK_ALIKES = str.maketrans({"”": '"', "“": '"', "″": '"', "’": "'", "‘": "'",
                             "′": "'", "–": "-", "—": "-", " ": " "})


def _squash(text):
    text = (text or "").translate(LOOK_ALIKES)
    return re.sub(r"\s+", " ", text).strip().lower()


SEPARATORS = r"[\s:•|]+"   # spaces and label separators
RUN_ON = 12                 # extended_quote: at most this many characters after the quote


def locate(quote, source_text):
    """The match of the quote in the source text (separators loosened), or None."""
    parts = [p for p in re.split(SEPARATORS, (quote or "").translate(LOOK_ALIKES)) if p]
    if not parts:
        return None   # no quote means no evidence
    pattern = SEPARATORS.join(map(re.escape, parts))
    if fixes.on("quote_spaces"):
        # D92 finding 6: IKEA writes '35 3/8 ")', the model '35 3/8")': spaces next to quote
        # marks and brackets don't change what is said, so they may be there or not
        pattern = SEPARATORS.join(_loose(p) for p in parts)
    return re.search(pattern, (source_text or "").translate(LOOK_ALIKES), re.I)


def _loose(part):
    out = ""
    for ch in part:
        out += (r"\s*" + re.escape(ch) + r"\s*") if ch in "\"'()[]/" else re.escape(ch)
    return out


def evidence_found(quote, source_text):
    return locate(quote, source_text) is not None


def extended_quote(quote, source_text):
    """The quote as written in the source, run on to the next comma, semicolon or line break
    (at most RUN_ON characters). The quote itself if it is not found."""
    match = locate(quote, source_text)
    if not match:
        return quote
    text = (source_text or "").translate(LOOK_ALIKES)
    tail = re.split(r"[,;\n]", text[match.end(): match.end() + RUN_ON], maxsplit=1)[0]
    return text[match.start(): match.end()] + tail
