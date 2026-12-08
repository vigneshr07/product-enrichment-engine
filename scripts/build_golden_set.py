"""Build the golden set from Open Icecat (Phase 0).

Three steps, each safe to re-run (finished work is skipped):

    uv run python scripts/build_golden_set.py index   # list all monitors in Icecat
    uv run python scripts/build_golden_set.py fetch   # download a sample of them
    uv run python scripts/build_golden_set.py build   # make input + hidden answers, split dev/test

Follows the leakage rule in docs/requirements.md: input never contains Icecat text
that was generated from the spec fields.
"""

import csv
import gzip
import html
import io
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from icecat_common import PROJECT, RAW_DIR, credentials

MONITOR_CATEGORY = "222"  # Icecat category "Computer Monitors"
INDEX_URL = "https://data.icecat.biz/export/freexml/EN/files.index.csv.gz"
API_URL = "https://live-origin.icecat.biz/api"  # manual: use origin for bulk

INDEX_FILE = RAW_DIR / "monitors_index.csv"
PRODUCTS_DIR = RAW_DIR / "products"
GOLDEN_DIR = PROJECT / "data" / "golden"
IDS_FILE = GOLDEN_DIR / "ids.csv"  # committed: freezes which monitors are in the set

SAMPLE_SIZE = 260        # fetch extra; some will fail or be unusable
TARGET_SIZE = 200        # golden set size (spec section 5)
MAX_PER_BRAND = 30       # so one brand can't dominate the set
TEST_SHARE = 0.5         # half dev, half test
SEED = 42                # same random choices every run
PAUSE_SECONDS = 0.5      # be polite to Icecat


# ---------- step 1: index ----------

def step_index():
    """Stream Icecat's full index and keep only monitors. Saves a small CSV."""
    if INDEX_FILE.exists():
        print(f"already done: {INDEX_FILE.relative_to(PROJECT)}")
        return
    _, token = credentials()
    request = urllib.request.Request(INDEX_URL, headers={"api-token": token})
    seen, kept, rows_read = set(), [], 0
    with urllib.request.urlopen(request, timeout=300) as response:
        lines = io.TextIOWrapper(gzip.GzipFile(fileobj=response), encoding="utf-8", errors="replace")
        reader = csv.DictReader(lines, delimiter="\t", quoting=csv.QUOTE_NONE)
        for row in reader:
            rows_read += 1
            if rows_read % 2_000_000 == 0:
                print(f"  read {rows_read:,} rows, {len(kept)} monitors so far")
            if row.get("catid") != MONITOR_CATEGORY or row["product_id"] in seen:
                continue
            seen.add(row["product_id"])
            kept.append({
                "icecat_id": row["product_id"],
                "brand": row["m_supplier_name"],
                "part_code": row["m_prod_id"] or row["prod_id"],
                "quality": row["quality"],
                "on_market": row["on_market"],
                "updated": row["updated"],
            })
    INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(INDEX_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(kept[0]))
        writer.writeheader()
        writer.writerows(kept)
    print(f"read {rows_read:,} index rows; {len(kept)} monitors saved to {INDEX_FILE.relative_to(PROJECT)}")


# ---------- step 2: fetch ----------

def choose_sample():
    """Pick monitors at random: on the market, editor-checked, fixed seed.

    The brand cap is applied later in build, because the index often leaves
    the brand blank; the fetched product has the real brand.
    """
    with open(INDEX_FILE) as f:
        rows = [r for r in csv.DictReader(f) if r["on_market"] == "1" and r["quality"] == "ICECAT"]
    random.Random(SEED).shuffle(rows)
    return rows[:SAMPLE_SIZE], len(rows)


def fetch_one(icecat_id, username, token):
    params = urllib.parse.urlencode({
        "lang": "EN", "shopname": username, "icecat_id": icecat_id,
        "content": "generalinfo,featuregroups",
    })
    request = urllib.request.Request(f"{API_URL}?{params}", headers={"api-token": token})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        try:
            return json.loads(error.read().decode("utf-8", "replace"))
        except json.JSONDecodeError:
            return {"Code": error.code, "Message": "non-JSON error"}


def frozen_ids():
    """The frozen golden set: {icecat_id: split}, or None if not created yet."""
    if not IDS_FILE.exists():
        return None
    with open(IDS_FILE) as f:
        return {r["icecat_id"]: r["split"] for r in csv.DictReader(f)}


def step_fetch():
    frozen = frozen_ids()
    if frozen:   # set is frozen: fetch exactly those monitors, never a new sample
        sample = [{"icecat_id": i} for i in frozen]
        print(f"golden set is frozen ({IDS_FILE.relative_to(PROJECT)}); fetching any missing of {len(sample)}")
    else:
        sample, eligible = choose_sample()
        print(f"{eligible} eligible monitors; fetching {len(sample)}")
    username, token = credentials()
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    ok = failed = skipped = 0
    for i, r in enumerate(sample, 1):
        path = PRODUCTS_DIR / f"{r['icecat_id']}.json"
        if path.exists():                       # already fetched: skip (safe re-run)
            skipped += 1
            continue
        body = fetch_one(r["icecat_id"], username, token)
        path.write_text(json.dumps(body))
        if body.get("msg") == "OK":
            ok += 1
        else:
            failed += 1
        if i % 20 == 0:
            print(f"  {i} of {len(sample)} ({ok} ok, {failed} failed, {skipped} already had)")
        time.sleep(PAUSE_SECONDS)
    print(f"done: {ok} ok, {failed} failed, {skipped} already had")


# ---------- step 3: build ----------

# Icecat feature names for each of our 8 fields (answer key, raw values)
ANSWER_FEATURES = {
    "screen_size": ["Display diagonal"],
    "refresh_rate": ["Maximum refresh rate"],
    "resolution": ["Display resolution"],
    "color": ["Product colour"],
    "panel_type": ["Panel type"],
    "dimensions": ["Width (without stand)", "Height (without stand)", "Depth (without stand)"],
}
PORT_FEATURES = {  # our port type -> Icecat feature name
    "HDMI": "HDMI ports quantity",
    "DP": "DisplayPorts quantity",
    "USB-C": "USB Type-C downstream ports quantity",
    "USB-A": "USB Type-A downstream ports quantity",
    "USB-C up": "Number of USB Type-C upstream ports quantity",   # added 2026-12-07 (ports split)
    "USB-B up": "Number of USB Type-B upstream ports quantity",
    "Thunderbolt": "Thunderbolt 4 ports quantity",
    "VGA": "VGA (D-Sub) ports quantity",
    "DVI": "DVI ports quantity",
    "Audio": "Headphone outputs",
}
PORT_NO_FEATURES = {  # yes/no features: "No" means a count of 0
    "HDMI": "HDMI",
    "DVI": "DVI port",
}


def strip_html(text):
    text = re.sub(r"<br\s*/?>|</p>|</li>", "\n", text or "", flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", text)).strip()


def features_by_name(data):
    out = {}
    for group in data.get("FeaturesGroups", []):
        for f in group.get("Features", []):
            out[f["Feature"]["Name"]["Value"]] = f.get("PresentationValue", "")
    return out


def family_name(gi):
    family = gi.get("ProductFamily")
    if isinstance(family, dict):
        family = family.get("Value")
    return family or ""


def seller_style_name(gi):
    """Brand + series + model, like a plain seller title. No specs.

    Never uses Icecat's generated title or the brand-written long name,
    both of which carry the spec values (see spec: leakage rule).
    """
    brand, family, model = gi.get("Brand", ""), family_name(gi), gi.get("ProductName", "")
    parts = [brand]
    if family and family.lower() not in model.lower():
        parts.append(family)
    if model.lower().startswith(brand.lower()):
        parts = parts[1:]          # model name already starts with the brand
    parts.append(model)
    return " ".join(p for p in parts if p)


def make_rows(icecat_id, data):
    gi = data["GeneralInfo"]
    desc = gi.get("Description") or {}
    feats = features_by_name(data)
    gtins = gi.get("GTIN") or []

    input_row = {   # leakage rule: plain seller-style name, no spec-bearing titles
        "product_id": f"ic-{icecat_id}",
        "name": seller_style_name(gi),
        "description": strip_html(desc.get("LongDesc", "")),
        "model_number": gi.get("BrandPartCode", ""),
        "gtin": gtins[0] if gtins else "",
        "brand": gi.get("Brand", ""),
    }
    answer = {"product_id": input_row["product_id"], "icecat_id": icecat_id,
              "brand": gi.get("Brand", "")}
    for field, names in ANSWER_FEATURES.items():
        values = [feats.get(n, "") for n in names]
        answer[field] = " x ".join(values) if all(values) else ""
    ports = []
    for port_type, name in PORT_FEATURES.items():
        if name in feats:
            ports.append(f"{port_type}:{feats[name]}")
        elif feats.get(PORT_NO_FEATURES.get(port_type, "")) == "No":
            ports.append(f"{port_type}:0")  # spec rule 3: an explicit "No" is 0, not missing
    answer["ports"] = "; ".join(ports)
    answer["title_for_reference_only"] = gi.get("Title", "")  # never goes in input
    return input_row, answer


def step_build():
    frozen = frozen_ids()
    reasons = {}
    if frozen:   # rebuild exactly the frozen set
        files = [PRODUCTS_DIR / f"{i}.json" for i in frozen]
        missing = [p for p in files if not p.exists()]
        if missing:
            raise SystemExit(f"{len(missing)} frozen products not fetched yet; run the fetch step")
    else:
        files = sorted(PRODUCTS_DIR.glob("*.json"), key=lambda p: int(p.stem))

    good = []
    for path in files:
        body = json.loads(path.read_text())
        if body.get("msg") != "OK":
            reasons["fetch failed"] = reasons.get("fetch failed", 0) + 1
            continue
        good.append(make_rows(path.stem, body["data"]))

    if frozen:
        splits = {s: [p for p in good if frozen[p[1]["icecat_id"]] == s] for s in ("test", "dev")}
    else:        # first build: sample, cap brands, split, then freeze
        random.Random(SEED).shuffle(good)
        per_brand, capped = {}, []
        for pair in good:                   # brand cap, using the real brand
            brand = pair[1]["brand"].lower()
            if per_brand.get(brand, 0) >= MAX_PER_BRAND:
                reasons["brand cap"] = reasons.get("brand cap", 0) + 1
                continue
            per_brand[brand] = per_brand.get(brand, 0) + 1
            capped.append(pair)
        good = capped[:TARGET_SIZE]
        n_test = int(len(good) * TEST_SHARE)
        splits = {"test": good[:n_test], "dev": good[n_test:]}

    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    if not frozen:
        with open(IDS_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["product_id", "icecat_id", "split"])
            for split, rows in splits.items():
                for _, answer in rows:
                    writer.writerow([answer["product_id"], answer["icecat_id"], split])
        print(f"froze the golden set in {IDS_FILE.relative_to(PROJECT)}")
    for split, rows in splits.items():
        for kind, idx in (("input", 0), ("answers", 1)):
            out = GOLDEN_DIR / f"{split}_{kind}.csv"
            with open(out, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0][idx]))
                writer.writeheader()
                writer.writerows(r[idx] for r in rows)
    print(f"{len(files)} fetched files, skipped: {reasons or 'none'}")
    print(f"golden set: {len(good)} monitors -> dev {len(splits['dev'])}, test {len(splits['test'])}")
    print(f"written to {GOLDEN_DIR.relative_to(PROJECT)}/")


if __name__ == "__main__":
    steps = {"index": step_index, "fetch": step_fetch, "build": step_build}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(f"usage: build_golden_set.py [{'|'.join(steps)}]")
    steps[sys.argv[1]]()
