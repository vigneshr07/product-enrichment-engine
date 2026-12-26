"""Product matching: is this search result, or this page, about OUR product? (D90, Phase 5 Round B)

Entity resolution in two steps, both category-neutral:
  1. Blocking (cheap, before any download): a search result is kept if the brand is in it
     and at least half of our identity words are, or one of our real codes is.
  2. Matching (after the download): a score from 0 to 1 per page, the average of
       recall    = how many of our identity words (and codes) the page has
       precision = how many of the page title's identity words are ours
     so a page for another model of the family ("Evolve2 65 Flex" for our "Evolve2 65 UC")
     loses points for the word we don't have. The brand must be on the page, or the page
     must be on the brand's own site; otherwise the score is 0.

Identity words: the title before its first comma (seller titles put color and size after
it), without the brand, filler words (men's, with), web words (specifications, buy) and
ATTRIBUTE words. Attribute words are whatever the category's field list already describes
(over-ear, cotton, short sleeve, 5-shelf): they describe the product, they don't name it,
and a right page often leaves them out of its title. So a new category needs no new list.

A code matches with a short variant ending: our TAH4205 matches the page's TAH4205BK/00.
Shelf counts and sizes ("5-Shelf", "5-Tier") are measurements, not codes.

Used only by validation/round_b.py for now; the pipeline's own path is unchanged.
"""

import re
from urllib.parse import urlparse

from enrichment import fixes
from enrichment.category import CATEGORY
from enrichment.codes import codes_for
from enrichment.library import squash

FILLER = {"men", "mens", "women", "womens", "woman", "man", "unisex", "adult", "adults", "kids", "boys",
          "girls", "with", "and", "for", "the", "a", "an", "of", "in", "on", "by", "to", "new", "s"}
WEB = {"specifications", "specification", "specs", "spec", "sheet", "datasheet", "data", "technical",
       "details", "product", "products", "manual", "user", "guide", "buy", "shop", "online", "price",
       "sale", "official", "store", "www", "com", "net", "org", "co", "uk", "us", "de", "en", "html",
       "pdf", "page", "home", "review", "features", "overview", "support", "free", "shipping", "delivery"}
COLORS = {"black", "white", "blue", "red", "green", "grey", "gray", "silver", "navy", "brown", "beige",
          "pink", "purple", "yellow", "orange", "gold", "ivory", "cream", "charcoal", "heather", "oak",
          "walnut", "cherry", "natural", "stain", "rustic", "graphite", "midnight", "sand"}
VARIANT_ENDING = 4           # TAH4205 matches TAH4205BK; at most this many extra letters or digits
SIZE_CODE = re.compile(r"\d+(x\d+)+(cm|mm|in)?")
TEXT_START = 3000            # characters of the page text also searched (PDFs: the code is in the text)
TRUST = {"brand site": 1.0, "spec page": 0.9, "other": 0.8}
CODE_IN_NAME = 6             # 6b: a model number at least this long, with letters and digits, in the page's name
CODE_IN_NAME_SCORE = 0.6     # VR: safe to change. The score such a page gets at least: over the pass mark (0.55),
                             # under "strong" (0.8). At 0.8 it ended the fixed pipeline's search early on thin
                             # support pages and cost right values (replay, 2026-12-26)


def _patterns(field):
    """Every regular expression the field list gives for a field: its values, units, names."""
    found = []
    for key in ("values", "units", "names"):
        for item in field.get(key, []) or []:
            if isinstance(item, dict) and item.get("pattern"):
                found.append(item["pattern"])
    for key in ("pattern", "part"):
        if isinstance(field.get(key), str):
            found.append(field[key])
    return found


def attribute_patterns():
    return [p for name, f in CATEGORY.fields.items() if f["type"] != "brand" for p in _patterns(f)]


def unit_patterns():
    return [u["pattern"] for f in CATEGORY.fields.values() for u in (f.get("units") or [])
            if isinstance(u, dict) and u.get("pattern")]


DOMAIN = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)*\.(com|net|org|co|uk|de|fr|nl|in|io|ca|au|eu|ie|es|it|jp)$")


def tokens(text):
    """Words, lower case; hyphens and dots inside a word are kept, then squashed: T-Shirt -> tshirt.
    Site names in a title (Nike.com, FullSpecs.net) are not words of the product."""
    words = re.findall(r"[a-z0-9]+(?:[-.'/][a-z0-9]+)*", (text or "").lower())
    return [squash(w) for w in words if squash(w) and not DOMAIN.match(w)]


def _is_attribute(phrase, patterns):
    for pattern in patterns:
        try:
            if re.fullmatch(pattern, phrase, re.I):
                return True
        except re.error:
            continue
    return False


def _strip_attributes(text, longest=4):
    """Remove attribute phrases, longest first, so "Short Sleeve" goes as a whole (a plain
    search would stop at "short", the first choice in the field list's pattern)."""
    patterns = attribute_patterns()
    words, kept, i = (text or "").replace(",", " ").split(), [], 0
    while i < len(words):
        for n in range(min(longest, len(words) - i), 0, -1):
            phrase = " ".join(words[i:i + n]).strip(".,;:()|")
            if _is_attribute(phrase, patterns):
                i += n
                break
        else:
            kept.append(words[i])
            i += 1
    return " ".join(kept)


def _identity(text, brand, site=""):
    """Identity words of any title-like text."""
    drop = set(tokens(brand)) | {squash(brand)} | FILLER | WEB | COLORS | ({site} if site else set())
    words = []
    for w in tokens(_strip_attributes(text)):
        if w in drop or len(w) < 2:
            continue
        words.append(w)
    return list(dict.fromkeys(words))


def is_measurement(code):
    """'5-Shelf', '5 Tier', '34"': a count or size from the field list, not a product code."""
    for pattern in unit_patterns():
        try:
            if re.fullmatch(r"\s*" + pattern + r"\s*", code, re.I):
                return True
        except re.error:
            continue
    return False


def real_codes(row):
    return [c for c in codes_for(row) if not is_measurement(c)]


def our_words(row):
    """Our identity words: the title before its first comma, plus our real codes."""
    title = row["name"].split(",")[0]
    words = _identity(title, row["brand"])
    if fixes.on("spec_words"):
        # D92 finding 21b: a shop title full of specs ("144HZ 2HDMI 2DP 1MS") is not the name
        words = [w for w in words if not re.fullmatch(SPEC_WORD, w)]
    for code in real_codes(row):
        flat = squash(code)
        if flat and flat not in words:
            words.append(flat)
    return words


SPEC_WORD = r"\d+(?:hz|ms|k|p|gb|tb|mah|w|hdmi|dp|usb|nits|cd|bit)"


def not_one_product(head, url, ours=()):
    """D92 finding 1: a page about many products or about a comparison, not one product page.
    The reason, or "" when it looks like one product. ours: our identity words (6b)."""
    from urllib.parse import urlparse
    parts = urlparse(url)
    path, host = parts.path.lower(), (parts.hostname or "").lower()
    if re.search(r"(^|\.)(forums?|community|discussions?|answers)\.", host) or \
            re.search(r"/(t5|forums?|community|discussions?|threads?|questions)/", path) or \
            host.endswith(("reddit.com", "quora.com")):
        return "a forum or community page"
    if re.search(r"/(collections?|categor(y|ies)|shop-all|search|compare)(/|$)", path) and "/products/" not in path:
        # 6b: /collections/shalstone is the list, /collections/shalstone/shalstone-shelving-unit is
        # ercol's own page for one product (3 of our missing values were on it); the score decides
        # only when the last part of the address names our product: .../shalstone/shalstone-desk passed
        # the score too (our name is in that page's menu) and gave 3 wrong values (replay, 2026-12-26)
        deep = re.search(r"/collections?/[^/]+/([^/]+)/?$", path)
        slug = set(tokens(re.sub(r"[-_.]+", " ", deep.group(1)))) if deep else set()
        named = ours and sum(_has(w, slug) for w in ours) / len(ours) >= 0.5
        if not (fixes.on("deep_collection") and deep and named):
            return "a collection or category page"
    name = " ".join((head or "").split()[:30]).lower()
    if re.search(r"\b(vs\.?|versus|compared|comparison|best \d*|top \d+|review)\b", name):
        return "a comparison, best-of or review page"
    return ""


def _has(word, page_words):
    """Our word is on the page: the same word, or a code with a short variant ending."""
    if word in page_words:
        return True
    if any(ch.isdigit() for ch in word) and len(word) >= 4:
        return any(p.startswith(word) and len(p) - len(word) <= VARIANT_ENDING for p in page_words)
    return False


COMPOUND = re.compile(r"\b([A-Za-z]{3,})-([A-Za-z]{3,})\b")


def _compounds(row):
    """Our title's hyphenated words and their two halves: {"shortsleeve": ("short", "sleeve")} (6b).
    Only these may match two neighbouring words of a page. Joining every pair of neighbours was
    tried first and let wrong pages in: it raised scores enough to end the search early on 5
    products and cost right values."""
    return {squash(a + b): (a.lower(), b.lower()) for a, b in COMPOUND.findall(row["name"].split(",")[0])}


def _pairs(words):
    return set(zip(words, words[1:]))


def site_name(url):
    host = (urlparse(url).hostname or "").lower()
    labels = [l for l in host.split(".") if l not in {"www", "m"}]
    if len(labels) >= 3 and labels[-2] in {"co", "com", "net", "org", "ne", "or", "ac"} and len(labels[-1]) == 2:
        labels = labels[:-2]
    elif len(labels) >= 2:
        labels = labels[:-1]
    return squash(labels[-1]) if labels else ""


SITE_ENDINGS = {"", "s", "usa", "us", "uk", "global", "official", "inc", "corp", "group", "home", "shop"}


def brand_site(url, brand):
    """The brand's own site: the site name is the brand, allowing only a plain ending
    (levi.com for Levi's, bushfurnitureusa.com). vasagleb2b.com is NOT VASAGLE's site."""
    site, name = site_name(url), squash(brand)
    if not site or not name:
        return False
    if site == name or name == site + "s":
        return True
    return site.startswith(name) and site[len(name):] in SITE_ENDINGS


def kind_of_source(url, brand):
    if brand_site(url, brand):
        return "brand site"
    path = url.lower().split("?")[0]
    if path.endswith(".pdf") or "spec" in path or "datasheet" in path:
        return "spec page"
    return "other"


def keep_result(row, result):
    """Step 1, blocking. (kept, why). result: a search result with url, title, content."""
    text = " ".join([result.get("url", ""), result.get("title") or "", result.get("content") or ""])
    words = set(tokens(text)) | set(tokens(re.sub(r"[/_\-.]+", " ", result.get("url", ""))))
    for code in real_codes(row):
        if len(squash(code)) >= 4 and _has(squash(code), words):
            return True, f"code {code}"
    ours = our_words(row)
    if not ours:
        return False, "no identity words"
    brand_in = squash(row["brand"]) in squash(text) or brand_site(result.get("url", ""), row["brand"])
    share = sum(_has(w, words) for w in ours) / len(ours)
    if brand_in and share >= 0.5:
        return True, f"brand and {share:.0%} of identity words"
    return False, f"{'brand, ' if brand_in else 'no brand, '}{share:.0%} of identity words"


SEPARATORS = re.compile(r"\s[|\-\u2013\u2014:\u2022\u00b7]\s|[|\n,]|\.\s+(?=[A-Z])")


def name_segments(head, text, is_pdf):
    """The pieces of the page's name: its <title> and <h1> split at | - : , and line breaks.
    A PDF's name is in its first lines. Marketing lines ("Engineered to keep you agile") are
    separate pieces, so they don't count against the product's name."""
    source = "\n".join((head or text or "").splitlines()[:6]) if is_pdf else (head or "")
    pieces = [s.strip() for s in SEPARATORS.split(source) if s and s.strip()][:12]
    if fixes.on("amazon_name"):
        # D92 finding 2: Amazon's head runs its section labels together ("Product details Style
        # Item details Materials & Care ..."): a piece that long is not a name. Kept only if
        # nothing shorter is there.
        short = [p for p in pieces if len(p.split()) <= NAME_WORDS]
        pieces = short or pieces
    return pieces


NAME_WORDS = 16   # a product name is shorter than this many words


class Corpus:
    """How common each word is across many page names and search-result titles (IDF).

    A word in many titles ("monitor", "manual", "review", "english") says little about which
    product a page is; a rare word ("Flex", "Beginnings", "hoodie", "Vero") says a lot. Weights
    come from the titles at hand (the run's search results), so no word list is typed.
    """

    def __init__(self, texts=()):
        self.docs, self.df = 0, {}
        for text in texts:
            self.add(text)

    def add(self, text):
        self.docs += 1
        for w in set(tokens(text)):
            self.df[w] = self.df.get(w, 0) + 1

    def weight(self, word):
        import math
        return math.log((self.docs + 1) / (self.df.get(word, 0) + 1)) + 1.0


CORPUS = Corpus()


def use_corpus(texts):
    global CORPUS
    CORPUS = Corpus(texts)


def _weighted(words, hits):
    total = sum(CORPUS.weight(w) for w in words)
    return sum(CORPUS.weight(w) for w, h in zip(words, hits) if h) / total if total else 0.0


def _brand_in(brand, text):
    """The brand on the page: whole ("dahuatechnology") or its first word ("Dahua")."""
    flat = squash(text)
    first = tokens(brand)[:1]
    return squash(brand) in flat or (bool(first) and len(first[0]) >= 3 and first[0] in set(tokens(text)))


def other_code(codes, page_words):
    """A code on the page that is a near copy of one of ours but not ours: LF22T350FHNXZA for
    our LF27T350FHRXXU (same length within 1, at least 60% of the characters in place).
    Safer to treat as another product: a region variant is lost too, a wrong size is not let in."""
    long_codes = [c for c in codes if len(c) >= 8 and any(ch.isdigit() for ch in c)]
    for w in page_words:
        if len(w) < 8 or not any(ch.isdigit() for ch in w) or any(_has(c, {w}) for c in codes):
            continue
        if fixes.on("own_code_ending") and any(c.startswith(w) and len(c) - len(w) <= VARIANT_ENDING for c in codes):
            continue   # D92 finding 21: 27MP48HQ is our 27MP48HQ-P without its ending, not a sibling
        for c in long_codes:
            if abs(len(w) - len(c)) <= 1 and sum(a == b for a, b in zip(w, c)) / len(c) >= 0.6:
                return w
    return ""


def score(row, head, text, url, is_pdf=False):
    """Step 2, matching. Returns a dict: score (0 to 1), recall, precision, brand, why.

    recall: our identity words found on the page (name, first part of the text, address),
    weighted by rarity; all our codes together count as ONE unit, found if any one is there
    (a page rarely shows both the model name and the shop's part code).
    precision: the piece of the page's name with most of our words; the share of its words
    that are ours, weighted by rarity, so a rare extra word ("Flex") costs more than "monitor".
    """
    segments = name_segments(head, text, is_pdf)
    title = " ".join(segments)
    site = site_name(url)
    start = (text or "")[:TEXT_START]
    page_words = set(tokens(title)) | set(tokens(start)) | set(tokens(url))
    compounds, page_pairs = {}, set()
    if fixes.on("joined_words"):
        # 6b: our "Short-Sleeve" is one word, the page's "Short Sleeve" two; the page was turned away
        compounds = _compounds(row)
        page_pairs = _pairs(tokens(title)) | _pairs(tokens(start)) | _pairs(tokens(re.sub(r"[/_\-.?=&]+", " ", url)))
    brand_in = _brand_in(row["brand"], title + " " + start) or brand_site(url, row["brand"])
    codes = [squash(c) for c in real_codes(row) if squash(c)]
    words = [w for w in our_words(row) if w not in codes]
    if not words and not codes:
        return {"score": 0.0, "recall": 0.0, "precision": 0.0, "brand": brand_in, "other_code": "",
                "why": "no identity words"}
    units = words + (["<code>"] if codes else [])
    found = [_has(w, page_words) or compounds.get(w) in page_pairs for w in words]
    code_found = any(_has(c, page_words) for c in codes)
    weights_words = words + ([max(codes, key=CORPUS.weight)] if codes else [])
    recall = _weighted(weights_words, found + ([code_found] if codes else []))
    ours = words + codes
    precision, extra, best = 1.0, [], (-1, -1.0)
    for seg in segments:
        seg_words = [w for w in _identity(seg, row["brand"], site) if not (w.isdigit() and len(w) <= 2 and w not in ours)]
        if not seg_words:
            continue
        joined = {half for pair in compounds.values() if pair in _pairs(seg_words) for half in pair}
        hits = [w in joined or any(_has(o, {w}) for o in ours) for w in seg_words]
        key = (sum(hits), _weighted(seg_words, hits))
        if key > best:
            best, precision = key, key[1]
            extra = [w for w, h in zip(seg_words, hits) if not h]
    if best[0] <= 0:
        precision = 0.0   # no piece of the page's name has any of our words
    value = round((recall + precision) / 2, 3) if brand_in else 0.0
    name_words = tokens(title) + tokens(head if is_pdf else "") + tokens(re.sub(r"[/_\-.?=&]+", " ", url))
    other = other_code(codes, name_words)
    named = ""
    if fixes.on("code_in_name") and brand_in and not other:
        # 6b (D114: an id weighs more than a matching name): the page's own name carries
        # our model number, so it is our product even when the rest of its name is in another
        # language or a spec site's wording (ViewSonic's Turkish sheet for the VP2768a scored 0.2).
        # Recall and precision stay as measured, so a weak half still caps its values at medium.
        # in the page's own name, not only its address: a Safco file cart's address carried the
        # model number our bookcase's title gives, and its 4 values were wrong (replay, 2026-12-26)
        own_name = set(tokens(title) + tokens(head if is_pdf else ""))
        named = next((c for c in codes if len(c) >= CODE_IN_NAME and any(ch.isdigit() for ch in c)
                      and any(ch.isalpha() for ch in c) and _has(c, own_name)), "")
        if named:
            value = max(value, CODE_IN_NAME_SCORE)
    if other:
        value = round(value * 0.5, 3)   # the page names a near copy of our code: a sibling or a region variant
    missing = [w for w, f in zip(words, found) if not f] + ([] if code_found or not codes else ["(no code)"])
    why = (f"recall {recall:.2f} (missing: {' '.join(missing) or '-'}), precision {precision:.2f} "
           f"(extra in title: {' '.join(extra[:6]) or '-'})" + ("" if brand_in else ", brand not on page")
           + (f", other code {other} (halved)" if other else "")
           + (f", our code {named} in the page's name" if named else ""))
    return {"score": value, "recall": round(recall, 3), "precision": round(precision, 3),
            "brand": brand_in, "other_code": other, "why": why}


def useful(text, minimum=2):
    """The page says something about at least `minimum` of our fields (not brand)."""
    hits = 0
    for name, field in CATEGORY.fields.items():
        if field["type"] == "brand":
            continue
        for pattern in _patterns(field):
            try:
                if re.search(pattern, text or "", re.I):
                    hits += 1
                    break
            except re.error:
                continue
    return hits >= minimum, hits


PAGE_CHARS = 36000   # about 10,000 tokens: fits a 16,384-token window with the prompt (D90)


def spec_window(text, size=PAGE_CHARS):
    """A long page cut to its densest part: the window with the most number-and-unit specs.

    The Samsung M70F page (20,500 tokens) crashed the model's 8,192-token window in 4b and in
    Round A; the specs of a long page usually sit together in one table.
    """
    from enrichment.page_checks import NUM_UNIT, PAIR
    text = text or ""
    if len(text) <= size:
        return text
    hits = sorted(m.start() for rx in (NUM_UNIT, PAIR) for m in rx.finditer(text))
    if not hits:
        return text[:size]
    best_start, best_count, j = 0, -1, 0
    for i, start in enumerate(hits):   # windows that start at a spec
        while j < len(hits) and hits[j] < start + size:
            j += 1
        if j - i > best_count:
            best_start, best_count = start, j - i
    begin = max(0, min(best_start - 500, len(text) - size))   # a little context before the first spec
    return text[begin:begin + size]
