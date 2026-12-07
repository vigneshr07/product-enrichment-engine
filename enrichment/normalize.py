"""Turn raw text values into the normalized format from docs/spec.md.

The SAME functions normalize the pipeline's output and the answer key,
so "right" means the same thing on both sides.

Every function returns None when there is no usable value.
"""

import re

FIELDS = ["brand", "screen_size", "refresh_rate", "resolution",
          "color", "panel_type", "ports", "dimensions"]

# USB-C and USB-A are downstream (sockets for devices). The upstream socket (the cable to
# the computer) and Thunderbolt are their own types (VR, 2026-12-07), as Icecat stores them.
PORT_TYPES = ["HDMI", "DP", "USB-C", "USB-A", "USB-C up", "USB-B up", "Thunderbolt",
              "VGA", "DVI", "Audio"]

CM_PER_INCH = 2.54


def _text(raw):
    return (raw or "").strip()


def _decimal_comma(text):
    """'23,8' -> '23.8' (European decimal comma). '1,000' (3 digits after) is left alone."""
    return re.sub(r"(\d),(\d{1,2})(?!\d)", r"\1.\2", text)


# ---------- brand ----------

BRANDS = {  # lowercase alias -> standard name
    "dell": "Dell", "dell inc.": "Dell", "alienware": "Alienware",
    "lg": "LG", "lg electronics": "LG", "samsung": "Samsung", "hp": "HP",
    "acer": "Acer", "asus": "ASUS", "lenovo": "Lenovo", "philips": "Philips",
    "benq": "BenQ", "msi": "MSI", "aoc": "AOC", "eizo": "EIZO", "iiyama": "iiyama",
    "viewsonic": "ViewSonic", "nec": "NEC", "fujitsu": "Fujitsu",
    "gigabyte": "GIGABYTE", "dahua technology": "Dahua", "dahua": "Dahua",
    "ernitec": "Ernitec", "nilox": "Nilox",
}


def brand(raw):
    text = _text(raw)
    if not text:
        return None
    return BRANDS.get(text.lower(), text)  # not on the list: keep as written


def brand_is_known(raw):
    return _text(raw).lower() in BRANDS


# ---------- screen size ----------

def screen_size(raw):
    """Inches, 1 decimal: the inch figure as the manufacturer writes it (VR, 2026-12-07).

    A cm figure is converted only when no inch figure is given: cm is often rounded
    ("27\" (69cm)" would give 27.2).
    """
    text = _decimal_comma(_text(raw))
    if not text:
        return None
    inch = re.search(r"(\d+(?:\.\d+)?)\s*(?:\"|''|”|-?\s*inch(?:es)?\b|in\b)", text, re.I)
    if inch:
        return round(float(inch.group(1)), 1)
    cm = re.search(r"(\d+(?:\.\d+)?)\s*cm", text, re.I)
    if cm:
        return round(float(cm.group(1)) / CM_PER_INCH, 1)
    return None


# ---------- refresh rate ----------

RATE_RANGE = r"(\d+(?:\.\d+)?)\s*(?:hz)?\s*(?:-|–|~|to)\s*(\d+(?:\.\d+)?)\s*hz"


def refresh_rate(raw):
    """Hz as a whole number. A range ("48Hz - 120Hz", "48~120 Hz") gives its top (VR, 2026-12-07)."""
    text = _text(raw)
    span = re.search(RATE_RANGE, text, re.I)
    if span:
        return int(round(max(float(span.group(1)), float(span.group(2)))))
    match = re.search(r"(\d+(?:\.\d+)?)\s*hz", text, re.I)
    return int(round(float(match.group(1)))) if match else None


# ---------- resolution ----------

RESOLUTION_NAMES = [  # checked in this order; ultrawide before plain WQHD
    (r"\buwqhd\b|ultra\s*-?wide\s*wqhd", "3440x1440"),
    (r"\b(full[\s-]*hd|fhd|1080p)\b", "1920x1080"),
    (r"\b(wqhd|qhd|quad[\s-]*hd|1440p)\b", "2560x1440"),
    (r"\b(4k|uhd)\b", "3840x2160"),
]


def resolution(raw):
    """WIDTHxHEIGHT. Explicit pixel numbers always beat names."""
    text = _text(raw)
    if not text:
        return None
    pixels = re.search(r"(\d{3,5})\s*[x×*]\s*(\d{3,5})", text, re.I)
    if pixels:
        return f"{pixels.group(1)}x{pixels.group(2)}"
    for pattern, value in RESOLUTION_NAMES:
        if re.search(pattern, text, re.I):
            return value
    return None


# ---------- color ----------

def color(raw):
    """First base color word wins; anything else is 'other'."""
    text = _text(raw)
    if not text:
        return None
    found = re.findall(r"\b(black|white|silver|grey|gray)\b", text, re.I)
    if not found:
        return "other"
    first = found[0].lower()
    return "grey" if first == "gray" else first


# ---------- panel type ----------

PANEL_TOKENS = [  # checked in this order
    ("OLED", r"\b(qd-?oled|woled|oled)\b"),
    ("IPS", r"(\b|fast|rapid|nano)(ips|ah-ips|ahva|pls)\b|in[\s-]*plane[\s-]*switch"),  # In-Plane Switching, In-Plane-Switching, in plane switching
    ("VA", r"\b(va|mva|pva)\b"),
    ("TN", r"\btn\b"),
]
BACKLIGHT_WORDS = r"\b(lcd|led|tft|mini-?led)\b"


def panel_type(raw):
    """A panel name maps to its type. Backlight/display words alone are not a panel type."""
    text = _text(raw)
    if not text:
        return None
    for value, pattern in PANEL_TOKENS:
        if re.search(pattern, text, re.I):
            return value
    if re.search(BACKLIGHT_WORDS, text, re.I):
        return None   # "LED technology", "LCD": no panel type stated
    return "other"


# ---------- ports ----------

def ports(raw):
    """'HDMI:2; DP:1' -> {'HDMI': 2, 'DP': 1}. Unknown types are ignored."""
    text = _text(raw)
    if not text:
        return None
    result = {}
    for part in text.split(";"):
        if ":" not in part:
            continue
        name, count = (p.strip() for p in part.split(":", 1))
        match = next((t for t in PORT_TYPES if t.lower() == name.lower()), None)
        if match and re.fullmatch(r"\d+", count):
            result[match] = int(count)
    return result or None


def ports_to_text(value):
    return "; ".join(f"{t}:{value[t]}" for t in PORT_TYPES if t in value)


# ---------- dimensions ----------

def _length_cm(number, unit):
    unit = (unit or "").lower()
    if unit == "mm":
        return number / 10
    if unit in ('"', "in", "inch", "inches"):
        return number * CM_PER_INCH
    return number  # cm, or no unit: assume cm (spec format)


def dimensions(raw):
    """(W, H, D) in cm, 1 decimal. Needs exactly three lengths."""
    text = _decimal_comma(_text(raw))
    if not text:
        return None
    parts = re.findall(r"(\d+(?:\.\d+)?)\s*(mm|cm|\"|inches|inch|in)?", text, re.I)
    if len(parts) != 3:
        return None
    # "540 x 320 x 40 mm": a unit written only once at the end applies to all three
    last_unit = parts[2][1]
    if last_unit and not parts[0][1] and not parts[1][1]:
        parts = [(n, last_unit) for n, _ in parts]
    return tuple(round(_length_cm(float(n), u), 1) for n, u in parts)


NORMALIZERS = {
    "brand": brand, "screen_size": screen_size, "refresh_rate": refresh_rate,
    "resolution": resolution, "color": color, "panel_type": panel_type,
    "ports": ports, "dimensions": dimensions,
}


def normalize(field, raw):
    return NORMALIZERS[field](raw)
