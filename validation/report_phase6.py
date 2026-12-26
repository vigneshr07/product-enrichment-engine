"""Phase 6 final run, breakdown per category (saved files only: no search, no model call).

Reads: data/validation/fresh_grades_<tag>.csv (the grader's per-value grades),
round_b_log.csv (one row per product), round_b_pages.csv (one row per page looked at),
round_b_<tag>_<category>.csv (review reasons), the saved pages, and the answer key.

"The page states it" is a ROUGH text search for the key's value (number in cm, inch, mm;
a word for a choice; the port type's name, not its count). It tells "the page has it and we
lost it" from "no page we read has it"; it is not a grade.

Run:  uv run python validation/report_phase6.py
Other runs (the clean test, Phase 6b): name them in REPORT_TAGS, in the order to compare, e.g.
      REPORT_TAGS="clean2A=Fixed, Phase 6 rules;clean2B=Fixed, today's rules" uv run python validation/report_phase6.py
REPORT_GRADES: the start of the per-value files' names (default fresh_grades_; see score_fresh.py --grades).
REPORT_AGENT: the agent's tag, if it is not the one tag with rows in agent_log.jsonl.
"""
import csv
import json
import logging
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "validation"
TAGS = dict(pair.split("=", 1) for pair in os.environ["REPORT_TAGS"].split(";")) if os.environ.get("REPORT_TAGS") \
    else {"fresh6fixed": "Fixed", "fresh6agent": "Agent"}
GRADES = os.environ.get("REPORT_GRADES", "fresh_grades_")
CATS = ["monitors", "headphones", "bookcases", "apparel", "furniture"]
CAT_OF = {"NM": "monitors", "NH": "headphones", "NB": "bookcases", "NA": "apparel", "NF": "furniture",
          "ic": "monitors", "CH": "headphones", "CB": "bookcases", "CA": "apparel", "CF": "furniture"}   # the clean test
csv.field_size_limit(10 ** 9)
logging.getLogger("pypdf").setLevel(logging.ERROR)   # broken PDFs warn a lot


def cat(pid):
    return CAT_OF[pid[:2]]


def table(title, header, rows):
    print(f"\n### {title}\n")
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")


def pct(a, b):
    return f"{a / b:.0%}" if b else "-"


# ---------- saved files
grades = {t: [r for r in csv.DictReader((DATA / f"{GRADES}{t}.csv").open())] for t in TAGS}
agent_runs = [r for line in (DATA / "agent_log.jsonl").open() for r in [json.loads(line)] if r["tag"] in TAGS]
# the agent's run is found in its log, not by its label (a label that did not start with "Agent" dropped table 7)
AGENT_TAG = os.environ.get("REPORT_AGENT") or next(iter({r["tag"] for r in agent_runs}), None)


def own_searches(run):
    """Searches the agent made itself and that came back with results (one refused for credits is none)."""
    return sum(1 for s in run["steps"] if s.get("tool") == "search"
               and not str(s.get("result", "")).startswith(("No ", "You already", "ERROR")))
log = {t: {} for t in TAGS}
for r in csv.DictReader((DATA / "round_b_log.csv").open()):
    if r["tag"] in TAGS:
        log[r["tag"]][r["product_id"]] = r
pages = {t: defaultdict(list) for t in TAGS}
for r in csv.DictReader((DATA / "round_b_pages.csv").open()):
    if r["tag"] in TAGS:
        pages[r["tag"]][r["product_id"]].append(r)
rows = {t: {r["product_id"]: r for c in CATS if (DATA / f"round_b_{t}_{c}.csv").exists()
            for r in csv.DictReader((DATA / f"round_b_{t}_{c}.csv").open())} for t in TAGS}


# ---------- 1. values
def values():
    out = []
    for c in CATS + ["all"]:
        for t, name in TAGS.items():
            g = [r for r in grades[t] if r["outcome"] != "unknown" and r["outcome"] != "unverifiable"
                 and (c == "all" or r["category"] == c)]
            n = Counter(r["outcome"] for r in g)
            right, wrong = n["right"], n["wrong"] + n["near miss"]
            out.append([c, name, len(g), right + wrong, right, wrong, n["rejected"], n["not filled"],
                        pct(right, len(g)), pct(right, right + wrong)])
    table("1. Values per category (of the values the key knows)",
          ["Category", "Version", "Key values", "Filled", "Right", "Wrong", "Rejected by our checks", "Blank",
           "Coverage", "Accuracy"], out)


# ---------- 2. where the filled values came from
def sources():
    out = []
    for t, name in TAGS.items():
        for src, label in (("page", "a web page"), ("name", "the seller's title"), ("", "the seller's description or other")):
            g = [r for r in grades[t] if r["outcome"] in ("right", "wrong", "near miss")
                 and (r["source"] == src if src else r["source"] not in ("page", "name"))]
            if not g and not src:
                continue
            k = sum(r["outcome"] == "right" for r in g)
            per = ", ".join(f"{c} {sum(r['outcome'] == 'right' for r in g if r['category'] == c)}/"
                            f"{sum(r['category'] == c for r in g)}" for c in CATS)
            out.append([name, label, len(g), k, pct(k, len(g)), per])
    table("2. Where filled values came from", ["Version", "Read from", "Filled", "Right", "Accuracy",
                                               "Right / filled per category"], out)


# ---------- 3. confidence
def calibration():
    out = []
    for c in CATS + ["all"]:
        for t, name in TAGS.items():
            g = [r for r in grades[t] if r["outcome"] in ("right", "wrong", "near miss")
                 and (c == "all" or r["category"] == c)]
            cells = []
            for lv in ("high", "medium", "low"):
                n = [r for r in g if r["confidence"] == lv]
                k = sum(r["outcome"] == "right" for r in n)
                cells.append(f"{k}/{len(n)} ({pct(k, len(n))})" if n else "-")
            out.append([c, name] + cells)
    table("3. Confidence: how often each level is right (right / filled)",
          ["Category", "Version", "High", "Medium", "Low"], out)


# ---------- 4. review and the two samples
TRIGGERS = [("a low value", r"low confidence:"),
            ("rejected fields", r"\d+ rejected fields|rejected field plus medium or low"),
            ("conflict or partial", r": (conflict|partial)\b"), ("medium 20% sample", r"medium sample"),
            ("random 10% sample", r"random 10%")]


def review():
    out = []
    for c in CATS + ["all"]:
        for t, name in TAGS.items():
            wrong = Counter(r["product_id"] for r in grades[t] if r["outcome"] in ("wrong", "near miss"))
            ps = [r for p, r in rows[t].items() if c == "all" or cat(p) == c]
            rev = [r for r in ps if r["needs_review"] == "true"]
            pub = [r for r in ps if r["needs_review"] != "true"]
            out.append([c, name, len(ps), len(rev), sum(wrong[r["product_id"]] > 0 for r in rev),
                        len(pub), sum(wrong[r["product_id"]] > 0 for r in pub),
                        sum(wrong[r["product_id"]] for r in pub)])
    table("4a. Review per category", ["Category", "Version", "Products", "To review", "of those, with a wrong value",
                                      "Published", "of those, with a wrong value", "Wrong values out unseen"], out)
    out = []
    for t, name in TAGS.items():
        wrong = Counter(r["product_id"] for r in grades[t] if r["outcome"] in ("wrong", "near miss"))
        count, bad, who = Counter(), Counter(), defaultdict(list)
        for p, r in rows[t].items():
            reason = "published" if r["needs_review"] != "true" else next(
                (n for n, pat in TRIGGERS if re.search(pat, r.get("review_reason") or "")), "other")
            count[reason] += 1
            bad[reason] += wrong[p] > 0
            who[reason].append(p + ("*" if wrong[p] else ""))
        for reason in [n for n, _ in TRIGGERS] + ["other", "published"]:
            if count[reason]:
                names = ", ".join(who[reason]) if "sample" in reason else ""
                out.append([name, reason, count[reason], bad[reason], names])
    table("4b. Why products went to review (first rule that fires; * = has a wrong value)",
          ["Version", "Main reason", "Products", "With a wrong value", "Which (samples only)"], out)


# ---------- 5. pages
def is_copy(r):
    return r["http"].startswith("copy")


COPY_GROUPS = ["The site refuses us", "A wall or an empty page, site left alone for the product",
               "The download failed (time-out, error, page gone)"]


def copy_group(r):
    """Why we had no page of our own, from the copy's log line "copy (<our own look's result>)"."""
    why = r["http"][6:-1]
    if why.startswith("skipped: site blocked") or re.search(r"\((401|403|429)\)|bot check", why):
        return COPY_GROUPS[0]
    if "wall" in why or "empty page" in why:
        return COPY_GROUPS[1]
    return COPY_GROUPS[2]


def why_no_page(r):
    http, result = r["http"], r["result"]
    if result == "no content (empty page)":
        return "an empty page (a shell that needs a browser)"
    if http in ("403", "202", "401", "429") or result.startswith("blocked"):
        return "refused, a wall or a bot check"
    if http in ("404", "410"):
        return "page gone (404, 410)"
    if http in ("500", "502", "503"):
        return "the site's server failed (500, 502, 503)"
    if "timed out" in http:
        return "timed out"
    if "Connection reset" in http or "connection dropped" in http:
        return "connection dropped"
    if "CERTIFICATE" in http:
        return "certificate error"
    return "other (address not found, offline)"


def kind_of(result):
    if result.startswith("skipped"):
        return "skipped"
    if result.startswith("no content") or result.startswith("blocked"):
        return "failed"
    if result.startswith("rejected"):
        return "type"
    return {"low score": "low", "not useful": "thin", "pass": "pass"}[result]


def funnel():
    out = []
    for c in CATS + ["all"]:
        for t, name in TAGS.items():
            ps = [p for p in rows[t] if c == "all" or cat(p) == c]
            n = Counter(kind_of(r["result"]) for p in ps for r in pages[t][p] if not is_copy(r))
            looked = sum(n.values())
            got = n["type"] + n["low"] + n["thin"] + n["pass"]
            own = sum(any(r["result"] == "pass" and not is_copy(r) for r in pages[t][p]) for p in ps)
            out.append([c, name, looked, n["skipped"], n["failed"], got,
                        n["type"], n["low"], n["thin"], n["pass"], pct(n["pass"], got), f"{own} of {len(ps)}"])
    table("5a. Our own pages: from search result to usable page (a third party's copies are in 5d)",
          ["Category", "Version", "Pages looked at", "Skipped: site refuses us or is left alone",
           "Download failed", "Downloaded", "Rejected: review, list or comparison page",
           "Rejected: not our product (low score)", "Rejected: fewer than 2 of our fields", "Usable",
           "Usable / downloaded", "Products with a usable page of our own"], out)
    out = []
    for t, name in TAGS.items():
        n = Counter(why_no_page(r) for p in rows[t] for r in pages[t][p]
                    if not is_copy(r) and kind_of(r["result"]) == "failed")
        for k, v in n.most_common():
            out.append([name, k, v])
    table("5b. Why downloads failed", ["Version", "Reason", "Pages"], out)
    out = []
    for t, name in TAGS.items():
        copies = [r for p in rows[t] for r in pages[t][p] if is_copy(r)]
        if not copies:
            continue
        for c in CATS + ["all"]:
            mine = [r for r in copies if c == "all" or cat(r["product_id"]) == c]
            cells = []
            for group in COPY_GROUPS:
                g = [r for r in mine if copy_group(r) == group]
                cells.append(f"{sum(r['result'] == 'pass' for r in g)} of {len(g)}")
            ps = [p for p in rows[t] if c == "all" or cat(p) == c]
            only = sum(any(r["result"] == "pass" and is_copy(r) for r in pages[t][p])
                       and not any(r["result"] == "pass" and not is_copy(r) for r in pages[t][p]) for p in ps)
            out.append([c, name, f"{sum(r['result'] == 'pass' for r in mine)} of {len(mine)}", *cells, only])
    if out:
        table("5d. A third party's copies (test only): read of judged, by why we had no page of our own",
              ["Category", "Version", "Copies read of copies judged", *COPY_GROUPS,
               "Products whose only usable pages are copies"], out)
    out = []
    for c in CATS + ["all"]:
        for t, name in TAGS.items():
            ps = [p for p in rows[t] if c == "all" or cat(p) == c]
            n = Counter(log[t][p]["kind"] or "none" for p in ps)
            strong = sum(1 for p in ps if log[t][p]["score"] and float(log[t][p]["score"]) >= 0.8)
            out.append([c, name, n["brand site"], n["spec page"], n["other"], n["none"], strong])
    table("5c. The best page per product", ["Category", "Version", "Brand site", "Spec page or PDF", "Other site",
                                            "No usable page", "Strong match (score 0.8 or more)"], out)


# ---------- 6. the values we did not get: why
NUM_WORD = r"(?<![\d.,])%s(?![\d])"


def page_text(name, cache={}):
    if not name:
        return ""
    if name not in cache:
        path = DATA / "pages" / name
        if not path.exists():
            cache[name] = ""
        elif name.endswith(".pdf"):
            try:
                from pypdf import PdfReader
                text = " ".join(p.extract_text() or "" for p in PdfReader(str(path)).pages)
            except Exception:
                text = ""
            cache[name] = re.sub(r"\s+", " ", text)
        else:
            raw = path.read_text(errors="ignore")
            raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
            cache[name] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw))
    return cache[name]


def copy_text(url, cache={}):
    """What the search provider held of an address (a copy has no file of ours)."""
    if not cache:
        held = DATA / "tavily_results_held.jsonl"
        for line in held.open() if held.exists() else ():
            for x in json.loads(line)["results"]:
                if x.get("raw_content"):
                    cache.setdefault(x["url"], re.sub(r"\s+", " ", x["raw_content"] + " " + (x.get("content") or "")))
        cache[""] = ""
    return cache.get(url, "")


def has_number(text, target, factors, tol=0.01, floor=0.3):
    for f in factors:
        want = target * f
        for m in re.finditer(r"(?<![\d.])\d+(?:[.,]\d+)?", text):
            try:
                if abs(float(m.group().replace(",", ".")) - want) <= max(floor * min(1, f if f < 1 else 1), tol * want):
                    return True
            except ValueError:
                pass
    return False


WORDS = {
    "over-ear": r"over[- ]?(the[- ])?ear|around[- ]?(the[- ])?ear|circumaural", "on-ear": r"on[- ]?ear|supra[- ]?aural",
    "wireless": r"wireless|bluetooth", "wired": r"wired|cable|3\.5 ?mm", "yes": r"noise[- ]cancel",
    "cotton": r"cotton", "polyester": r"polyester", "regular": r"regular fit|classic fit|standard fit|regular",
    "relaxed": r"relaxed|loose fit|oversized", "buttons": r"button", "zip": r"zip", "machine wash": r"machine wash",
    "wipe clean": r"wipe", "particleboard": r"particle ?board|chipboard", "engineered wood": r"engineered wood|mdf",
    "solid wood": r"solid (wood|pine|oak|acacia|mango|rubberwood|poplar|birch|beech)", "metal": r"steel|metal|alumin",
    "plastic": r"plastic|polymer|nylon|polypropylene", "wood": r"wood|oak|walnut|birch|ash\b",
    "IPS": r"\bIPS\b", "OLED": r"OLED", "TN": r"\bTN\b", "black": r"black", "white": r"white",
}
PORTS = {"HDMI": r"hdmi", "DP": r"display ?port|\bDP\b", "USB-C": r"usb[- ]?c|type[- ]?c", "USB-C up": r"usb[- ]?c|type[- ]?c",
         "USB-A": r"usb[- ]?a|usb ?[23]|downstream", "USB-B up": r"usb[- ]?b|upstream", "Audio": r"audio|headphone",
         "VGA": r"vga|d-sub", "DVI": r"dvi", "Thunderbolt": r"thunderbolt"}
NEVER = {"no", "pullover"}   # a page rarely says these in words: counted as "not stated"


def states(category, field, expected, text):
    if not text:
        return False
    if field.startswith("ports:"):
        return bool(re.search(PORTS[field[6:]], text, re.I))
    e = expected
    if field == "screen_size":
        return bool(re.search(NUM_WORD % re.escape(e).replace(r"\.0", "") + r"\s*(\"|”|″|''|-? ?inch|in\b)", text, re.I)) \
            or has_number(text, float(e), [2.54], 0.005, 0.2)
    if field == "refresh_rate":
        return bool(re.search(NUM_WORD % e + r"\s*hz", text, re.I))
    if field == "resolution":
        a, b = e.split("x")
        return bool(re.search(rf"{a}\s*[x×*]\s*{b}", text, re.I))
    if field == "dimensions":
        return has_number(text, float(re.findall(r"\d+(?:\.\d+)?", e)[0]), [1, 10, 1 / 2.54], 0.003, 0.15)
    if field == "battery_life":
        return bool(re.search(NUM_WORD % e + r"\s*-?\s*(h\b|hours?|hrs?)", text, re.I))
    if field == "material_percent":
        return bool(re.search(NUM_WORD % e + r"\s*%", text))
    if field == "shelves":
        word = {"4": "four", "5": "five", "6": "six"}.get(e, e)
        return bool(re.search(rf"\b({e}|{word})[- ]?(shel(f|ves)|tiers?)|shelves:? ?{e}\b|{e} (fixed |adjustable |open )?shel",
                              text, re.I))
    if field == "weight":
        factors = [1, 1 / 28.3495, 1 / 453.592, 1 / 1000] if category == "headphones" else [1, 2.20462]
        return has_number(text, float(e), factors, 0.01, 0.3)
    if field in ("width", "height", "depth"):
        return has_number(text, float(e), [1, 10, 1 / 2.54], 0.01, 0.3)
    if e in NEVER:
        return False
    return bool(re.search(WORDS.get(e, re.escape(e)), text, re.I))


def lost():
    out, detail = [], defaultdict(list)
    for c in CATS + ["all"]:
        for t, name in TAGS.items():
            n = Counter()
            for r in grades[t]:
                if c != "all" and r["category"] != c or r["outcome"] in ("unknown", "unverifiable"):
                    continue
                p = r["product_id"]
                usable = [x for x in pages[t][p] if x["result"] == "pass"]
                if r["outcome"] == "right":
                    n["right"] += 1
                elif r["outcome"] in ("wrong", "near miss"):
                    n["wrong"] += 1
                elif not usable:
                    n["no page"] += 1
                else:
                    on_page = any(states(r["category"], r["field"], r["expected"],
                                         copy_text(x["url"]) if is_copy(x) else page_text(x["file"])) for x in usable)
                    kind = ("rejected" if r["outcome"] == "rejected" else "blank") + (" on page" if on_page else " not on page")
                    n[kind] += 1
                    if c == "all":
                        detail[(name, kind)].append(f"{p} {r['field']}")
            total = sum(n.values())
            out.append([c, name, total, n["right"], total - n["right"], n["no page"], n["blank not on page"],
                        n["blank on page"], n["rejected on page"], n["rejected not on page"], n["wrong"]])
    table("6. The values we did not get right, by cause",
          ["Category", "Version", "Key values", "Right", "Not right", "No usable page for the product",
           "Blank: no page we read states it", "Blank: a page states it, not read",
           "Rejected by our checks: a page states the key's value", "Rejected: no page states the key's value",
           "Wrong value filled"], out)
    print("\n### 6b. Which values (rough search; check before acting on one)\n")
    for (name, kind), items in sorted(detail.items()):
        by = Counter(i.split(" ", 1)[1].split(":")[0] for i in items)
        print(f"- **{name}, {kind}** ({len(items)}): " + ", ".join(f"{f} {k}" for f, k in by.most_common()))
        print(f"  - {'; '.join(items)}")


# ---------- 7. what the agent did
def between():
    """Each run against the one before it: values gained, lost, and newly wrong."""
    tags = list(TAGS)
    out = []
    for before, after in zip(tags, tags[1:]):
        old = {(r["product_id"], r["field"]): r for r in grades[before]}
        for c in CATS + ["all"]:
            n = Counter()
            for r in grades[after]:
                was = old.get((r["product_id"], r["field"]))
                if was is None or c != "all" and r["category"] != c:
                    continue
                right, bad = r["outcome"] == "right", r["outcome"] in ("wrong", "near miss")
                n["gained"] += right and was["outcome"] != "right"
                n["lost"] += was["outcome"] == "right" and not right
                n["new wrong"] += bad and was["outcome"] not in ("wrong", "near miss")
                n["wrong gone"] += was["outcome"] in ("wrong", "near miss") and not bad
            out.append([f"{TAGS[before]} -> {TAGS[after]}", c, n["gained"], n["lost"], n["gained"] - n["lost"],
                        n["new wrong"], n["wrong gone"]])
    table("8. Each run against the one before it (values)",
          ["From -> to", "Category", "Right values gained", "Right values lost", "Net", "New wrong values",
           "Wrong values gone"], out)


def cost():
    out = []
    for t, name in TAGS.items():
        ps = list(rows[t])
        if not ps:
            continue
        searches = sum(int(log[t][p]["results"]) for p in ps) / 20
        if t == AGENT_TAG:
            searches += sum(own_searches(r) for r in agent_runs if r["tag"] == t and r["product_id"] in rows[t])
        copies = sum(r["result"] == "pass" and is_copy(r) for p in ps for r in pages[t][p])
        out.append([name, len(ps), f"{searches / len(ps):.1f}",
                    f"{sum(int(log[t][p]['downloads']) for p in ps) / len(ps):.1f}", f"{copies / len(ps):.1f}"])
    table("9. Cost per product (seconds are left out: the runs share saved pages and model answers, so "
          "their times say which run went first, not what a version costs)",
          ["Version", "Products", "Searches needed (1 credit each, with nothing saved)",
           "Pages that cost a page", "Copies read"], out)


def agent_steps():
    if AGENT_TAG is None:
        return
    runs = {r["product_id"]: r for r in agent_runs if r["tag"] == AGENT_TAG and r["product_id"] in rows[AGENT_TAG]}
    out = []
    for c in CATS + ["all"]:
        rs = [r for r in runs.values() if c == "all" or cat(r["product_id"]) == c]
        ended = Counter(r["ended"] for r in rs)
        out.append([c, len(rs), sum(r["pages"] for r in rs), sum(r.get("copies", 0) for r in rs),
                    sum(own_searches(r) for r in rs), sum(len(set(r["hidden"])) for r in rs),
                    ended["done"], ended["page limit"], ended["out of steps"]])
    table("7. The agent's steps", ["Category", "Products", "Pages that cost a page", "Copies read",
                                   "Searches of its own", "Results hidden (site refuses us, no copy)",
                                   "Stopped by itself", "Stopped by the 5-page limit", "Ran out of steps"], out)


if __name__ == "__main__":
    values()
    sources()
    calibration()
    review()
    funnel()
    lost()
    agent_steps()
    if len(TAGS) > 2:
        between()
        cost()
