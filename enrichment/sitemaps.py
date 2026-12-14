"""Find a product's own page from the manufacturer's sitemap (Phase 4b, D66 update).

A sitemap is a file a website publishes for automated visitors: a list of its page
addresses. Most manufacturers link theirs from robots.txt ("Sitemap: https://..."). Reading
it is the site's own invitation, so it stays inside D30 (never get around a block).

Steps for one brand site:
  1. robots.txt: collect its "Sitemap:" lines (fallback: /sitemap.xml) and its rules.
  2. Walk the sitemaps: an index lists more sitemaps, a urlset lists pages. At most
     MAX_FILES files per site, product-looking sitemaps first, 2 s between requests.
     Every file is saved once under data/sitemaps/ (local, gitignored) and reused.
  3. Match: a page address that carries the product's model name or part code as a whole
     code (same rule as the page-head check, D31) is a candidate. robots.txt rules are
     respected: a page the site asks robots not to visit is never a candidate.

Nothing here knows about monitors. Brand sites come from data/brand_sites.csv.
"""

import gzip
import hashlib
import re
import time
import urllib.robotparser
from pathlib import Path
from xml.etree import ElementTree

from enrichment.library import model_names, name_in_head, squash

CACHE = Path("data/sitemaps")
MAX_FILES = 15
PAUSE = 2
PRODUCT_HINT = re.compile(r"product|pdp|model", re.I)
CATEGORY_HINT = re.compile(r"monitor|display", re.I)   # replaced by set_category_words()


def set_category_words(words):
    """The category's own words (from the run, not hard-coded), used to order sitemaps."""
    global CATEGORY_HINT
    CATEGORY_HINT = re.compile("|".join(map(re.escape, words)), re.I)
ENGLISH = re.compile(r"[/_\-.](en|us|uk|gb|global|int|en-[a-z]{2}|[a-z]{2}-en)[/_\-.]", re.I)
OTHER_LOCALE = re.compile(r"[/_\-.]([a-z]{2}|[a-z]{2}[-_][a-z]{2})[/_\-.]", re.I)
SKIP_HINT = re.compile(r"blog|news|article|image|video|support/faq|press", re.I)


def parse_sitemap(data):
    """(kind, [loc, ...]) where kind is 'index' or 'urlset'. Accepts gzip or plain XML."""
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError:
        return "urlset", []
    tag = root.tag.rsplit("}", 1)[-1]
    locs = [el.text.strip() for el in root.iter() if el.tag.rsplit("}", 1)[-1] == "loc" and el.text]
    return ("index" if tag == "sitemapindex" else "urlset"), locs


def sitemap_order(urls):
    """Sitemaps most likely to list our pages first: the category word (monitor, display),
    product sitemaps, English or global sites; other countries, blogs and images last.
    Sites split their sitemaps by country, and each file can be 30 MB, so order matters."""
    def rank(u):
        score = 0 if CATEGORY_HINT.search(u) else 4
        score += 0 if PRODUCT_HINT.search(u) else 2
        if not ENGLISH.search(u) and OTHER_LOCALE.search(u):
            score += 3
        if SKIP_HINT.search(u):
            score += 10
        return score
    return sorted(urls, key=rank)


def robots_sitemaps(robots_text):
    return [line.split(":", 1)[1].strip() for line in robots_text.splitlines()
            if line.lower().startswith("sitemap:")]


def url_words(url):
    """The path of an address as words: '/gb-en/pdp/UM.QV7EE.A11' -> 'gb en pdp um qv7ee a11'."""
    path = url.split("://", 1)[-1].split("/", 1)[-1]
    return re.sub(r"[^a-z0-9]+", " ", path.lower())


def codes_for(row):
    """Codes to look for in an address: model names from the title, plus the part code."""
    codes = model_names(row.get("name"))
    part = (row.get("model_number") or "").strip()
    if part and len(squash(part)) >= 5 and squash(part) not in {squash(c) for c in codes}:
        codes.append(part)
    return codes


def code_in_url(code, url):
    flat = squash(code)
    if not flat:
        return False
    if name_in_head(code, url_words(url)):
        return True
    # part codes with dots or hyphens kept whole in the address: UM.QV7EE.A11
    return re.search(r"(?<![a-z0-9])" + re.escape(flat) + r"(?![a-z0-9])",
                     re.sub(r"[.\-_]", "", url.lower())) is not None


def candidates(row, page_urls, allowed=None):
    """[(url, code)] of sitemap pages that carry one of the product's codes."""
    found = []
    for code in codes_for(row):
        for url in page_urls:
            if code_in_url(code, url) and (allowed is None or allowed(url)):
                found.append((url, code))
    seen, unique = set(), []
    for url, code in found:
        if url not in seen:
            seen.add(url)
            unique.append((url, code))
    return unique


# ---------------------------------------------------------------------------
# Network part: used only by the run below, after VR's OK.
# ---------------------------------------------------------------------------

def _cached_fetch(url, fetch, context):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:20] + ".xml")
    if path.exists():
        return path.read_bytes(), "cached"
    http, _, body = fetch(url, context)
    time.sleep(PAUSE)
    if body:
        path.write_bytes(body)
    return body, http


def site_pages(domain, fetch, context, max_files=MAX_FILES, log=print):
    """(page_urls, robots_parser, notes) for one brand site."""
    robots_url = f"https://{domain}/robots.txt"
    body, http = _cached_fetch(robots_url, fetch, context)
    robots = urllib.robotparser.RobotFileParser()
    robots_text = body.decode("utf-8", "replace") if body else ""
    robots.parse(robots_text.splitlines())
    queue = robots_sitemaps(robots_text) or [f"https://{domain}/sitemap.xml"]
    notes = [f"robots.txt {http}, {len(queue)} sitemap(s) listed"]
    pages, done = [], 0
    while queue and done < max_files:
        queue = sitemap_order(queue)
        url = queue.pop(0)
        body, http = _cached_fetch(url, fetch, context)
        done += 1
        if not body:
            notes.append(f"{url}: {http}")
            continue
        kind, locs = parse_sitemap(body)
        if kind == "index":
            queue.extend(locs)
        else:
            pages.extend(locs)
        log(f"  {domain}: {done} files, {len(pages)} pages, {len(queue)} queued")
    if queue:
        notes.append(f"stopped at {max_files} files, {len(queue)} sitemaps not read")
    allowed = (lambda u: robots.can_fetch("enrichment-rebuild", u)) if robots_text else None
    return pages, allowed, notes
