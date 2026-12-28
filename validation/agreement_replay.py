"""Agreement between sites, replayed on runs we already have (Phase 7, item 1).

Saved pages and saved model answers only: no network, no credits, no model call. For every
filled value the answer key can grade (port counts left out: they always go to a person, D139):
the sites for it, the sites against it, the tier (enrichment/agreement.py), and whether it is right.

One category per process (the category is set once), so run it per category, then summarise:

  .venv/bin/python validation/agreement_replay.py run <category> <tag>     e.g. bookcases all20f
  .venv/bin/python validation/agreement_replay.py summary <tag> [<tag> ...]

Tags of the 85 earlier products: all20f (the 45 newer), all20o (the 40 older).
Output: data/validation/agreement_<tag>_<category>.csv (local only).
"""
import collections
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("ENRICH_FIXES", "all")   # as the runs were made (--fixes all)
sys.path[:0] = [".", "validation"]
csv.field_size_limit(10 ** 9)

DATA = Path("data/validation")
COLUMNS = ["tag", "category", "product_id", "field", "value", "key", "grade", "confidence", "pages",
           "sites_for", "sites_against", "brand_against", "against_values", "tier"]


def grades_for(category, tag, out_rows, fresh):
    """(product, field) -> (right / wrong / near miss, the key's value), with each set's own scorer."""
    grades, ids, out = {}, [r["product_id"] for r in out_rows], {r["product_id"]: r for r in out_rows}
    if not fresh and category == "monitors":   # the 10 test monitors: the Icecat key
        from enrichment.score import extracted_only, load_answers, score
        answers = {p: a for p, a in load_answers("test").items() if p in set(ids)}
        for d in extracted_only(score(out_rows, answers)):
            if not d["field"].startswith("ports") and d["outcome"] in ("right", "wrong"):
                grades[d["product_id"], d["field"]] = (d["outcome"], d["expected"])
        return grades
    if fresh:
        import score_fresh as scorer
    else:
        import score_round_b as scorer
    key = scorer.load_key()
    for pid in ids:
        for field, expected in key.get(pid, {}).items():
            got = out[pid].get(field + "_value", "").strip()
            if field != "ports" and expected.lower() != "unknown" and got:
                grades[pid, field] = (scorer.grade(field, got, expected), expected)
    return grades


def held_set(ids, files):
    """The product file of a test whose runs share their searches (the clean test, the never-seen
    test) that holds all these products; None for the earlier 85."""
    for path in files:
        if path.exists() and set(ids) <= {r["product_id"] for r in csv.DictReader(path.open())}:
            return path
    return None


def forget_blocks(pages):
    """A page the run logged as passed is loaded again from its saved file, whatever its site did
    later. Without this a site that let us read 19 pages and then blocked us, in the same run, lost
    all 19 on the way to the deciding step (run E, one product; found 2026-12-28)."""
    pages.skip.clear()
    pages.slow.clear()
    pages.walled.clear()


def replayed(category, tag, live=False):
    """The runs replayed from saved pages and saved model answers: (products, their finished rows,
    read_pages(row) -> [(page, what the reader took from it)], pages that no longer pass, the ask).
    Sets the category, so one category per process.

    The clean test's products also get every saved copy we hold that passes our page checks, not
    only the 3 per product the run read (D146). live=True: the local model reads the copies that
    have no saved answer yet (free; the answers are saved, so the next replay needs no model)."""
    import round_a as ra
    import round_b as rb
    out_rows = list(csv.DictReader(open(DATA / f"round_b_{tag}_{category}.csv")))
    ids = [r["product_id"] for r in out_rows]
    fresh = ids[0].startswith("N")
    # the clean test's 40 products have their own product file, searches and page outcomes, and
    # their runs read the provider's saved copies (test only, D124, D144)
    # (also the never-seen test's products, run E: the same mechanics, their own product file)
    held_file = held_set(ids, (rb.CLEAN, rb.NEW))
    clean = held_file is not None
    logged = [r for r in csv.DictReader(open(rb.PAGES_LOG)) if r["tag"] == tag]
    copies = clean and any(r["query_type"] == "copy" for r in logged)   # was the run made with copies?
    if clean:
        ra.PRODUCTS = held_file
        os.environ["ENRICH_FIXES"] = "all,third_party_copy" if copies else "all"   # read when the engine is first imported
    elif not fresh and category == "monitors":   # as the runs: only the old monitors used the short titles
        ra.PRODUCTS = rb.SHORT_TITLES
    rows = ra.products(ids)
    ra.use_category(category)

    from enrichment import llm, page_checks, steps
    from enrichment import matching as mt
    from enrichment.extract import LLMError
    from enrichment.prompt import PROMPT_VERSION

    llm.CONTEXT_TOKENS = 16384

    def not_saved(_):
        raise LLMError("not saved")

    ask = rb.CachedAsk(llm.ask if live else not_saved, llm.model_id())
    same_set = set(ids) | {r["product_id"] for r in csv.DictReader(ra.PRODUCTS.open())
                           if r["category"] == category and r["product_id"].startswith("N") == fresh}
    mt.use_corpus([x.get("title") or "" for raw in ((rb.RAW_HELD,) if clean else (rb.RAW_A, rb.RAW_LONG)) if raw.exists()
                   for line in raw.open() for r in [json.loads(line)]
                   if r["product_id"] in same_set and (not clean or r["query_type"] == "first")
                   for x in r["results"]])   # word rarity exactly as round_b.main builds it
    pages = steps.Pages(rb.PAGES, [rb.STATUS_A, rb.STATUS_B], rb.STATUS_B, True, rb.OUTCOMES if clean else None)
    passed = [r for r in logged if r["result"] == "pass"]
    # D146: results we could not download ourselves; what the provider holds of them is judged below.
    # Only for a run made with copies: the tool as shipped has none (D144).
    not_had = [r for r in logged if r["query_type"] != "copy" and steps.could_not_get(r["result"])] if copies else []
    run_info = {"run_id": "agreement", "model": llm.model_id(), "prompt_version": PROMPT_VERSION + "-page"}
    dropped = []

    def read_pages(row):
        icecat_id = ra.icecat_id(row)
        icecat = page_checks.load_icecat(icecat_id) if icecat_id else None
        read, seen = [], set()
        for r in passed:
            if r["product_id"] != row["product_id"] or r["url"] in seen:
                continue
            seen.add(r["url"])
            if r["query_type"] == "copy":   # what the search provider holds of a page we could not get
                held = {c["url"]: c for query_type in ("loose", "first") for c in steps.rank_results(
                    row, rb.saved_results(rb.RAW_HELD, row["product_id"], query_type) or [])}
                page = steps.check_copy(row, held[r["url"]], r["http"], icecat) if r["url"] in held else None
                page = page or {"result": "the copy is no longer held"}
            else:
                forget_blocks(pages)
                page = steps.check_page(row, {"url": r["url"], "kind": r["kind"]}, pages, None, icecat)
            if page["result"] != "pass":
                dropped.append(r["url"])
                continue
            read.append((page, steps.read_values(row, page, ask, run_info)))
        held = None
        for r in not_had:
            if r["product_id"] != row["product_id"] or r["url"] in seen:
                continue
            seen.add(r["url"])
            if held is None:
                held = {c["url"]: c for query_type in ("loose", "first") for c in steps.rank_results(
                    row, rb.saved_results(rb.RAW_HELD, row["product_id"], query_type) or [])}
            page = steps.check_copy(row, held[r["url"]], r["result"], icecat) if r["url"] in held else None
            if page and page["result"] == "pass":
                read.append((page, steps.read_values(row, page, ask, run_info)))
        return read, len(seen)

    return rows, {r["product_id"]: r for r in out_rows}, read_pages, dropped, ask, fresh


def run(category, tag):
    rows, out, read_pages, dropped, ask, fresh = replayed(category, tag)
    from enrichment import agreement, steps
    from enrichment.category import CATEGORY
    from enrichment.compare import same_value
    from enrichment.normalize import FIELDS

    grades = grades_for(category, tag, list(out.values()), fresh)
    counts_fields = [f for f in FIELDS if CATEGORY.type_of(f) == "counts"]
    written = []
    for row in rows:
        pid = row["product_id"]
        read, n_pages = read_pages(row)
        found = agreement.for_product(out[pid], read, FIELDS, same_value, steps.host, counts_fields)
        for (p, field), (grade, expected) in grades.items():
            if p != pid:
                continue
            a = found[field]
            written.append({"tag": tag, "category": category, "product_id": pid, "field": field,
                            "value": out[pid][field + "_value"], "key": expected, "grade": grade,
                            "confidence": out[pid].get(field + "_confidence") or "", "pages": n_pages,
                            "sites_for": ",".join(a["sites_for"]), "sites_against": ",".join(a["sites_against"]),
                            "brand_against": a["brand_against"], "against_values": ",".join(a["against_values"]),
                            "tier": a["tier"]})
    path = DATA / f"agreement_{tag}_{category}.csv"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(written)
    print(f"{tag} {category}: products {len(rows)}, graded values {len(written)}, pages that no longer pass "
          f"{len(dropped)}, answers not saved {ask.calls}, answers from cache {ask.hits} -> {path}")


def summary(tags):
    rows = [r for tag in tags for path in sorted(DATA.glob(f"agreement_{tag}_*.csv")) for r in csv.DictReader(path.open())]
    groups = [("all", rows)] + [(tag, [r for r in rows if r["tag"] == tag]) for tag in tags if len(tags) > 1]
    for name, sub in groups:
        print(f"\n== {name}: {len(sub)} filled, graded values (port counts left out)")
        for tier in ("trusted", "sampled", "person"):
            g = [r for r in sub if r["tier"] == tier]
            right = sum(r["grade"] == "right" for r in g)
            share = f"{right / len(g):.0%}" if g else "-"
            print(f"  {tier:<8} {right:>3} of {len(g):<3} right ({share}); {len(g) / len(sub):.0%} of filled values")
    print("\nnot right in the trusted and sampled tiers:")
    for r in rows:
        if r["grade"] != "right" and r["tier"] != "person":
            print(f"  {r['tier']:<8} {r['tag']} {r['category']} {r['product_id']} {r['field']}: ours {r['value']}, "
                  f"key {r['key']} ({r['grade']}); for: {r['sites_for']}; against: {r['against_values'][:100]}")
    by_cat = collections.Counter((r["category"], r["tier"]) for r in rows)
    print("\nper category (trusted, sampled, person):")
    for cat in sorted({r["category"] for r in rows}):
        print(f"  {cat:<11} {by_cat[cat, 'trusted']:>3} {by_cat[cat, 'sampled']:>3} {by_cat[cat, 'person']:>3}")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 3 and sys.argv[1] == "summary":
        summary(sys.argv[2:])
    else:
        raise SystemExit(__doc__)
