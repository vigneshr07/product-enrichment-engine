"""Phase 7, the tool: from a run's pages to a filled file, a review list and the three-row report.

Per product (docs/phase7-plan.md, "How one product flows"):
  1. the pages and what our own reader took from them (saved by validation/round_b.py)
  2. agreement between sites, counted in code (enrichment/agreement.py)
  3. fields that are not settled are open; a product with open fields and pages gets ONE call to
     the hosted judge (enrichment/hosted_judge.py); every claim is checked by code
  4. the release rule decides, value by value (enrichment/release.py): out, review or blank

  run     .venv/bin/python validation/phase7.py run <category> <tag> [--products=NF1,NB9]
              [--judge=none|saved|paid] [--yes]
            none   no judge: agreement alone decides (free)
            saved  only judge answers already paid for and saved (free). The default
            paid   calls the hosted model for products with no saved answer. Costs money: needs --yes
  seed    .venv/bin/python validation/phase7.py seed <category> <tag> <product>
            takes the answer of an earlier one-product try (judge_try.py) into the saved answers,
            only if the request is word for word the same
  report  .venv/bin/python validation/phase7.py report <tag> [<tag> ...] [--key=<answer key file>]
            the three rows, the product count, and how often each confidence level and each
            route was right. Only this step reads the answer key.

The run never reads the answer key. A judge answer is saved by its request, so a rerun pays nothing.
Output (local only), per tag and category under data/validation/:
  phase7_<tag>_<category>.csv          every field of every product: value, route, rule, evidence
  phase7_<tag>_<category>_filled.csv   the filled file: one row per product
  phase7_<tag>_<category>_review.csv   the review list: one row per value a person should look at
"""
import collections
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("ENRICH_FIXES", "all")   # as the runs were made
sys.path[:0] = [".", "validation"]

import agreement_replay as replay  # noqa: E402

DATA = replay.DATA
ANSWERS = DATA / "judge_answers.jsonl"   # paid judge answers by request, so nothing is paid twice
COLUMNS = ["tag", "category", "product_id", "name", "field", "before", "value", "route", "rule", "judge", "note",
           "sites_for", "against_values", "candidates", "judge_page", "quote", "proof", "why"]


def flags_and_args(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else True) for a in argv if a.startswith("--")}
    return args, flags


class SavedAnswers:
    """The judge's raw answers, by model and request text."""

    def __init__(self, path=None):
        self.path = Path(path or ANSWERS)
        self.saved = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    self.saved[r["key"]] = r["answer"]

    @staticmethod
    def key(model, version, system, user):
        return hashlib.sha256(f"{model}\n{version}\n{system}\n{user}".encode()).hexdigest()

    def get(self, key):
        return self.saved.get(key)

    def put(self, key, answer, facts):
        self.saved[key] = answer
        with self.path.open("a") as f:
            f.write(json.dumps({"key": key, "answer": answer, **facts}, ensure_ascii=False) + "\n")


def decide_product(row, out, read, claims, fields, counts_fields, same_value, host):
    """Every field of one product through the release rule. Returns one dict per field."""
    from enrichment import agreement, release
    found = agreement.for_product(out, read, fields, same_value, host, counts_fields)
    lines = []
    for field in fields:
        ours = (out.get(f"{field}_value") or "").strip()
        claim = claims.get(field) if claims else None
        page_values = [(page_out[f"{field}_value"], host(page["url"]), page.get("kind", ""), page["url"])
                       for page, page_out in read if page_out.get(f"{field}_value")]

        def recount(value, field=field, claim=claim, page_values=page_values):
            # the judge's page gives the judge's value. What our own reader took from that page stays:
            # if it is another value, the page speaks both ways and counts against as well
            values = [(v, h, k) for v, h, k, _ in page_values]
            values.append((value, host(claim["url"]), claim["kind"]))
            return agreement.count(value, values, lambda a, b: same_value(field, a, b))

        d = release.decide(ours, out.get(f"{field}_source", ""), found.get(field), claim, recount, field in counts_fields,
                           lambda a, b, field=field: same_value(field, a, b))
        shown = found.get(field) or {"sites_for": [], "against_values": []}
        if d["value"] and claim and claim.get("url") and claim.get("value") and same_value(field, d["value"], claim["value"]):
            shown = recount(d["value"])   # the evidence shown is the count the decision used
        lines.append({"field": field, "before": ours, **d,
                      "sites_for": ",".join(shown["sites_for"]), "against_values": ",".join(shown["against_values"]),
                      "candidates": ",".join(sorted({f"{h}={v}" for v, h, _, _ in page_values})),
                      "judge_page": (claim or {}).get("url", ""), "quote": (claim or {}).get("quote", ""),
                      "proof": (claim or {}).get("proof", ""), "why": (claim or {}).get("why", "")})
    return lines


def needs_judge(out, read, fields, counts_fields, same_value, host, judged):
    """The open fields the judge can be asked about (none when the product has no page)."""
    from enrichment import agreement, release
    if not read:
        return []
    found = agreement.for_product(out, read, fields, same_value, host, counts_fields)
    return [f for f in fields if f in judged
            and release.is_open((out.get(f"{f}_value") or "").strip(), found.get(f), f in counts_fields)]


def write(tag, category, lines):
    """The three files, with the products of this run put in place of their earlier lines."""
    path = DATA / f"phase7_{tag}_{category}.csv"
    now = {r["product_id"] for r in lines}
    kept = [r for r in csv.DictReader(path.open()) if r["product_id"] not in now] if path.exists() else []
    rows = kept + lines
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    fields = list(dict.fromkeys(r["field"] for r in rows))
    by_product = collections.defaultdict(dict)
    for r in rows:
        by_product[r["product_id"], r["name"]][r["field"]] = r
    with (DATA / f"phase7_{tag}_{category}_filled.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["product_id", "name"] + [c for field in fields for c in (field, f"{field}_checked_by")])
        for (pid, name), got in by_product.items():
            cells = []
            for field in fields:
                r = got.get(field)
                cells += [r["value"] if r else "", {"out": "no person needed", "review": "to a person"}.get(r["route"], "") if r else ""]
            writer.writerow([pid, name] + cells)
    review = [r for r in rows if r["route"] == "review" or (r["route"] == "blank" and (r["candidates"] or r["before"]))]
    with (DATA / f"phase7_{tag}_{category}_review.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS + ["right_value", "checked"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(review)
    return path, len(rows), len(review)


def run(category, tag, flags):
    mode = flags.get("--judge", "saved")
    if mode not in ("none", "saved", "paid"):
        raise SystemExit("--judge is none, saved or paid")
    if mode == "paid" and not flags.get("--yes"):
        raise SystemExit("paid mode spends money: add --yes after VR's yes")
    rows, out, read_pages, dropped, ask, _ = replay.replayed(category, tag)
    from enrichment import hosted, steps
    from enrichment import hosted_judge as hj
    from enrichment.compare import same_value
    from enrichment.extract import COUNT_FIELDS, TEXT_FIELDS

    wanted = set(flags["--products"].split(",")) if isinstance(flags.get("--products"), str) else None
    rows = [r for r in rows if wanted is None or r["product_id"] in wanted]
    fields, counts_fields = list(TEXT_FIELDS) + list(COUNT_FIELDS), list(COUNT_FIELDS)
    answers, model, client = SavedAnswers(), hosted.SONNET, None
    lines, tally = [], collections.Counter()
    for row in rows:
        pid = row["product_id"]
        read, _ = read_pages(row)
        open_fields = needs_judge(out[pid], read, fields, counts_fields, same_value, steps.host, hj.fields())
        claims, how = None, "not needed" if read else "no page"
        if open_fields and mode != "none":
            pages = hj.pages_for(read, steps.host)
            system, user = hj.build_request(row, out[pid], pages)
            key = answers.key(model, hj.VERSION, system, user)
            answer, how = answers.get(key), "saved answer"
            if answer is None and mode == "paid":
                client = client or hosted.Hosted(hosted.make_client())
                how = "paid call"
                try:
                    reply = client.ask(model, system, user, hj.schema(), purpose=f"{hj.VERSION} {tag} {pid}")
                    answer = reply["answer"]
                    if answer is None:
                        how = f"paid call, {reply['problem']}"
                    else:
                        answers.put(key, answer, {"product_id": pid, "tag": tag, "model": model, "version": hj.VERSION,
                                                  "cost": round(reply["cost"], 6)})
                except hosted.SpendStop as stop:
                    how = f"spending stop: {stop}"
                except hosted.HostedError as error:
                    how = f"call failed: {error}"
            elif answer is None:
                how = "no saved answer"
            if answer is not None:
                claims = hj.check_claims(answer, row, pages)
        elif open_fields:
            how = "judge off"
        tally[how.split(",")[0].split(":")[0]] += 1
        got = decide_product(row, out[pid], read, claims, fields, counts_fields, same_value, steps.host)
        routes = collections.Counter(d["route"] for d in got)
        print(f"{pid:<6} pages {len(read):>2}  open {len(open_fields)}  judge: {how:<16} "
              f"out {routes['out']}  review {routes['review']}  blank {routes['blank']}")
        lines += [{"tag": tag, "category": category, "product_id": pid, "name": row["name"], **d} for d in got]
    path, n, n_review = write(tag, category, lines)
    routes = collections.Counter(d["route"] for d in lines)
    print(f"\n{tag} {category}: products {len(rows)}, fields {len(lines)}: out with no person {routes['out']}, "
          f"to a person {routes['review']}, blank {routes['blank']}")
    print("judge: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    print(f"reader answers not saved: {ask.calls}; pages that no longer pass: {len(dropped)}")
    print(f"spent so far, all runs: ${hosted.Ledger().spent():.4f} of ${hosted.LIMIT:.2f}")
    print(f"files: {path} ({n} lines), ..._filled.csv, ..._review.csv ({n_review} lines)")


def seed(category, tag, pid):
    """An earlier one-product try's answer into the saved answers, if the request is unchanged."""
    rows, out, read_pages, *_ = replay.replayed(category, tag)
    from enrichment import hosted, steps
    from enrichment import hosted_judge as hj
    row = next(r for r in rows if r["product_id"] == pid)
    read, _ = read_pages(row)
    system, user = hj.build_request(row, out[pid], hj.pages_for(read, steps.host))
    sent = (DATA / f"judge_request_{pid}.txt").read_text()
    if sent != f"--- SYSTEM ---\n{system}\n\n--- USER ---\n{user}\n":
        raise SystemExit(f"{pid}: the request is not the one that was sent; nothing saved")
    tried = json.loads((DATA / f"judge_try_{pid}.json").read_text())[hosted.SONNET]
    if tried["raw"] is None:
        raise SystemExit(f"{pid}: that try has no answer")
    answers = SavedAnswers()
    key = answers.key(hosted.SONNET, hj.VERSION, system, user)
    if answers.get(key) is None:
        answers.put(key, tried["raw"], {"product_id": pid, "tag": tag, "model": hosted.SONNET, "version": hj.VERSION,
                                        "cost": tried["facts"]["cost"], "from": "judge_try"})
    print(f"{pid}: answer saved ({ANSWERS})")


# --- the report: the only part that reads the answer key -----------------------------------
def units(field, expected, value, scorer_ports):
    """One key value as the pieces that are graded: a port field is one piece per connector type."""
    if field == "ports":
        got = scorer_ports(value) if value else {}
        return [(f"ports:{k}", str(n), str(got.get(k, "")) if value else "") for k, n in scorer_ports(expected).items() if n]
    return [(field, expected, value)]


def graded(tag, category, lines, key_path, all_lines=None):
    """(each line's pieces with a grade for the value before, the value now and the best candidate;
    how many values went out that the key cannot grade). all_lines: every line of the tag, all
    categories, to check that no product of the key is missing from the run."""
    import score_fresh
    fresh = lines[0]["product_id"].startswith("N")
    if key_path:
        scorer, key = score_fresh, score_fresh.load_key(Path(key_path))
    elif fresh:
        scorer, key = score_fresh, score_fresh.load_key()
    elif category == "monitors":
        return graded_test_monitors(lines), 0   # the 10 test monitors: the Phase 4 scorer and the Icecat key
    else:
        import score_round_b as scorer
        key = scorer.load_key()
    if key_path:   # a product the key knows and the run does not hold must not vanish from the report
        missing = sorted(set(key) - {r["product_id"] for r in all_lines or lines})
        if missing:
            raise SystemExit(f"the key has {len(missing)} products this run does not hold: {', '.join(missing[:10])}"
                             f"{' ...' if len(missing) > 10 else ''}. Nothing reported.")
    pieces, not_gradable = [], 0
    for r in lines:
        expected = key.get(r["product_id"], {}).get(r["field"])
        if expected is None or expected.lower() == "unknown":
            not_gradable += r["route"] == "out"   # it went out, and the key cannot say whether it is right
            continue
        cands = [c.split("=", 1)[1] for c in r["candidates"].split(",") if "=" in c] if r["field"] != "ports" else []
        for (unit, exp, now), (_, _, before) in zip(units(r["field"], expected, r["value"], score_fresh.ports),
                                                    units(r["field"], expected, r["before"], score_fresh.ports)):
            pieces.append({"product_id": r["product_id"], "category": category, "unit": unit, "route": r["route"],
                           "now": scorer.grade(r["field"], now, exp) if now else "",
                           "before": scorer.grade(r["field"], before, exp) if before else "",
                           "candidate_right": any(scorer.grade(r["field"], c, exp) == "right" for c in cands)})
    return pieces, not_gradable


def graded_test_monitors(lines):
    """The 10 test monitors, graded as in Phase 4 (enrichment/score.py: the Icecat key with our
    corrections, screen size to one decimal). The same pieces as graded() gives."""
    from enrichment.score import compare, extracted_only, load_answers, parse_output, score
    ids = {r["product_id"] for r in lines}
    answers = {pid: a for pid, a in load_answers("test").items() if pid in ids}
    by_field = {(r["product_id"], r["field"]): r for r in lines}

    def outcomes(column):
        rows = collections.defaultdict(dict)
        for r in lines:
            rows[r["product_id"]].update({"product_id": r["product_id"], f"{r['field']}_value": r[column],
                                          f"{r['field']}_status": "found" if r[column] else "not_found"})
        return {(d["product_id"], d["field"]): d for d in extracted_only(score(list(rows.values()), answers))}

    def word(detail):
        return detail["outcome"] if detail["outcome"] in ("right", "wrong") else ""

    now, before, pieces = outcomes("value"), outcomes("before"), []
    for (pid, unit), d in now.items():
        r = by_field.get((pid, unit.split(":")[0]))
        if r is None:
            continue
        right_candidate = False
        if not unit.startswith("ports:"):
            for c in (c.split("=", 1)[1] for c in r["candidates"].split(",") if "=" in c):
                try:
                    right_candidate |= compare(unit, parse_output(unit, c), d["expected"])[0] == "right"
                except (ValueError, TypeError):
                    pass
        pieces.append({"product_id": pid, "category": "monitors", "unit": unit, "route": r["route"],
                       "now": word(d), "before": word(before[pid, unit]), "candidate_right": right_candidate})
    return pieces


def row_line(name, right, wrong, knowable):
    filled = right + wrong
    acc = f"{right / filled:.0%}" if filled else "-"
    return f"  {name:<44} coverage {right / knowable:>4.0%} ({right}/{knowable})   accuracy {acc:>4} ({right}/{filled})"


def product_count(pieces, right_of):
    """(ready, one value short, not ready): products by how many of their key values are right."""
    missing = collections.Counter()
    for p in pieces:
        missing[p["product_id"]] += 0 if right_of(p) else 1
    return (sum(n == 0 for n in missing.values()), sum(n == 1 for n in missing.values()),
            sum(n > 1 for n in missing.values()))


def print_rows(name, pieces, not_gradable=0):
    k = len(pieces)
    is_right = lambda p, col="now": p[col] == "right"   # noqa: E731
    out = [p for p in pieces if p["route"] == "out"]
    written = [p for p in pieces if p["now"]]
    before = [p for p in pieces if p["before"]]
    # a perfect review: right values stay, wrong ones in review are removed, a right candidate is picked
    after_right = sum(is_right(p) or (p["route"] != "out" and p["candidate_right"]) for p in pieces)
    after_wrong = sum(not is_right(p) for p in out if p["now"])
    print(f"\n== {name}: {len({p['product_id'] for p in pieces})} products, {k} key values")
    print(row_line("before (our rule alone, as the run wrote it)", sum(is_right(p, "before") for p in before),
                   sum(not is_right(p, "before") for p in before), k))
    print(row_line("1. everything the tool writes", sum(map(is_right, written)), sum(not is_right(p) for p in written), k))
    print(row_line("2. out with no person (the promise: 95%)", sum(map(is_right, out)), sum(not is_right(p) for p in out if p["now"]), k))
    print(row_line("3. after review, AT BEST (from the key)", after_right, after_wrong, k))
    if not_gradable:
        print(f"  also out with no person, but not gradable (the key has no value for them): {not_gradable}")
    for label, fn in (("everything written", is_right), ("out with no person", lambda p: p["route"] == "out" and is_right(p))):
        ready, short, not_ready = product_count(pieces, fn)
        print(f"  products, {label:<19} ready {ready:>2}   one value short {short:>2}   not ready {not_ready:>2}")


def levels_of(tag, category):
    """The confidence level the pipeline gave each field before the judge: {(product, field): level}.
    Empty when the run's own output file is not there."""
    path = DATA / f"round_b_{tag}_{category}.csv"
    if not path.exists():
        return {}
    return {(r["product_id"], k[:-len("_confidence")]): v for r in csv.DictReader(path.open())
            for k, v in r.items() if k.endswith("_confidence") and v}


def confidence_lines(pieces):
    """How sure the tool was against how often it was right (the standard report's calibration).
    Two views: the level the pipeline gave the value before the judge, and where the final value
    went. Every piece needs "level"; a piece with no level counts under "no level"."""
    def line(name, some, column):
        graded = [p for p in some if p[column]]
        right = sum(p[column] == "right" for p in graded)
        return f"    {name:<40} {right:>4} of {len(graded):<4} {right / len(graded):>4.0%}" if graded else None

    rows = [line(f"before the judge, level {level or 'no level'}", [p for p in pieces if p.get("level", "") == level], "before")
            for level in ("high", "medium", "low", "")]
    rows += [line("final value, out with no person", [p for p in pieces if p["route"] == "out"], "now"),
             line("final value, sent to a person", [p for p in pieces if p["route"] == "review"], "now"),
             line("final value, sent to a person and low", [p for p in pieces if p["route"] == "review"
                                                            and p.get("level") == "low"], "now")]
    return ["  how sure the tool was, against how often it was right (right of graded):"] + [r for r in rows if r] + \
        ["    (the level is the pipeline's, given before the judge; it is not recomputed when the judge changes a value)"]


def report(tags, flags):
    key_path = flags.get("--key") if isinstance(flags.get("--key"), str) else None
    rules = collections.Counter()
    for tag in tags:   # one tag at a time: two tags on the same products are two results, never one pool
        files = [p for p in sorted(DATA.glob(f"phase7_{tag}_*.csv")) if not p.stem.endswith(("_filled", "_review"))]
        by_category = {}
        for path in files:
            lines = list(csv.DictReader(path.open()))
            if lines and lines[0]["tag"] == tag:   # "E" must not pick up the files of "EC"
                by_category[lines[0]["category"]] = lines
        all_lines = [r for lines in by_category.values() for r in lines]
        if not all_lines:
            print(f"\n== {tag}: no run found")
            continue
        everything, ungraded = [], 0
        for category, lines in by_category.items():
            for r in lines:
                rules[tag, r["route"], r["rule"]] += 1
            pieces, not_gradable = graded(tag, category, lines, key_path, all_lines)
            levels = levels_of(tag, category)
            for p in pieces:
                p["level"] = levels.get((p["product_id"], p["unit"].split(":")[0]), "")
            print_rows(f"{tag} {category}", pieces, not_gradable)
            everything += pieces
            ungraded += not_gradable
        print_rows(f"ALL TOGETHER, {tag}", everything, ungraded)
        print("\n".join(confidence_lines(everything)))
    print("\nwhere each field went, and by which rule (all fields, graded or not):")
    for (tag, route, rule), n in sorted(rules.items(), key=lambda x: (x[0][0], x[0][1], -x[1])):
        print(f"  {tag:<9} {route:<7} {n:>4}  {rule}")
    print("\nRow 3 is what a perfect review could reach, counted from the answer key. It is not a result:")
    print("the real row 3 comes after a person has worked the review list.")
    from enrichment import hosted
    print(f"spent so far, all runs: ${hosted.Ledger().spent():.4f} of ${hosted.LIMIT:.2f}")


if __name__ == "__main__":
    ARGS, FLAGS = flags_and_args(sys.argv[1:])
    if len(ARGS) == 3 and ARGS[0] == "run":
        run(ARGS[1], ARGS[2], FLAGS)
    elif len(ARGS) == 4 and ARGS[0] == "seed":
        seed(ARGS[1], ARGS[2], ARGS[3])
    elif len(ARGS) >= 2 and ARGS[0] == "report":
        report(ARGS[1:], FLAGS)
    else:
        raise SystemExit(__doc__)
