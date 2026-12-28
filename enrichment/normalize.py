"""Turn raw text values into the normalized format of the active category.

The SAME functions normalize the pipeline's output and the answer key,
so "right" means the same thing on both sides.

Each field has a type (settings.toml of the category); this file holds one
normalizer per type. Every normalizer returns None when there is no usable value.
"""

import re

from enrichment import fixes
from enrichment.category import CATEGORY

FIELDS = CATEGORY.field_names()


def _text(raw):
    return (raw or "").strip()


def _decimal_comma(text):
    """'23,8' -> '23.8' (European decimal comma). '1,000' (3 digits after) is left alone."""
    return re.sub(r"(\d),(\d{1,2})(?!\d)", r"\1.\2", text)


def _scale(number, unit):
    """Apply a unit's conversion from the settings: {divide = 2.54} or {multiply = 2.54}."""
    if "divide" in unit:
        number = number / unit["divide"]
    if "multiply" in unit:
        number = number * unit["multiply"]
    return number


def _rounded(number, decimals):
    return int(round(number)) if decimals == 0 else round(number, decimals)


# ---------- D92 fixes: text cleaned before reading (each behind its switch) ----------

# finding 7: unit words in other spellings and languages, read as the English unit
UNIT_WORDS = [
    (r"\b(?:zoll|pouces?|pulgadas?|pollici)\b|インチ|英寸", "inch"),
    (r"\b(?:centi(?:metre|meter)s?|centim[eè]tres?|zentimeter)\b", "cm"),
    (r"\b(?:milli(?:metre|meter)s?|millim[eè]tres?)\b", "mm"),
    (r"(?<![a-z])gms?\s*/\s*m\s*(?:²|2)", "g/m²"),
    (r"\b(?:stunden|heures|horas|ore)\b|時間", "hours"),
    (r"\b(?:gramm|grammes?|gramos|grammi)\b", "g"),
]
# other-language color words (Japanese, German, French, Spanish, Italian pages)
COLOR_WORDS = [
    (r"ブラック|\bschwarz\b|\bnoir(?:e)?\b|\bnegro\b|\bnero\b", "black"),
    (r"ホワイト|\bwei(?:ß|ss)\b|\bblanc(?:he)?\b|\bblanco\b|\bbianco\b", "white"),
    (r"シルバー|\bsilber\b|\bargent[eé]?\b|\bplata\b|\bargento\b", "silver"),
    (r"グレー|\bgrau\b|\bgris\b|\bgrigio\b", "grey"),
]
# D121: the same with word endings ("schwarzen Rückseite"), more languages, and the colors that
# only matter for spotting two-tone products ("schwarz/rot"). Used for choice fields only.
MORE_COLOR_WORDS = [
    (r"\b(?:schwarz(?:e[nrsm]?)?|noire?s?|negr[oa]s?|ner[oaie]|pret[oa]s?|zwarte?|czarn[yae])\b", "black"),
    (r"\b(?:wei(?:ß|ss)(?:e[nrsm]?)?|blanc(?:he)?s?|blanc[oa]s?|bianc(?:[oa]|hi|he)|branc[oa]s?|witte?|biał[yae])\b", "white"),
    (r"\b(?:silber(?:ne[nrsm]?|farben(?:e[nrsm]?)?)?|argent[eé]{0,2}s?|plata|plateado|argento|prata|zilver(?:en|kleurig)?|srebrn[yae])\b", "silver"),
    (r"\b(?:grau(?:e[nrsm]?)?|gris(?:e|es)?|grigi[oae]?|cinza|grijze?|szar[yae])\b", "grey"),
    (r"\b(?:rot(?:e[nrsm]?)?|rouges?|roj[oa]s?|ross[oaie]|vermelh[oa]s?|rood|rode)\b", "red"),
    (r"\b(?:blau(?:e[nrsm]?|w|we)?|bleue?s?|azul(?:es)?|blu)\b", "blue"),
    (r"\b(?:grün(?:e[nrsm]?)?|verte?s?|verdes?|groene?)\b", "green"),
]
FRACTIONS = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅛": 0.125, "⅜": 0.375, "⅝": 0.625, "⅞": 0.875}


def english_colors(text):
    """Color words of other languages, read as the English ones (D121)."""
    if fixes.on("other_languages"):
        for pattern, word in COLOR_WORDS + MORE_COLOR_WORDS:
            text = re.sub(pattern, word, text or "", flags=re.I)
    return text


COUNTED = r"shel|tier|cube|compartment"
NUMBER_WORDS = {w: i for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)}


def _number_text(n):
    return f"{n:.3f}".rstrip("0").rstrip(".")


_KG_G = re.compile(r"(\d+(?:\.\d+)?)\s*(?:kg|kilograms?)\.?\s*(?:and\s*)?(\d{1,3})\s*(?:g|grams?)\b", re.I)
_LB_OZ = re.compile(r"(\d+(?:\.\d+)?)\s*(?:lbs?|pounds?)\.?\s*(?:and\s*)?(\d{1,2}(?:\.\d+)?)\s*(?:oz|ounces?)\b", re.I)


def _two_units(text):
    """A weight written in two units becomes one number in the larger unit: "27 kg 200 g" is
    "27.2 kg", "5 lb 4 oz" is "5.25 lb". Only when the second part is less than one of the first
    unit, so "27 kg 59.5 lb" (one weight written twice) is left alone."""
    text = _KG_G.sub(lambda m: f"{_number_text(float(m.group(1)) + int(m.group(2)) / 1000)} kg", text)
    return _LB_OZ.sub(lambda m: f"{_number_text(float(m.group(1)) + float(m.group(2)) / 16)} lb"
                      if float(m.group(2)) < 16 else m.group(0), text)


def _clean(spec_type, text):
    if spec_type == "number" and fixes.on("two_units"):
        text = _two_units(text)
    if fixes.on("unit_words"):
        for pattern, word in UNIT_WORDS + COLOR_WORDS:
            text = re.sub(pattern, word, text, flags=re.I)
        if spec_type in ("number", "pair", "size3d"):
            text = re.sub(r"(?<![\d.,])(\d{1,3}),(\d{3})(?![\d])", r"\1\2", text)   # "1,920" -> 1920
    if spec_type == "choice":
        text = english_colors(text)
    if fixes.on("more_wording"):
        # 6b: right values our checks threw away on the fresh 45 (docs/phase6-results.md, section 9)
        if spec_type == "number":
            text = re.sub(r"(\d)\+(?=\s|$)", r"\1", text)                 # "80+ hours" (Marshall)
            text = re.sub(r"(\d)\s*(?:小时|小時|時間)", r"\1 hours", text)   # "100 小时" (Cambridge Audio, Chinese page)
            # "Five spacious shelves" (John Lewis): a number word just before the thing counted
            text = re.sub(rf"\b({'|'.join(NUMBER_WORDS)})\b(?:\s+[a-z-]+){{0,2}}?\s+((?:{COUNTED})\w*)",
                          lambda m: f"{NUMBER_WORDS[m.group(1).lower()]} {m.group(2)}", text, flags=re.I)
        if spec_type == "pair":
            text = re.sub(r"(\d)\s*-?\s*by\s*-?\s*(\d)", r"\1 x \2", text, flags=re.I)   # "5120-by-2880" (Apple)
    if fixes.on("inch_fractions"):
        # finding 10: "34-1/2 in." and "35 3/8" are 34.5 and 35.375, not 2 and 8
        text = re.sub(r"(\d+)(?:\s*-\s*|\s+)(\d+)\s*/\s*(\d+)(?![\d/])",
                      lambda m: _number_text(int(m.group(1)) + int(m.group(2)) / int(m.group(3)))
                      if int(m.group(3)) else m.group(0), text)
        text = re.sub(r"(\d*)\s*([½¼¾⅛⅜⅝⅞])",
                      lambda m: _number_text(int(m.group(1) or 0) + FRACTIONS[m.group(2)]), text)
    return text


LETTER = {"width": "W", "height": "H", "depth": "D"}
USED = set()   # D92: the new reading rules used since the caller last cleared it (confidence caps them)
SIZE_UNIT = r"(cm|mm|inches|inch|in\b|\"|”)"


def _size_string(spec, text):
    """finding 13: one length read out of a size string. Letters say which is which
    ("30D x 60W x 170H cm"); two bare numbers are width x height ("77x147 cm"); three bare
    numbers are left alone (furniture writes W x D x H or W x H x D). None: not a size string."""
    letter = LETTER.get(spec.get("name"))
    if not letter:
        return None
    lettered = re.findall(r"(\d+(?:\.\d+)?)\s*([WHDL])\b", text)
    unit = re.search(SIZE_UNIT, text, re.I)
    if len(lettered) >= 2 or (len(lettered) == 1 and lettered[0][1].upper() == letter and unit):
        mine = [n for n, l in lettered if l.upper() == letter or (letter == "D" and l.upper() == "L")]
        return number(spec, f"{mine[0]} {unit.group(1)}") if mine and unit else ""
    bare = re.search(r"(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)(\s*[x×]\s*\d+(?:\.\d+)?)?", text)
    if not bare:
        return None
    if bare.group(3) or letter == "D" or not unit:
        return ""
    return number(spec, f"{bare.group(1) if letter == 'W' else bare.group(2)} {unit.group(1)}")


def size_from_string(field, text):
    """The length a size string gives for this field (finding 13): None if the text is not a size
    string or the field is not a length, "" if it can't say which number is this field's."""
    spec = CATEGORY.fields.get(field, {})
    if spec.get("type") != "number" or spec.get("name") not in LETTER:
        return None
    if fixes.ON & {"unit_words", "inch_fractions"}:
        text = _clean("number", text)
    return _size_string(spec, text)




def _count_phrase(spec, text):
    """finding 8: "1 fixed shelf and 4 adjustable shelves" = 5; "4x2 cubes" = 8."""
    if spec.get("decimals") != 0 or not re.search(COUNTED, str(spec.get("units")), re.I):
        return None
    m = re.search(r"(\d+)\s+(?:fixed|stationary)\b.{0,20}?\b(?:and|\+|&|,)\s*(\d+)\s+adjustable", text, re.I) \
        or re.search(r"(\d+)\s+adjustable\b.{0,20}?\b(?:and|\+|&|,)\s*(\d+)\s+(?:fixed|stationary)", text, re.I)
    if m:
        return int(m.group(1)) + int(m.group(2))
    m = re.search(r"(\d+)\s*[x×]\s*(\d+)\s*(?:cubes?|compartments?)", text, re.I)
    return int(m.group(1)) * int(m.group(2)) if m else None


# ---------- brand: copied from the input, mapped through the brand list ----------

def brand(raw):
    text = _text(raw)
    if not text:
        return None
    return CATEGORY.brands.get(text.lower(), text)  # not on the list: keep as written


def brand_is_known(raw):
    return _text(raw).lower() in CATEGORY.brands


_NUM = r"(\d+(?:\.\d+)?)"
RANGE_SPREAD = 3   # VR: safe to change. The two ends of a real size range are at most this far apart


def _size_range(spec, text):
    """The top of a range such as "27.5 to 28.3 inches" or '27.5"–28.3"', in our unit; None if the
    text holds no range. Both ends must be in the SAME unit (the first may leave it out):
    "71.9 cm - 28.3 in" is one size written twice, not a range. Ends more than RANGE_SPREAD times
    apart are no range either ("Model 4521-60 in", "EKET 2023 - 35 cm")."""
    for unit in spec["units"]:
        if not unit["pattern"].startswith(_NUM):
            continue
        suffix = unit["pattern"][len(_NUM):]   # what follows the number in this unit's own pattern
        span = re.search(rf"(?<![\w.]){_NUM}(?:{suffix})?\s*(?:to|-|–|—)\s*{_NUM}{suffix}", text, re.I)
        if not span:
            continue
        low, high = sorted((float(span.group(1)), float(span.group(2))))
        if low > 0 and high / low <= RANGE_SPREAD:
            return _rounded(_scale(high, unit), spec["decimals"])
    return None


# ---------- number: a number with a unit ----------

def number(spec, raw):
    """The first unit pattern that matches wins; a range gives its top value."""
    text = _text(raw)
    if spec.get("decimal_comma"):
        text = _decimal_comma(text)
    if not text:
        return None
    if fixes.on("count_phrases"):
        counted = _count_phrase(spec, text)
        if counted is not None:
            USED.add("counting phrase")
            return counted
    if fixes.on("size_pairs"):
        sized = _size_string(spec, text)
        if sized is not None:
            USED.add("size string")
            return sized if sized != "" else None
    if fixes.on("size_range") and spec.get("name") in LETTER:
        # D154 (VR): a width, height or depth given as a range is its top value ('27.5"–28.3"', "553–629 mm")
        top = _size_range(spec, text)
        if top is not None:
            USED.add("size range")
            return top
    if spec.get("range"):
        span = re.search(spec["range"], text, re.I)
        if span:
            return _rounded(max(float(span.group(1)), float(span.group(2))), spec["decimals"])
    if spec.get("pick") == "largest":   # "the longest playtime": 30 h (NC on), 40 h (NC off) -> 40 (D90)
        found = [_scale(float(m.group(1)), unit) for unit in spec["units"]
                 for m in re.finditer(unit["pattern"], text, re.I)]
        return _rounded(max(found), spec["decimals"]) if found else None
    for unit in spec["units"]:
        match = re.search(unit["pattern"], text, re.I)
        if match:
            return _rounded(_scale(float(match.group(1)), unit), spec["decimals"])
    return None


# ---------- pair: WIDTHxHEIGHT, or a known name ----------

def pair(spec, raw):
    """Explicit numbers always beat names."""
    text = _text(raw)
    if not text:
        return None
    numbers = re.search(spec["pattern"], text, re.I)
    if numbers:
        return f"{numbers.group(1)}x{numbers.group(2)}"
    for name in spec.get("names", []):
        if re.search(name["pattern"], text, re.I):
            return name["value"]
    return None


# ---------- choice: one value from a fixed list ----------

def choice(spec, raw):
    """first_in_list: the first value in list order that matches.
    first_in_text: of all values named, the one written first.
    Nothing matches: `not_a_value` words give None, anything else the default."""
    text = _text(raw)
    if not text:
        return None
    values = spec["values"] + (spec.get("more", []) if fixes.on("synonyms") else [])   # finding 9
    if fixes.on("specific_choice") and spec["pick"] == "first_in_list":
        # finding 12: the most specific phrase wins: "Classic fit for loose comfort" is regular
        found = [(-len(m.group(0)), i, v["value"]) for i, v in enumerate(values)
                 if (m := re.search(v["pattern"], text, re.I))]
        if found:
            return min(found)[2]
    if spec["pick"] == "first_in_text":
        found = [(m.start(), v["value"]) for v in values
                 if (m := re.search(v["pattern"], text, re.I))]
        if found:
            return min(found)[1]
    else:
        for v in values:
            if re.search(v["pattern"], text, re.I):
                return v["value"]
    if spec.get("not_a_value") and re.search(spec["not_a_value"], text, re.I):
        return None
    return spec.get("default")


def not_a_value(field, raw):
    """True if the text only holds words the settings say are not a value ("LED" for panel type)."""
    spec = CATEGORY.fields[field]
    return bool(spec.get("not_a_value")) and bool(re.search(spec["not_a_value"], raw or "", re.I)) \
        and normalize(field, raw) is None


# ---------- counts: a count per type ----------

def counts(spec, raw):
    """'HDMI:2; DP:1' -> {'HDMI': 2, 'DP': 1}. Unknown types are ignored."""
    text = _text(raw)
    if not text:
        return None
    result = {}
    for part in text.split(";"):
        if ":" not in part:
            continue
        name, count = (p.strip() for p in part.split(":", 1))
        match = next((t for t in spec["types"] if t.lower() == name.lower()), None)
        if match and re.fullmatch(r"\d+", count):
            result[match] = int(count)
    return result or None


def counts_to_text(field, value):
    return "; ".join(f"{t}:{value[t]}" for t in CATEGORY.fields[field]["types"] if t in value)


# ---------- size3d: three lengths ----------

def size3d(spec, raw):
    """(W, H, D), 1 decimal. Needs exactly three lengths."""
    text = _text(raw)
    if spec.get("decimal_comma"):
        text = _decimal_comma(text)
    if not text:
        return None
    parts = re.findall(spec["part"], text, re.I)
    if fixes.on("size_pairs") and len(parts) == 6:
        parts = parts[:3]   # "53.96 x 32.22 x 4.46 cm (21.24" x 12.69" x 1.76")": the first three
    if fixes.on("more_wording") and len(parts) > 3 and sum(bool(u) for _, u in parts) == 3:
        # 6b: "width: 61.144 cm - depth: 5.433 cm - height: 35.301 cm - weight: 4.48 kg" (Dell): three
        # lengths with their unit and one number that is not a length
        parts = [(n, u) for n, u in parts if u]
    if len(parts) != 3:
        return None
    # "540 x 320 x 40 mm": a unit written only once at the end applies to all three
    last_unit = parts[2][1]
    if last_unit and not parts[0][1] and not parts[1][1]:
        parts = [(n, last_unit) for n, _ in parts]
    units = spec.get("units", {})
    sizes = tuple(round(_scale(float(n), units.get((u or "").lower(), {})), 1) for n, u in parts)
    if spec.get("order") == "largest_first":
        # D61 (VR, 2026-12-14): pages list the three lengths in different orders
        # (Philips "806.1 x 114.7 x 356.5 mm" is W x D x H). The category says how to put them in order.
        sizes = tuple(sorted(sizes, reverse=True))
    return sizes


def size3d_to_text(value):
    return " x ".join(f"{n:.1f}" for n in value)


# ---------- dispatch ----------

TYPES = {"number": number, "pair": pair, "choice": choice, "counts": counts, "size3d": size3d}


def normalize(field, raw):
    spec = CATEGORY.fields[field]
    if spec["type"] == "brand":
        return brand(raw)
    if raw and (fixes.ON & {"unit_words", "inch_fractions", "other_languages", "more_wording", "two_units"}):
        raw = _clean(spec["type"], raw)
    return TYPES[spec["type"]](spec, raw)
