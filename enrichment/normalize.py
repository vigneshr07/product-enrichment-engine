"""Turn raw text values into the normalized format of the active category.

The SAME functions normalize the pipeline's output and the answer key,
so "right" means the same thing on both sides.

Each field has a type (settings.toml of the category); this file holds one
normalizer per type. Every normalizer returns None when there is no usable value.
"""

import re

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


# ---------- brand: copied from the input, mapped through the brand list ----------

def brand(raw):
    text = _text(raw)
    if not text:
        return None
    return CATEGORY.brands.get(text.lower(), text)  # not on the list: keep as written


def brand_is_known(raw):
    return _text(raw).lower() in CATEGORY.brands


# ---------- number: a number with a unit ----------

def number(spec, raw):
    """The first unit pattern that matches wins; a range gives its top value."""
    text = _text(raw)
    if spec.get("decimal_comma"):
        text = _decimal_comma(text)
    if not text:
        return None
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
    if spec["pick"] == "first_in_text":
        found = [(m.start(), v["value"]) for v in spec["values"]
                 if (m := re.search(v["pattern"], text, re.I))]
        if found:
            return min(found)[1]
    else:
        for v in spec["values"]:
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
    return TYPES[spec["type"]](spec, raw)
