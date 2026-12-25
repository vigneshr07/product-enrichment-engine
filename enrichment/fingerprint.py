"""Is this page surely our exact product? A checklist from the seller's title (Phase 6, D113, VR).

The match score (matching.py) says how alike a page and our title are; it picks pages. This
says whether the page may settle a disagreement between pages (D111). It is not a hash: each
item is compared on its own, and wording may differ.

  brand   on the page
  id      a barcode or model number the seller gave, or a code in the title. Found: that settles
          it. A near copy of our code, or only other barcodes: not surely ours.
  name    without an id, the title's product words must be there (weighted by rarity, 80%),
          also a lone capital letter ("Uniqlo U")
  size    a size or count in the title and another one in the page's name: not ours
  extra   the page's name says "with doors" and our title doesn't: another version
  version the page's name says youth, long sleeve or G5400 and our title says men's, short sleeve
          or G5000: another version, even if our number is somewhere on the page (D122)

Color and material are left out on purpose: another color has the same specs, and a different
material on the page may be the very thing we are here to find out.
Import this module only after the category is set, like steps.py.
"""

import re

from enrichment import fixes
from enrichment import matching as mt
from enrichment.category import CATEGORY
from enrichment.compare import SMALL, TOLERANCE, same_value
from enrichment.library import squash
from enrichment.normalize import normalize

NAME_SHARE = 0.8     # share of the title's product words the page must have, by rarity
SIZE = re.compile(r"\d+(?:[.,]\d+)?(?:\s*[x\u00d7]\s*\d+(?:[.,]\d+)?)+")
BARCODE = re.compile(r'"gtin(?:8|12|13|14)?"\s*:\s*"?0*(\d{7,14})')
WITH = re.compile(r"\bwith\s+((?:[\w\-]+\s*){1,3})", re.I)
SMALL_WORDS = {"and", "or", "a", "an", "the", "of", "in", "for", "x"}


def _words(text):
    """Every word, also the halves of joined ones ("PRO-80" is pro80, pro and 80), without a plural s."""
    whole = set(mt.tokens(text)) | set(mt.tokens(re.sub(r"[-/_.+]", " ", text or "")))
    return whole | {w[:-1] for w in whole if len(w) > 3 and w.endswith("s")}


def _in(word, words):
    return mt._has(word, words) or (len(word) > 3 and word.endswith("s") and word[:-1] in words)


def ids(row):
    """Codes that name the product: the given model number (even a short one, "K87") and the
    title's codes. A size ("77x147") is not a code."""
    given = squash(row.get("model_number") or "")
    codes = [squash(c) for c in mt.real_codes(row)] + ([given] if len(given) >= 3 else [])
    return [c for c in dict.fromkeys(codes) if c and not re.fullmatch(r"\d+(x\d+)+(cm|mm|in)?", c)]


def id_found(row, text):
    """One of our ids is in this text, whole; "Z23n G2" may be written with or without the space."""
    words = _words(text)
    spaced = [c for c in mt.real_codes(row) if " " in c]
    return any(mt._has(c, words) for c in ids(row)) or \
        any(re.search(r"\b" + r"[\s\-]*".join(map(re.escape, c.split())) + r"\b", text, re.I) for c in spaced)


def result_has_id(row, title, url):
    """A search result that names our exact model number, in its title or web address (D117). The
    number the seller gave decides when there is one: "M70F" is a whole series, LS43FM702UUXEN is ours."""
    given = squash(row.get("model_number") or "")
    text = f"{title} {re.sub(r'[/?=&%_]+', ' ', url)}"
    return mt._has(given, _words(text)) if len(given) >= 3 else id_found(row, text)


LONE = re.compile(r"(?<![\w'\u2019&.-])[B-Z](?![\w'\u2019&.-])")   # the U in "Uniqlo U", not in "U.S."


def _sizes(text):
    return [sorted(float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", s)) for s in SIZE.findall(text)]


def _same_size(a, b):
    return len(a) == len(b) and all(abs(x - y) <= max(SMALL, TOLERANCE * max(x, y)) for x, y in zip(a, b))


def other_size(title, name):
    """A size or count in the page's name that contradicts the title's, or ""."""
    ours, theirs = _sizes(title), _sizes(name)
    alike = [s for s in theirs if any(len(s) == len(o) for o in ours)]
    if alike and not any(_same_size(o, s) for o in ours for s in alike):
        return "x".join(f"{n:g}" for n in alike[0])
    for field, spec in CATEGORY.fields.items():
        if spec["type"] != "number" or not spec.get("exact"):
            continue   # width, height and depth share their units: a lone "80 cm" could be any of them
        a, b = normalize(field, title), normalize(field, name)
        if a is not None and b is not None and not same_value(field, str(a), str(b)):
            return f"{field} {b}"
    return ""


def extra_part(title, product_words, segments):
    """"doors" when every piece of the page's name that names our product says "with doors" and
    our title doesn't. One piece without it is enough: then it is only a feature being praised."""
    ours, found, joined = _words(title), [], []
    for s in segments:   # "KALLAX shelving unit, with 4 doors": the comma split it in two
        if joined and s.lower().startswith("with "):
            joined[-1] += " " + s
        else:
            joined.append(s)
    product = [w for w in product_words if not w[0].isdigit()]
    named = [s for s in joined if sum(_in(w, _words(s)) for w in product) >= min(2, len(product) or 1)]
    for segment in named:
        parts = [[w for w in mt.tokens(p) if w not in SMALL_WORDS and not w.isdigit()] for p in WITH.findall(segment)
                 if not re.search(r"\d[a-z]", p, re.I)]   # "with 50H Playtime" is a spec, not a part
        new = [p[0] for p in parts if p and not any(_in(w, ours) for w in p)]
        if not new:
            return ""
        found += new
    return found[0] if found else ""


WHO = {"men": {"men", "mens", "man"}, "women": {"women", "womens", "ladies", "woman"},
       "kids": {"youth", "kids", "kid", "boys", "girls", "junior", "toddler", "infant", "baby", "children", "childrens"}}
BOTH = {"unisex", "adult", "adults"}   # men and women, not children


def _who(text):
    words = set(mt.tokens(text))
    return {who for who, said in WHO.items() if words & said} | ({"men", "women"} if words & BOTH else set())


def _shape(code):
    return re.sub(r"\d", "9", re.sub(r"[a-z]", "a", code))


def other_version(row, name):
    """What in the page's name says it is a sister product of ours, or "" (D122).

    Only a clash counts: both our title and the page's name must say something. Gildan's page for
    the long-sleeve G5400 lists the G5000 below, so "our number is on the page" is not enough.
    """
    title, words = row["name"], set(mt.tokens(name))
    ours, theirs = _who(title), _who(name)
    if ours and theirs and not ours & theirs:
        return " and ".join(sorted(theirs))
    codes = [c for c in ids(row) if re.search(r"[a-z]", c) and re.search(r"\d", c)]
    if any(mt._has(c, words) for c in ids(row)):
        return ""   # our number in its name: a shop that calls the on-ear WH-CH520 "over-ear" is just wrong
    sister = [w for w in words if len(w) >= 4 and _shape(w) in {_shape(c) for c in codes}]
    if sister:
        return sorted(sister)[0]
    for field, spec in CATEGORY.fields.items():
        if spec["type"] == "choice" and field not in ("material", "color", "frame_material"):
            a, b = normalize(field, title), normalize(field, name)
            if a and b and a != b and spec.get("default") not in (a, b):
                return f"{field.replace('_', ' ')} {b}"
    return ""


def check(row, head, text, url, raw="", other_code=""):
    """(surely our product, the checklist in words)."""
    title, start = row["name"], (text or "")[:mt.TEXT_START]
    segments = mt.name_segments(head, text, not head or head == text)
    name = " | ".join(segments)
    words = _words(f"{name} {start} {url}")
    if not (mt._brand_in(row["brand"], f"{name} {start}") or mt.brand_site(url, row["brand"])):
        return False, "brand not on the page"
    barcode, theirs = (row.get("gtin") or "").strip().lstrip("0"), set(BARCODE.findall(raw or ""))
    if barcode and barcode in theirs:
        return True, "same barcode"
    if fixes.on("other_version") and (version := other_version(row, name)):
        return False, f"another version: {version}"
    codes = ids(row)
    # not the web address: a shop sends a dead product address on to a list of headphones
    if id_found(row, f"{name} {start}") and not other_code:
        return True, "id on the page"
    if codes:
        return False, f"another code: {other_code}" if other_code else "our id is not on the page"
    if barcode and theirs:
        return False, "another barcode"
    ours = [w for w in mt.our_words(row) if not re.fullmatch(r"\d+(x\d+)+", w)]   # sizes: compared below
    lone = [c for c in LONE.findall(title) if c not in LONE.findall(name)]
    missing = [w for w in ours if not _in(w, words)] + lone
    ours += LONE.findall(title)
    total = sum(mt.CORPUS.weight(w) for w in ours)
    share = 1 - sum(mt.CORPUS.weight(w) for w in missing) / total if total else 0
    if share < NAME_SHARE:
        return False, f"name {share:.0%}, missing: {' '.join(missing) or 'no product words in the title'}"
    if size := other_size(title, name):
        return False, f"another size: {size}"
    if extra := extra_part(title, ours, segments):
        return False, f"another version: with {extra}"
    return True, f"name {share:.0%}, nothing against it"
