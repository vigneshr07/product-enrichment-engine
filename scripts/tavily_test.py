"""The 10-product Tavily test (D66), dev products only; test products stay untouched.

  pick:   5 products that already have a usable page (the "known" ones) and 5 without one,
          Acer among them; different brands, drawn at random with a fixed seed so the
          choice is not ours.
  report: after page_search and page_verify, per product: did Tavily's results give a
          usable page, was it the known page, and which pages passed the checks (to be
          looked at by hand for wrong products).

Pass rule, set before the run: a usable page of the right product for at least 4 of the
5 known, and 0 wrong-product pages among everything the checks accept.

Run:  uv run python scripts/tavily_test.py pick
      uv run python scripts/tavily_test.py report
"""

import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from enrichment.library import build_index, library_page_for  # noqa: E402

PICK = Path("data/tavily_test_products.csv")
SEED = 15


def norm(url):
    url = url.lower().split("#")[0].split("?")[0].rstrip("/")
    return url.replace("https://", "").replace("http://", "").replace("www.", "")


def pick():
    index = build_index()
    status = {r["product_id"]: r for r in csv.DictReader(Path("data/library_status.csv").open())}
    known, without = [], []
    for r in csv.DictReader(Path("data/golden/dev_input.csv").open()):
        text, reason, page_id = library_page_for(r, index)
        if text is None:
            without.append({**r, "group": "without", "known_url": ""})
        else:
            url = status.get(page_id, {}).get("final_url", "")
            known.append({**r, "group": "known", "known_url": url})
    rng = random.Random(SEED)
    rng.shuffle(known)
    rng.shuffle(without)

    def distinct(pool, n, brands):
        chosen = []
        for r in pool:
            if r["brand"] not in brands:
                chosen.append(r)
                brands.add(r["brand"])
            if len(chosen) == n:
                break
        return chosen

    chosen_known = distinct(known, 5, set())
    acer = next(r for r in without if r["brand"] == "Acer")
    chosen_without = [acer] + distinct([r for r in without if r is not acer], 4, {"Acer"})
    rows = chosen_known + chosen_without
    with PICK.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "group", "brand", "name", "known_url"])
        writer.writeheader()
        writer.writerows({k: r[k] for k in writer.fieldnames} for r in rows)
    for r in rows:
        print(f"{r['group']:8} {r['product_id']:14} {r['brand'][:10]:10} {r['name'][:60]}")
    print("ids:", " ".join(r["product_id"] for r in rows))


def report():
    chosen = list(csv.DictReader(PICK.open()))
    checked = list(csv.DictReader(Path("data/library_4b_status.csv").open()))
    for c in chosen:
        pages = [r for r in checked if r["product_id"] == c["product_id"]]
        usable = [r for r in pages if r["result"] == "usable"]
        exact = any(norm(r["url"]) == norm(c["known_url"]) for r in pages) if c["known_url"] else None
        print(f"\n{c['group']:8} {c['product_id']:14} {c['brand']}  {c['name'][:55]}")
        if c["known_url"]:
            print(f"  known page: {c['known_url']}  (in Tavily's results: {'yes' if exact else 'no'})")
        print(f"  candidates {len(pages)}, usable {len(usable)}")
        for r in pages:
            print(f"   {r['result'][:24]:24} {r['source']:19} specs {r['specs'] or '-':>3} "
                  f"copy {r['copy_score'] or '-':>4}  {r['url'][:90]}")


if __name__ == "__main__":
    {"pick": pick, "report": report}[sys.argv[1]]()
