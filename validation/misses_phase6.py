"""Phase 6, for the hand-check in docs/phase6-results.md section 9 (saved files only: no search,
no download, no model call).

For every value the agent did not get right on the fresh 45: what the reader answered on each
usable page it read (from the saved answer cache), what our checks did with it, and where the
key's value sits in the text the reader was given (the window) or in the rest of the page.
The output is for reading by hand; it classifies nothing.

Run:  uv run python validation/misses_phase6.py monitors   (or headphones, bookcases, apparel, furniture)
"""
import sys, csv, json, os, re
os.environ["ENRICH_FIXES"] = "all"
sys.path[:0] = [".", "validation"]
cat = sys.argv[1]
import round_a as ra, round_b as rb
import report_phase6 as R
from enrichment import fixes
ids = [r["product_id"] for r in csv.DictReader(open(f"data/validation/round_b_fresh6agent_{cat}.csv"))]
rows = ra.products(ids); ra.use_category(cat)
from enrichment import steps, llm, extract, matching as mt
llm.CONTEXT_TOKENS = 16384
def no(_): raise extract.LLMError("not saved")
ask = rb.CachedAsk(no, llm.model_id())
info = {"run_id": "round-b-fresh6agent", "model": llm.model_id(), "prompt_version": __import__("enrichment.prompt", fromlist=["x"]).PROMPT_VERSION + "-page"}
allids = set(ids) | {r["product_id"] for r in csv.DictReader(ra.PRODUCTS.open()) if r["category"] == cat and r["product_id"].startswith("N")}
mt.use_corpus([x.get("title") or "" for raw in (rb.RAW_A, rb.RAW_LONG) if raw.exists() for l in raw.open()
               for r in [json.loads(l)] if r["product_id"] in allids for x in r["results"]])
pages = steps.Pages(rb.PAGES, [rb.STATUS_A, rb.STATUS_B], rb.STATUS_B, True)
log = [r for r in csv.DictReader(open("data/validation/round_b_pages.csv")) if r["tag"] == "fresh6agent" and r["result"] == "pass"]
final = {r["product_id"]: r for r in csv.DictReader(open(f"data/validation/round_b_fresh6agent_{cat}.csv"))}
grades = [r for r in R.grades["fresh6agent"] if r["category"] == cat]


def contexts(field, expected, text, n=2, pad=70):
    """Places where the key's value seems to be stated."""
    spots = []
    def add(m):
        spots.append(text[max(0, m.start() - pad):m.end() + pad].replace("\n", " "))
    if field.startswith("ports:"):
        for m in re.finditer(R.PORTS[field[6:]], text, re.I): add(m)
        return spots[:4]
    e = expected
    num = {"screen_size": [1, 2.54], "width": [1, 10, 1 / 2.54], "height": [1, 10, 1 / 2.54], "depth": [1, 10, 1 / 2.54],
           "weight": [1, 1 / 28.3495, 1 / 453.592, 1 / 1000] if cat == "headphones" else [1, 2.20462],
           "battery_life": [1], "refresh_rate": [1], "material_percent": [1], "shelves": [1]}
    if field == "dimensions":
        for want in [float(x) for x in re.findall(r"\d+(?:\.\d+)?", e)][:1]:
            for f in (1, 10, 1 / 2.54):
                for m in re.finditer(r"(?<![\d.])\d+(?:[.,]\d+)?", text):
                    if abs(float(m.group().replace(",", ".")) - want * f) <= 0.003 * want * f + 0.02: add(m)
        return spots[:n]
    if field == "resolution":
        a, b = e.split("x")
        for m in re.finditer(rf"{a}\s*[x×*]\s*{b}", text, re.I): add(m)
        return spots[:n]
    if field in num:
        want0 = float(e)
        for f in num[field]:
            want = want0 * f
            for m in re.finditer(r"(?<![\d.])\d+(?:[.,]\d+)?", text):
                try:
                    v = float(m.group().replace(",", "."))
                except ValueError:
                    continue
                if abs(v - want) <= max(0.011 * want, 0.06 if want < 20 else 0.3) and (field not in ("shelves", "material_percent", "refresh_rate", "battery_life") or v == want):
                    add(m)
        if field in ("shelves", "refresh_rate", "battery_life", "material_percent"):
            unit = {"shelves": r"\s*-?\s*(shel|tier)", "refresh_rate": r"\s*hz", "battery_life": r"\s*-?\s*(h\b|hour|hrs)", "material_percent": r"\s*%"}[field]
            spots[:] = [text[max(0, m.start() - pad):m.end() + pad].replace("\n", " ")
                        for m in re.finditer(r"(?<![\d.])" + re.escape(e) + unit, text, re.I)]
        return spots[:n]
    for m in re.finditer(R.WORDS.get(e, re.escape(e)), text, re.I): add(m)
    return spots[:n]


for row in rows:
    pid = row["product_id"]
    miss = [g for g in grades if g["product_id"] == pid and g["outcome"] not in ("right", "unknown", "unverifiable")]
    mine = [r for r in log if r["product_id"] == pid]
    if not miss or not mine:
        continue
    print(f"\n================ {pid} | {row['name']}")
    read = []
    for r in mine:
        p = steps.check_page(row, {"url": r["url"], "kind": r["kind"]}, pages, None, None)
        if p["result"] != "pass":
            print("  (now", p["result"], r["url"][:70], ")"); continue
        v = steps.read_values(row, p, ask, info)
        window = mt.spec_window(p["text"])
        read.append((r, p, v, window))
        print(f"  PAGE {len(read)}: [{r['kind']} score {r['score']} exact={p.get('exact')}] {r['url'][:110]}  (page {len(p['text'])} chars, window {len(window)}){' READER ERROR ' + v.get('error', '') if v['overall_status'] == 'error' else ''}")
    f = final[pid]
    for g in miss:
        field = g["field"]; base = field.split(":")[0]
        print(f"\n  -- {field}: key={g['expected']!r} got={g['got']!r} [{g['outcome']}, {g['status']}, {g['confidence'] or '-'}] src={g['source'] or '-'}")
        print(f"     final raw={f.get(base + '_raw', '')[:110]!r} reason={f.get(base + '_reason', '')[:170]!r} conflict={f.get(base + '_conflict', '')[:120]!r}")
        for i, (r, p, v, window) in enumerate(read, 1):
            inw = contexts(field, g["expected"], window); inp = contexts(field, g["expected"], p["text"]) if not inw else []
            print(f"     p{i} reader: value={v.get(base + '_value', '')[:60]!r} raw={v.get(base + '_raw', '')[:70]!r} status={v.get(base + '_status', '')} quote={v.get(base + '_evidence', '')[:120]!r} why={v.get(base + '_reason', '')[:110]!r}")
            for c in inw: print(f"        in window: …{c}…")
            for c in inp: print(f"        OUTSIDE window: …{c}…")
            if not inw and not inp: print("        key value not found on this page")
