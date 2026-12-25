"""The Phase 5 steps as separate tools (Phase 6, done criterion 1).

Until now these ran only inside validation/round_b.py, in one fixed order. Here each one
stands alone, so two callers can share them (D102): the fixed pipeline, which calls them in
its fixed order, and the agent, where a model picks the order.

  rank_results(row, results)      search results -> the ones worth opening, best source first
  Pages.get(pid, url, context)    one page's content, from disk or the web
  check_page(row, candidate, ...) open one page: is it one page about our product, with specs?
  read_values(row, page, ...)     the model reads our fields from a page (one call, all fields)
  add_values(out, page_out, ...)  put a page's values into the product's row, with their caps

None of them decides what happens next. That is the caller's job.
Import this module only after the category is set (round_a.use_category): the engine reads
the category's settings once, when it is imported.
"""

import csv
import hashlib
import re
import time
from urllib.parse import urlparse

from enrichment import fixes
from enrichment import matching as mt
from enrichment import page_checks as pc
from enrichment import page_tier as pt
from enrichment.category import CATEGORY
from enrichment.confidence import add_levels
from enrichment.extract import process_row
from enrichment.library_fetch import fetch
from enrichment.page_search import off_limits
from enrichment.page_verify import parts

PASS = 0.55    # set on 116 labeled dev monitor pages (validation/tune_pass_mark.py): 64 accepted, 1 wrong
STRONG = 0.8   # below this, values are capped at medium (they go to review)
REFUSED = {"401", "403", "429"}
PAUSE_SECONDS = 2   # between downloads, to be polite
STATUS_FIELDS = ["product_id", "url", "file", "http", "result"]


# --- after a search --------------------------------------------------------
def rank_results(row, results):
    """The results worth opening: brand and enough of our identity words, or a real code.
    Brand's own site first, then spec pages and PDFs, then the rest."""
    out, seen = [], set()
    for r in results:
        url = r.get("url") or ""
        if not url or url in seen or off_limits(url):
            continue
        seen.add(url)
        kept, why = mt.keep_result(row, r)
        if kept:
            out.append({"url": url, "kind": mt.kind_of_source(url, row["brand"]), "why": why})
    rank = {"brand site": 0, "spec page": 1, "other": 2}
    return sorted(out, key=lambda c: rank[c["kind"]])   # stable: search order within a rank


# --- opening a page --------------------------------------------------------
def host(url):
    return urlparse(url).hostname or ""


class Pages:
    """Pages already downloaded, and sites that refused us.

    folder: where page files live. known: status files to read at the start. status: the file
    new downloads are written to. offline: saved pages only, no network.
    """

    def __init__(self, folder, known, status, offline=False):
        self.folder, self.status, self.offline = folder, status, offline
        self.files, self.http, self.skip = {}, {}, set()
        for path in known:
            if path.exists():
                for r in csv.DictReader(path.open()):
                    if r.get("file"):
                        self.files[r["url"]] = r["file"]
                    self.http[r["url"]] = r.get("http", "")
                    if str(r.get("http")) in REFUSED or str(r.get("result", "")).startswith("blocked"):
                        self.skip.add(host(r["url"]))

    def get(self, pid, url, context):
        """(body or None, http). http says why when there is no body."""
        if url in self.files and (self.folder / self.files[url]).exists():
            return (self.folder / self.files[url]).read_bytes(), self.http.get(url, "200")
        # a blocked site is skipped before the offline check, so an offline rerun spends its
        # download tries like the online run did (found 2026-12-16: skullcandy.com's unsaved
        # pages used all 5 tries offline, and the saved quill.com page was never reached)
        if host(url) in self.skip:
            return None, "skipped: site blocked earlier"
        if self.offline:
            return None, "offline: not saved"
        http, _, body = fetch(url, context)
        time.sleep(PAUSE_SECONDS)
        name = ""
        if body:
            name = f"{pid}__{hashlib.sha1(url.encode()).hexdigest()[:10]}.{'pdf' if body[:5] == b'%PDF-' else 'html'}"
            (self.folder / name).write_bytes(body)
            self.files[url] = name
        elif str(http) in REFUSED or "timed out" in str(http):
            self.skip.add(host(url))
        self.http[url] = http
        self.save(pid, url, name, http, "" if body else
                  ("blocked" if host(url) in self.skip else f"no content ({http})"))
        return (body or None), http

    def save(self, pid, url, file, http, result):
        new = not self.status.exists()
        with self.status.open("a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=STATUS_FIELDS)
            if new:
                writer.writeheader()
            writer.writerow({"product_id": pid, "url": url, "file": file, "http": http, "result": result})


def check_page(row, candidate, pages, context, icecat=None):
    """Open one page and judge it. Returns a dict with "result" in plain words; "pass" means it
    is one page about our product, with enough of our fields. Only then is the text kept.

    icecat: the answer key's own text, for the copy check (the 10 golden monitors only).
    """
    url, kind = candidate["url"], candidate["kind"]
    body, http = pages.get(row["product_id"], url, context)
    rec = {"url": url, "kind": kind, "file": pages.files.get(url, ""), "http": http}
    if str(http).startswith("skipped"):
        return {**rec, "result": "skipped: site blocked earlier"}
    if not body:
        return {**rec, "result": f"no content ({http})"}
    head, text = parts(body)
    if pc.is_bot_check(head, text):
        pages.skip.add(host(url))
        return {**rec, "result": "blocked: bot check"}
    if pc.is_search_results(head):
        return {**rec, "result": "rejected: search results"}
    if kind != "brand site" and pc.is_review_page(head, url):
        return {**rec, "result": "rejected: review or blog"}
    if icecat is not None and pc.icecat_copy_score(text, icecat) >= pc.COPY_THRESHOLD:
        return {**rec, "result": "rejected: Icecat copy"}
    if fixes.on("one_product") and (why_not := mt.not_one_product(head, url)):
        return {**rec, "result": f"rejected: {why_not}"}
    s = mt.score(row, head, text, url, body[:5] == b"%PDF-")
    ok, hits = mt.useful(text)
    result = "pass" if s["score"] >= PASS and ok else ("not useful" if s["score"] >= PASS else "low score")
    rec.update({"result": result, "score": s["score"], "recall": s["recall"],
                "precision": s["precision"], "useful": hits, "why": s["why"]})
    return {**rec, "text": text} if result == "pass" else rec


def best_page(passing):
    """The passing page with the highest match score x source trust, or None."""
    return max(passing, key=lambda p: p["score"] * mt.TRUST[p["kind"]]) if passing else None


# --- reading a page --------------------------------------------------------
def read_values(row, page, ask, run_info):
    """The model reads all our fields from one page; every value passes the quote and value checks."""
    return process_row({"product_id": row["product_id"], "brand": row["brand"],
                        "model_number": row["model_number"], "page": mt.spec_window(page["text"])},
                       ask, run_info)


def add_values(out, page_out, page):
    """The product's row with this page's values put in. A page value replaces a text value.

    Values are capped at medium unless the page is the brand's own site and a strong match.
    """
    note = f"page: {page['kind']} score {page['score']}: {page['url']}"
    if page_out["overall_status"] == "error":
        out = add_levels(pt.flag(out, [note, f"page error: {page_out['error']}"]))
        out["needs_review"] = "true"
        return out
    out = add_levels(pt.flag(pt.merge(out, page_out), [note]), page_found=True)
    strong_brand_page = page["kind"] == "brand site" and page["score"] >= STRONG
    # D92 finding 4: both halves must be strong for high; one perfect half no longer
    # carries a missing "Club" or an extra "with doors"
    weak_half = fixes.on("variant_cap") and min(page.get("recall", 1), page.get("precision", 1)) < STRONG
    if not strong_brand_page or weak_half:
        pt.cap_other_source(out, page_out)   # high -> medium for values from this page
    if fixes.on("say_no") and strong_brand_page:
        say_no(out, mt.spec_window(page["text"]))
    return out


def say_no(out, page_text):
    """D92 finding 15: a yes/no field that the brand's own full spec page never mentions is "no"
    (pages say "noise cancelling" when there is some, rarely "no noise cancelling"). Medium at
    most: it is read from silence, not from a quote."""
    full, _ = mt.useful(page_text, 3)
    if not full:
        return
    for name, field in CATEGORY.fields.items():
        values = {v["value"]: v["pattern"] for v in field.get("values", [])}
        if set(values) != {"yes", "no"} or out.get(f"{name}_value"):
            continue
        if re.search(values["yes"], page_text or "", re.I) or re.search(values["no"], page_text or "", re.I):
            continue   # the page talks about it: only a quote may fill it
        out.update({f"{name}_value": "no", f"{name}_status": "found", f"{name}_source": "page",
                    f"{name}_evidence": "(not mentioned on the brand's full spec page)",
                    f"{name}_confidence": "medium",
                    f"{name}_reason": "no: not mentioned on the brand's full spec page (D92)"})
