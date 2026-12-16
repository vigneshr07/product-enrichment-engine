"""Phase 5 (D92 rerun, D95), throwaway: VR's 75-product answer key to the tool's values.

In:  validation/labels/answer_key_75_updated.xlsx (VR, 2026-12-16; one tab per category)
Out: validation/labels/answer_key_75.csv (product_id, field, value, source, notes), the same
     shape as answer_key_30.csv. The old 30 are copied from answer_key_30.csv (VR's new file
     has the same 150 values). The 45 fresh rows get the ids of validation/products.csv
     (matched by exact title) and only the scored fields (brand is never scored).

Free text becomes the words the tool can output, by the agreed field rules. Every change that
is more than a format change is listed below, so it can be checked by eye; the notes column
says "converted: <VR's text>" for each one.

Run:  uv run python -I validation/convert_key_75.py
"""
import csv
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
XLSX = HERE / "labels" / "answer_key_75_updated.xlsx"
OLD = HERE / "labels" / "answer_key_30.csv"
OUT = HERE / "labels" / "answer_key_75.csv"

FIELDS = {
    "Monitors": ["screen_size", "refresh_rate", "resolution", "color", "panel_type", "ports", "dimensions"],
    "Headphones": ["wearing_style", "connection", "noise_cancelling", "battery_life", "weight"],
    "Bookcases": ["material", "width", "height", "depth", "shelves"],
    "Apparel": ["material", "material_percent", "fit", "closure", "care"],
    "Furniture": ["frame_material", "width", "height", "depth", "weight"],
}

# --- judgment calls, by VR's row id ---------------------------------------------------------
# VR's picks, 2026-12-16 ("Yes, use your picks")
CALLS = {
    ("A3", "fit"): ("relaxed", "VR: 'original / relaxed fit'; original is not a fit value"),
    ("A6", "fit"): ("regular", "Barbour's page: 'Product fit: Regular' (D100; was slim, Claude's pick from 'tailored fit')"),
    ("F1", "width"): ("71.88", "Herman Miller's spec page, Size B: width 28.3\" (D100; the key had 27\")"),
    ("F1", "depth"): ("71.88", "VR's note: overall depth 28.3\" = 71.88 cm; 42.55 was the seat depth"),
}
# Monitor dimensions are WITHOUT the stand (monitor settings, D61); if a brand only gives the
# size with the stand, the field is empty. VR's column has sizes with the stand; VR's notes
# have the sizes without it for 7 of the 10.
NO_STAND = {"M1": "61.14 x 35.30 x 5.43", "M2": "81.38 x 36.41 x 12.02", "M4": "71.56 x 42.19 x 10.64",
            "M5": "61.30 x 35.30 x 5.00", "M7": "71.91 x 42.39 x 11.40", "M8": "53.86 x 31.42 x 5.00",
            "M10": "61.50 x 36.70 x 6.98"}   # M3 Apple, M6 Corsair, M9 Planar: with stand only -> unknown
# Ports as the tool counts them (monitor settings: HDMI, DP, USB-C, USB-A, USB-C up, USB-B up,
# Thunderbolt, VGA, DVI, Audio; inputs and outputs both count; RJ45 is not a type). A USB-C
# port that takes video from the computer or charges it (DP Alt Mode, PD to the laptop) is the
# upstream port: "USB-C up". A USB-B port is always upstream.
PORTS = {
    "M1": "HDMI:1; DP:2; USB-C up:2; USB-A:5; Audio:1",   # "2x USB-C (90W PD + upstream)": both read as up
    "M2": "HDMI:1; DP:2; USB-C:2; USB-A:5; Thunderbolt:2",
    "M3": "USB-C:3; Thunderbolt:1",
    "M4": "HDMI:2; DP:1; USB-C:1; USB-A:3; USB-B up:1",
    "M5": "HDMI:2; DP:2; USB-A:2; USB-C up:1; USB-B up:1; Audio:1",
    "M6": "HDMI:2; DP:1; USB-A:4; USB-C up:2; Audio:1",
    "M7": "HDMI:2; DP:1; USB-C:1; USB-A:3; USB-C up:1; Audio:1",
    "M8": "HDMI:1; DP:1; USB-C:1; USB-A:3; USB-B up:1; VGA:1",
    "M9": "VGA:1; DVI:1",
    "M10": "HDMI:2; DP:1; USB-A:2; USB-C up:1; USB-B up:1; Audio:1",
}
# Free text to the tool's values, by the D94 rules (first named, or the field's own rule)
WORDS = {
    "color": {"black / silver": "black", "silver / black": "black", "lunar light (white / black)": "white",
              "white / black": "white", "black": "black"},
    "panel_type": {"ips black": "IPS", "ips": "IPS", "qd-oled": "OLED", "oled": "OLED", "tn": "TN"},
    "fit": {"classic fit": "regular", "regular / modern classic fit": "regular", "regular fit": "regular",
            "regular / regent fit": "regular", "loose fit": "relaxed"},
    "closure": {"button": "buttons", "pullover": "pullover", "hook-and-eye with zip fly": "zip", "zipper": "zip",
                "button placket": "buttons", "zipper and snap storm flap": "zip"},
    "frame_material": {"glass-filled nylon / die-cast aluminum": "plastic", "plastic / steel": "plastic",
                       "engineered hardwood / solid wood": "wood", "solid birch": "wood", "cast aluminum": "metal"},
    "material": {"waxed cotton": "cotton"},   # the base fabric of a waxed fabric (D94 rule)
}
CARE = [("sponge clean", "wipe clean"), ("dry clean only", "dry clean"), ("machine wash", "machine wash"),
        ("hand wash", "hand wash")]   # the first one named in VR's text


def read_xlsx(path):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    z = zipfile.ZipFile(path)
    shared = ["".join(t.text or "" for t in si.iter("{%s}t" % ns["m"]))
              for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)] \
        if "xl/sharedStrings.xml" in z.namelist() else []   # openpyxl files write strings inline
    target = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    out = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", ns):
        t = target[s.get(rid)].lstrip("/")
        rows = []
        for row in ET.fromstring(z.read(t if t.startswith("xl/") else "xl/" + t)).iter("{%s}row" % ns["m"]):
            cells = {}
            for c in row.findall("m:c", ns):
                v = c.find("m:v", ns)
                val = (shared[int(v.text)] if c.get("t") == "s" and v is not None
                       else "".join(x.text or "" for x in c.iter("{%s}t" % ns["m"])) if c.get("t") == "inlineStr"
                       else v.text if v is not None else "")
                n = 0
                for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                    n = n * 26 + ord(ch) - 64
                cells[n - 1] = val
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)] if cells else [])
        out[s.get("name")] = rows
    return out


def number(text):
    return f"{float(text):.2f}".rstrip("0").rstrip(".")


def convert(vr_id, field, raw):
    """(value, note). note is '' for a plain format change."""
    text = raw.strip()
    if (vr_id, field) in CALLS:
        return CALLS[(vr_id, field)][0], f"converted: {text} ({CALLS[(vr_id, field)][1]})"
    if text.lower() == "unknown" or not text:
        return "unknown", ""
    if field == "dimensions":
        if vr_id in NO_STAND:
            return NO_STAND[vr_id], f"converted: {text} is with stand; without stand from VR's note"
        return "unknown", f"converted: {text} is with stand only; the field is the size without stand"
    if field == "ports":
        return PORTS[vr_id], f"converted: {text}"
    if field == "resolution":
        return re.sub(r"\s*x\s*", "x", text), ""
    if field == "material_percent":
        return re.search(r"(\d+)\s*%", text).group(1), f"converted: {text}"
    if field == "care":
        low = text.lower()
        hit = min((low.find(k), v) for k, v in CARE if k in low)[1]
        return hit, f"converted: {text}"
    if field == "weight" and "kg" in text:
        return number(re.search(r"([\d.]+)\s*kg", text).group(1)), ""
    if field == "material" and "/" in text:   # "polyester / cotton blend": the higher share, from material_percent
        return None, text
    if field == "material":   # bookcases and plain apparel materials are already tool words
        value = WORDS["material"].get(text.lower(), text.lower())
        return value, ("" if value == text.lower() else f"converted: {text}")
    if field in WORDS:
        value = WORDS[field].get(text.lower())
        if value is None:
            raise SystemExit(f"{vr_id} {field}: no rule for {text!r}")
        return value, ("" if value.lower() == text.lower() else f"converted: {text}")
    try:
        return number(text), ""
    except ValueError:
        return text, ""


def main():
    book = read_xlsx(XLSX)
    ids = {r["name"].strip(): r["product_id"] for r in csv.DictReader((HERE / "products.csv").open())}
    out = list(csv.DictReader(OLD.open()))
    old_ids = {r["product_id"] for r in out}
    for sheet, fields in FIELDS.items():
        head = book[sheet][0]
        col = {h.split(" (")[0].strip(): i for i, h in enumerate(head)}
        for row in book[sheet][1:]:
            row = row + [""] * (len(head) - len(row))
            vr_id = row[0]
            if vr_id in old_ids:
                continue
            pid = ids[row[col["Product title"]].strip()]
            source = row[col["Source URL"]]
            for field in fields:
                value, note = convert(vr_id, field, row[col[field]])
                if value is None:   # blend: the material with the higher share
                    pct = row[col["material_percent"]]
                    top = max(re.findall(r"(\d+)%\s*([a-z]+)", pct.lower()), key=lambda m: int(m[0]))[1]
                    value, note = {"polyamide": "nylon"}.get(top, top), f"converted: {note} ({pct})"
                out.append({"product_id": pid, "field": field, "value": value, "source": source,
                            "notes": f"VR id {vr_id}" + (f"; {note}" if note else "")})
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["product_id", "field", "value", "source", "notes"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} rows ({len(old_ids)} old products, {len({r['product_id'] for r in out}) - len(old_ids)} fresh) -> {OUT}")


if __name__ == "__main__":
    main()
