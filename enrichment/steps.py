"""The Phase 5 steps as separate tools (Phase 6, done criterion 1).

Until now these ran only inside validation/round_b.py, in one fixed order. Here each one
stands alone, so two callers can share them (D102): the fixed pipeline, which calls them in
its fixed order, and the agent, where a model picks the order.

  Searches.find(pid, query)       one web search in any words; a saved one is free
  rank_results(row, results)      search results -> the ones worth opening, best source first
  Pages.get(pid, url, context)    one page's content, from disk or the web
  check_page(row, candidate, ...) open one page: is it one page about our product, with specs?
  read_values(row, page, ...)     the model reads our fields from a page (one call, all fields)
  add_values(out, page_out, ...)  put a page's values into the product's row, with their caps
  combine.combine_pages(...)      several pages read: one row, disagreements settled (D111)

None of them decides what happens next. That is the caller's job.
Import this module only after the category is set (round_a.use_category): the engine reads
the category's settings once, when it is imported.
"""

import csv
import hashlib
import json
import re
import time
from urllib.parse import urlparse

from enrichment import compare
from enrichment import fingerprint
from enrichment import fixes
from enrichment import matching as mt
from enrichment import page_search
from enrichment import page_checks as pc
from enrichment import page_tier as pt
from enrichment.category import CATEGORY
from enrichment.confidence import add_levels
from enrichment.extract import process_row
from enrichment.library_fetch import fetch
from enrichment.page_verify import parts

PASS = 0.55    # set on 116 labeled dev monitor pages (validation/tune_pass_mark.py): 64 accepted, 1 wrong
STRONG = 0.8   # below this, values are capped at medium (they go to review)
RESULTS = 20   # Tavily's maximum per search, same 1 credit (D82)
REFUSED = {"401", "403", "429"}
PAUSE_SECONDS = 2   # between downloads, to be polite
RETRIES = 1         # D107 (VR): extra tries after a timeout. Refusals are never retried
RETRY_SECONDS = 5   # wait before trying again
STATUS_FIELDS = ["product_id", "url", "file", "http", "result"]


# --- searching -------------------------------------------------------------
class NoCredits(Exception):
    """The search was not made: it would pass the credit limit."""


class Searches:
    """Web searches by their exact words. The same words are paid for once, ever.

    known: files of saved searches to reuse (open searches only: older files do not say which
    site a one-site search was limited to). save_to: the file new ones are added to.
    credits: an object with .used and .cap (1 search = 1 credit). offline: saved ones only.
    """

    def __init__(self, known, save_to, credits, key="", context=None, offline=False, page_text=False):
        self.save_to, self.credits, self.key, self.context, self.offline = save_to, credits, key, context, offline
        self.page_text = page_text   # 6b, test only: new searches also ask for the page text the provider holds
        self.saved = {}
        for path in known:
            if path.exists():
                with path.open() as f:
                    for r in map(json.loads, f):
                        if r["kind"] == "open":
                            self.saved.setdefault(self.words(r["query"]), r["results"])

    @staticmethod
    def words(query):
        return " ".join(query.lower().split())

    def find(self, pid, query):
        """(results, credits spent). Raises NoCredits instead of passing the limit."""
        words = self.words(query)
        if words in self.saved:
            return self.saved[words], 0
        if self.offline:
            raise NoCredits("offline: this search was never made")
        if self.credits.used >= self.credits.cap:
            raise NoCredits(f"credit limit of {self.credits.cap} reached")
        self.credits.used += 1   # counted before the call: a failed search may still be charged
        found = page_search.search(query, self.key, self.context, None, RESULTS, self.page_text)
        results = [{"url": r.get("url"), "title": r.get("title"), "score": r.get("score"),
                    "content": r.get("content") or "",
                    **({"raw_content": r["raw_content"]} if r.get("raw_content") else {})} for r in found]
        self.saved[words] = results
        with self.save_to.open("a") as f:
            f.write(json.dumps({"product_id": pid, "query_type": "agent", "kind": "open", "query": query,
                                "results": results}, ensure_ascii=False) + "\n")
        return results, 1


def rank_results(row, results):
    """The results worth opening: brand and enough of our identity words, or a real code.
    Brand's own site first, then spec pages and PDFs, then the rest."""
    out, seen = [], set()
    for r in results:
        url = r.get("url") or ""
        if not url or url in seen or page_search.off_limits(url):
            continue
        seen.add(url)
        kept, why = mt.keep_result(row, r)
        if not kept and fixes.on("all_results"):
            # VR's idea (try only): the title filter judges a page by its search title alone; open
            # every result and let the page checks decide after the download
            kept, why = True, f"no title filter ({why})"
        kind = mt.kind_of_source(url, row["brand"])
        if kept and fixes.on("skip_hopeless") and pc.never_a_product_page(r.get("title") or "", url, kind):
            continue   # 6b: check_page would reject it after the download anyway, so the download is saved
        if kept:
            candidate = {"url": url, "kind": kind, "why": why}
            if fixes.on("third_party_copy"):
                candidate.update(title=r.get("title") or "", held=held_text(r))
            out.append(candidate)
    rank = {"brand site": 0, "spec page": 1, "other": 2}
    return sorted(out, key=lambda c: rank[c["kind"]])   # stable: search order within a rank


# --- a third party's copy of a page we could not get (6b, test only, D124) ---
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def plain(markdown):
    """Markdown as plain text: images dropped, a link kept as its words, the marks removed."""
    text = _LINK.sub(r"\1", _IMAGE.sub(" ", markdown or ""))
    text = re.sub(r"\*{2,3}|`+|^#{1,6}\s*|^\s*[*+]\s+", " ", text, flags=re.M)   # bold, code, headings, bullets
    text = re.sub(r"(?<![\d\\])\*(?!\d)", " ", text)          # a lone star, but not 1920*1080 and not an escaped one
    text = re.sub(r"\\([_*\[\]()#.!~|\"'-])", r"\1", text)    # a backslash before a mark or an inch mark is dropped
    return re.sub(r" *\n *", "\n", re.sub(r"[ \t]+", " ", text)).strip()


def held_text(result):
    """What the search provider holds of a result's page: the start of the page as it saved it (cut
    at about 10,000 characters), then the passages it matched to our search, which may come from
    further down. The page comes first: the match checks read a page's start, and passages picked
    because they hold our search words would make any page look like ours. Without the page text
    there is nothing to judge whose page it is, so there is no copy."""
    if not result.get("raw_content"):
        return ""
    return plain(result["raw_content"] + "\n\n" + (result.get("content") or ""))


# --- opening a page --------------------------------------------------------
def host(url):
    return urlparse(url).hostname or ""


class Pages:
    """Pages already downloaded, and sites that refused us.

    folder: where page files live. known: status files to read at the start. status: the file
    new downloads are written to. offline: saved pages only, no network.

    A refusal (401, 403, 429) skips the site for everyone. A timeout is tried once more, then
    skips the site for this product only (D107, VR): one slow John Lewis page used to shut out
    all of John Lewis, also in later runs. An offline replay skips what the recorded run skipped.

    shared (6b, the clean test): a record of each address's FIRST outcome in a test (a page file,
    a refusal, a timeout), read and added to by every run of that test. A run replays a recorded
    outcome as if it had happened to itself: the same answer, at the same cost, and its own memory
    of refusing and slow sites starts from what was known before the test (the known files).
    Without it the runs of one test did not meet the same web: a later run got "this site is
    known to refuse us" for free where an earlier run had paid a page to find out, and it tried
    again downloads that had failed once for the earlier run (found by review, 2026-12-27).
    """

    def __init__(self, folder, known, status, offline=False, shared=None):
        self.folder, self.status, self.offline = folder, status, offline
        self.shared, self.first = shared, {}   # first: address -> (file, http) from the shared record
        if shared is not None and shared.exists():
            for r in csv.DictReader(shared.open()):
                self.first.setdefault(r["url"], (r.get("file") or "", str(r.get("http") or "")))
        self.files, self.http, self.skip, self.slow = {}, {}, set(), set()   # slow: (product, site)
        self.walled = set()   # (product, site): it showed a wall or an empty shell in this run (6b)
        for path in known:
            if path.exists():
                for r in csv.DictReader(path.open()):
                    if r.get("file"):
                        self.files[r["url"]] = r["file"]
                    self.http[r["url"]] = r.get("http", "")
                    result, slow = str(r.get("result", "")), "timed out" in str(r.get("http"))
                    if slow and not offline:
                        continue   # a new run gives a slow site a new chance
                    if result == "timed out":
                        self.slow.add((r["product_id"], host(r["url"])))
                    elif str(r.get("http")) in REFUSED or result.startswith("blocked"):
                        self.skip.add(host(r["url"]))   # before D107 a timeout was saved as "blocked"

    def refuses(self, pid, url):
        """We already know this page can't be had: nothing saved, and its site refused us before."""
        # with a shared record a site this run has met refusing is not asked again, saved page or not
        saved = self.shared is None and url in self.files and (self.folder / self.files[url]).exists()
        return not saved and (host(url) in self.skip or (pid, host(url)) in self.slow
                              or (pid, host(url)) in self.walled)

    def get(self, pid, url, context):
        """(body or None, http). http says why when there is no body."""
        if self.shared is not None:
            return self._get_shared(pid, url, context)
        if url in self.files and (self.folder / self.files[url]).exists():
            return (self.folder / self.files[url]).read_bytes(), self.http.get(url, "200")
        # a blocked site is skipped before the offline check, so an offline rerun spends its
        # download tries like the online run did (found 2026-12-16: skullcandy.com's unsaved
        # pages used all 5 tries offline, and the saved quill.com page was never reached)
        if host(url) in self.skip:
            return None, "skipped: site blocked earlier"
        if (pid, host(url)) in self.slow:
            return None, "skipped: site timed out for this product"
        if (pid, host(url)) in self.walled:
            return None, "skipped: site showed a wall for this product"
        if self.offline:
            return None, "offline: not saved"
        body, http, name = self._fetch(pid, url, context)
        self.save(pid, url, name, http, self._in_words(body, http))
        return (body or None), http

    def _fetch(self, pid, url, context):
        """One real download, with its retry: (body, http, file name). Remembers what the site did."""
        for attempt in range(RETRIES + 1):
            http, _, body = fetch(url, context)
            if not re.search("timed out|connection dropped", str(http)) or attempt == RETRIES:
                break
            time.sleep(RETRY_SECONDS)
        time.sleep(PAUSE_SECONDS)
        name = ""
        if body:
            name = f"{pid}__{hashlib.sha1(url.encode()).hexdigest()[:10]}.{'pdf' if body[:5] == b'%PDF-' else 'html'}"
            (self.folder / name).write_bytes(body)
            self.files[url] = name
        elif str(http) in REFUSED:
            self.skip.add(host(url))
        elif "timed out" in str(http):
            self.slow.add((pid, host(url)))
        self.http[url] = http
        return body, http, name

    @staticmethod
    def _in_words(body, http):
        return "" if body else "blocked" if str(http) in REFUSED else \
            "timed out" if "timed out" in str(http) else f"no content ({http})"

    def _get_shared(self, pid, url, context):
        """get() for the runs of one test (see the class text): what this run has itself met comes
        first, then the address's recorded first outcome, and only then a real download, which
        becomes the record for every other run."""
        site = host(url)
        if site in self.skip:
            return None, "skipped: site blocked earlier"
        if (pid, site) in self.slow:
            return None, "skipped: site timed out for this product"
        if (pid, site) in self.walled:
            return None, "skipped: site showed a wall for this product"
        if url in self.first:
            name, http = self.first[url]
        elif url in self.files and (self.folder / self.files[url]).exists():
            name, http = self.files[url], str(self.http.get(url) or "200")   # saved before the test
        elif self.offline:
            return None, "offline: not saved"
        else:
            body, http, name = self._fetch(pid, url, context)
            self.first[url] = (name, str(http))
            self.save(pid, url, name, http, self._in_words(body, http), self.shared)
            return (body or None), http
        if name and (self.folder / name).exists():
            self.files[url] = name
            return (self.folder / name).read_bytes(), http or "200"
        if http in REFUSED:       # the recorded refusal or timeout, met by this run now
            self.skip.add(site)
        elif "timed out" in http:
            self.slow.add((pid, site))
        return None, http

    def save(self, pid, url, file, http, result, path=None):
        path = path or self.status
        new = not path.exists()
        with path.open("a", newline="") as f:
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
    head = text = ""
    if str(http).startswith("skipped"):
        no_page = http
    elif not body:
        no_page = f"no content ({http})"
    else:
        head, text = parts(body)
        no_page = _wall(row, url, head, text, pages)
    if no_page:
        return {**rec, "result": no_page}
    is_pdf = body[:5] == b"%PDF-"
    return _judge(row, rec, head, text, is_pdf, "" if is_pdf else body.decode("utf-8", "replace"), icecat)


COPY_PAGES = 3   # VR: safe to change. Third party's copies read per product, on top of our own pages


def could_not_get(result):
    """We have no page of our own for this result: its site refuses us or is left alone, a wall,
    an empty shell, a failed download."""
    return result.startswith("skipped") or failed(result)


def check_copy(row, candidate, why, icecat=None):
    """6b, test only (third_party_copy, D124): judge what the search provider holds of a page we
    could not get (why: check_page's result for it). The same checks as for a page of our own.
    None when nothing usable is held. Nothing is downloaded.

    The caller decides when a copy is read. In both versions that is after our own pages and on
    top of them, at most COPY_PAGES per product: a copy never takes the place of a page we can
    download, and never changes which searches are made.
    """
    held = candidate.get("held") or ""
    if not held or pc.is_wall("", held) or pc.is_bot_check("", held) or \
            (len(held) < pc.EMPTY_PAGE_MAX and mt.useful(held)[1] == 0):
        return None
    url, title = candidate["url"], candidate.get("title") or ""
    # a PDF's name is in its first lines; the provider's title for one is mostly just its address
    is_pdf = urlparse(url).path.lower().endswith(".pdf") or title.upper().startswith("[PDF]")
    rec = {"url": url, "kind": candidate["kind"], "file": "", "http": f"copy ({why})", "copy": True}
    page = _judge(row, rec, "" if is_pdf else title, held, is_pdf, "", icecat)
    if page["result"] == "pass":
        # A cut and maybe old copy never proves the page is our exact product. So a value that only
        # copies give is low and reviewed (D120), and it has no say against a page that is surely ours (D111).
        page.update(exact=False, exact_why="a third party's copy: " + page["exact_why"])
    return page


def _wall(row, url, head, text, pages):
    """Why a downloaded page is no page at all ("" when it is one): a bot check, a wall, an empty shell."""
    if pc.is_bot_check(head, text):
        pages.skip.add(host(url))
        return "blocked: bot check"
    if fixes.on("walls"):
        # Not the whole site, as above: amazon.com showed a wall on 37 of 44 saved pages and a
        # real page on the other 7, so only this product stops asking it.
        if pc.is_wall(head, text):
            pages.walled.add((row["product_id"], host(url)))
            return "blocked: wall"
        if len(text or "") < pc.EMPTY_PAGE_MAX and mt.useful(text)[1] == 0:
            pages.walled.add((row["product_id"], host(url)))
            return "no content (empty page)"
    return ""


def _judge(row, rec, head, text, is_pdf, raw, icecat):
    """Is this text one page about our product, with enough of our fields? The same checks for a
    page we downloaded and for a third party's copy of one."""
    url, kind = rec["url"], rec["kind"]
    if pc.is_search_results(head):
        return {**rec, "result": "rejected: search results"}
    if kind != "brand site" and pc.is_review_page(head, url):
        return {**rec, "result": "rejected: review or blog"}
    if icecat is not None and pc.icecat_copy_score(text, icecat) >= pc.COPY_THRESHOLD:
        return {**rec, "result": "rejected: Icecat copy"}
    if fixes.on("one_product") and (why_not := mt.not_one_product(head, url, mt.our_words(row))):
        return {**rec, "result": f"rejected: {why_not}"}
    s = mt.score(row, head, text, url, is_pdf)
    ok, hits = mt.useful(text)
    result = "pass" if s["score"] >= PASS and ok else ("not useful" if s["score"] >= PASS else "low score")
    rec = {**rec, "result": result, "score": s["score"], "recall": s["recall"],
           "precision": s["precision"], "useful": hits, "why": s["why"]}
    if result != "pass":
        return rec
    exact, why = fingerprint.check(row, head, text, url, raw, s["other_code"])
    return {**rec, "text": text, "exact": exact, "exact_why": why}


FREE_FAILURES = 5   # VR: safe to change. Walls and failed downloads that cost no page, per product
RICH_STOP = 3       # VR: safe to change. Fields a strong brand page must mention to end the fixed pipeline's search


def failed(result):
    """The look gave no page at all: a wall, a refusal, a timeout, an empty shell."""
    return result.startswith(("blocked", "no content"))


def costs_a_page(result, failures_so_far):
    """Does this look use up one of the product's pages? (Phase 6b, for both versions.)

    A site we already know refuses us never did. With the switch on, a wall or a failed
    download does not either, for the first FREE_FAILURES of a product: the budget is for
    pages we could read. In a replay from saved files, a page that was never saved still
    costs one, so the replay spends its pages as the recorded run did.
    """
    if result.startswith("skipped"):
        return False
    free = fixes.on("free_failures") and failed(result) and "offline" not in result
    return not (free and failures_so_far < FREE_FAILURES)


def best_page(passing):
    """The passing page with the highest match score x source trust, or None."""
    return max(passing, key=lambda p: p["score"] * mt.TRUST[p["kind"]]) if passing else None


# --- reading a page --------------------------------------------------------
def read_values(row, page, ask, run_info):
    """The model reads all our fields from one page; every value passes the quote and value checks."""
    page_row = {"product_id": row["product_id"], "brand": row["brand"],
                "model_number": row["model_number"], "page": mt.spec_window(page["text"])}
    if fixes.on("title_to_reader"):
        # 6b: without it the reader took Size A or C on all 5 Aeron pages; 30 of the fresh 45 have
        # no model number, so nothing else told it which one is ours. Tried on one product first:
        # Size B on all 5 pages, 3 of 4 values right from 0.
        page_row["wanted"] = row["name"]
    return process_row(page_row, ask, run_info)


def page_note(page):
    """The line that says which page a product's values came from."""
    return f"page: {page['kind']} score {page['score']}: {page['url']}" + \
        (" (a third party's copy)" if page.get("copy") else "")


def add_values(out, page_out, page):
    """The product's row with this page's values put in. A page value replaces a text value.

    Values are capped at medium unless the page is the brand's own site and a strong match.
    """
    note = page_note(page)
    if page_out["overall_status"] == "error":
        out = add_levels(pt.flag(out, [note, f"page error: {page_out['error']}"]))
        out["needs_review"] = "true"
        return out
    merged = pt.merge(out, page_out)
    far = title_check(merged, out, page_out) if fixes.on("title_rounding") else []
    out = add_levels(pt.flag(merged, [note]), page_found=True)
    # a third party's copy is never "high": it may be old, and it is cut short
    strong_brand_page = page["kind"] == "brand site" and page["score"] >= STRONG and not page.get("copy")
    # D92 finding 4: both halves must be strong for high; one perfect half no longer
    # carries a missing "Club" or an extra "with doors"
    weak_half = fixes.on("variant_cap") and min(page.get("recall", 1), page.get("precision", 1)) < STRONG
    if not strong_brand_page or weak_half:
        pt.cap_other_source(out, page_out)   # high -> medium for values from this page
    for field in far:
        out[f"{field}_confidence"] = "low"
    # D122: an exact page is ours whatever its match score (the shop's long title lowers it)
    # never from a copy: a page cut short is silent about most things
    if fixes.on("say_no") and not page.get("copy") and (
            strong_brand_page or fixes.on("silent_no") and page["kind"] == "brand site" and page.get("exact")):
        say_no(out, mt.spec_window(page["text"]))
    return out


FAR_NOTE = "far from the size in the title, maybe another product (note)"


def title_check(merged, text_out, page_out):
    """D112 (VR): the seller's title against the page. Rounding is no conflict: the page's value
    stays and nothing is flagged. A big gap is: returns those fields, and marks them with FAR_NOTE."""
    far = []
    for field in CATEGORY.fields:
        if not merged.get(f"{field}_conflict", "").startswith("text: "):
            continue
        title, page, note = text_out[f"{field}_value"], page_out[f"{field}_value"], ""
        if compare.near_title(field, title, text_out[f"{field}_evidence"], page):
            merged[f"{field}_status"], merged[f"{field}_conflict"] = "found", page_out[f"{field}_conflict"]
            note = f"title says {title} (note)"
        elif compare.far_apart(field, title, page):
            far.append(field)
            note = f"{field}: {FAR_NOTE}"
        merged[f"{field}_reason"] = "; ".join(filter(None, [merged[f"{field}_reason"], note]))
    return far


def mentions(field, values, page_text):
    """D122: the page talks about this yes/no field. A lone "Yes" or "No" says nothing about it
    ("Cable detachable: Yes", "Was this review helpful? Yes No"), so those two words are left out.
    The field's own words near each other count too, in any form ("cancels noise")."""
    text = page_text or ""
    if any(m.group(0).lower() not in ("yes", "no") for p in values.values() for m in re.finditer(p, text, re.I)):
        return True
    stems = [re.escape(w[:6]) for w in field.split("_") if len(w) > 3]
    return len(stems) == 2 and bool(re.search(f"{stems[0]}.{{0,30}}{stems[1]}|{stems[1]}.{{0,30}}{stems[0]}", text, re.I | re.S))


def in_english(text):
    """Silence only means "no" on a page whose words we can read: a German page says
    "Geräuschunterdrückung". English pages are full of these small words."""
    words = re.findall(r"[^\W\d_]+", (text or "").lower())
    small = sum(w in {"the", "and", "with", "for", "of", "to", "you", "your", "is"} for w in words)
    return bool(words) and small / len(words) >= 0.05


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
        if fixes.on("silent_no"):
            if mentions(name, values, page_text) or not in_english(page_text):
                continue
        elif re.search(values["yes"], page_text or "", re.I) or re.search(values["no"], page_text or "", re.I):
            continue   # the page talks about it: only a quote may fill it
        out.update({f"{name}_value": "no", f"{name}_status": "found", f"{name}_source": "page",
                    f"{name}_evidence": "(not mentioned on the brand's full spec page)",
                    f"{name}_confidence": "medium",
                    f"{name}_reason": "no: not mentioned on the brand's full spec page (D92)"})
