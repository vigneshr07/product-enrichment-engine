"""One command: from a product file to a filled file, a review list and a run report (Phase 7).

For a test set whose products have never been searched (the never-seen test, run E). Per category,
one after another (the engine holds one category per process):
  1. the first search of every product (search credits; saved, so nothing is searched twice)
  2. the pipeline: our own downloads, the page checks, the local model reads every page
  3. with --copies: the local model reads every held copy that passes our checks (test only, D144, D146)
  4. agreement, the hosted judge (--judge), the release rule: the filled file and the review list
The report against an answer key is a separate step on purpose: this command never reads a key.

  .venv/bin/python validation/run_set.py new E --max-credits 140 --judge=paid --yes
  .venv/bin/python validation/run_set.py new EC --copies --max-credits 0 --judge=paid --yes
  .venv/bin/python validation/run_set.py new E --dry          shows the steps, runs nothing
  .venv/bin/python validation/run_set.py new DEV --products EB3 --max-credits 4 --judge=paid --yes   one product

  then:  .venv/bin/python validation/phase7.py report E --key=<the answer key>

A second tag on the same products (E without copies, EC with) spends no more search credits: the
searches are shared. A run that stopped can be started again: finished products are skipped and
saved judge answers are not paid twice.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FILES = {"new": HERE / "products_new.csv", "clean": HERE / "products_clean.csv"}
HELD = ROOT / "data" / "validation" / "tavily_results_held.jsonl"   # one line is one search credit
PY = str(ROOT / ".venv" / "bin" / "python")


def lines(path):
    return sum(1 for _ in path.open()) if path.exists() else 0


def by_category(path):
    found = {}
    for r in csv.DictReader(path.open()):
        found.setdefault(r["category"], []).append(r["product_id"])
    return found


def steps_for(titles, tag, category, ids, copies, judge, yes, credits_left):
    """The commands for one category, in order, as lists of words."""
    base = [PY, "validation/round_b.py", "--titles", titles, "--held", "--products", *ids]
    fixes = "all,third_party_copy" if copies else "all"
    out = [base + ["--tag", f"{tag}S", "--search-only", "--max-credits", str(credits_left)],
           base + ["--tag", tag, "--fixes", fixes, "--read", "all", "--max-credits", str(credits_left)]]
    if copies:
        out.append([PY, "validation/read_held_copies.py", category, tag])
    out.append([PY, "validation/phase7.py", "run", category, tag, f"--judge={judge}"] + (["--yes"] if yes else []))
    return out


def option(argv, name, default=None):
    """The value of --name, written as "--name=value" or as "--name value"."""
    for i, word in enumerate(argv):
        if word.startswith(name + "="):
            return word.split("=", 1)[1]
        if word == name:
            if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                raise SystemExit(f"{name} needs a value")
            return argv[i + 1]
    return default


def searched(path=None):
    """The products whose first search is saved."""
    path = path or HELD
    if not path.exists():
        return set()
    return {r["product_id"] for r in map(json.loads, path.open()) if r["query_type"] == "first"}


CREDITS_A_PRODUCT = 3   # the most a product's first search can take: the open search, the brand's site
#                         looked up, the search on that site. A second, looser search (only when no page
#                         passed) can take 2 more. The clean 40 took under 2 a product in all. If the
#                         credits run out, the run stops before that product: nothing is written for it.


def main(argv):
    flags = {a.split("=")[0] for a in argv if a.startswith("--")}
    unknown = flags - {"--max-credits", "--judge", "--categories", "--products", "--copies", "--yes", "--dry"}
    if unknown:
        raise SystemExit(f"not an option: {', '.join(sorted(unknown))}")
    with_value = {"--max-credits", "--judge", "--categories", "--products"}
    args = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in with_value)]
    if len(args) != 2 or args[0] not in FILES:
        raise SystemExit(__doc__)
    titles, tag = args
    try:
        cap = int(option(argv, "--max-credits", "0"))
    except ValueError:
        raise SystemExit("--max-credits needs a whole number") from None
    judge = option(argv, "--judge", "saved")
    if judge not in ("none", "saved", "paid"):
        raise SystemExit("--judge is none, saved or paid")
    yes, copies, dry = "--yes" in flags, "--copies" in flags, "--dry" in flags
    if judge == "paid" and not yes:
        raise SystemExit("--judge=paid spends money: add --yes after VR's yes")
    products = by_category(FILES[titles])
    only = option(argv, "--products")   # a few products only, e.g. one development product
    if only:
        products = {c: [p for p in ids if p in only.split(",")] for c, ids in products.items()}
        products = {c: ids for c, ids in products.items() if ids}
        if sum(map(len, products.values())) != len(set(only.split(","))):
            raise SystemExit(f"not every product of --products is in {FILES[titles].name}")
    wanted = option(argv, "--categories")
    categories = [c for c in products if not wanted or c in wanted.split(",")]
    todo = [pid for c in categories for pid in products[c] if pid not in searched()]
    start = lines(HELD)
    print(f"{titles} set, tag {tag}: {sum(len(products[c]) for c in categories)} products in {len(categories)} categories; "
          f"copies {'on (test only)' if copies else 'off'}; judge {judge}; search credits allowed {cap}; "
          f"products not searched yet {len(todo)}")
    if cap < CREDITS_A_PRODUCT * len(todo) and not dry:
        # a product whose search is not made would be written down as "no page" and never searched again
        raise SystemExit(f"stopped before anything ran: {len(todo)} products are not searched yet and a first search can "
                         f"take up to {CREDITS_A_PRODUCT} credits, so allow at least {CREDITS_A_PRODUCT * len(todo)} "
                         f"(--max-credits). That is a ceiling; the clean 40 took 71 in all.")
    for category in categories:
        for words in steps_for(titles, tag, category, products[category], copies, judge, yes, 0):
            left = max(0, cap - (lines(HELD) - start))
            words = [str(left) if before == "--max-credits" else w for before, w in zip([""] + words, words)]
            shown = " ".join(w if len(w) < 40 else w[:37] + "..." for w in words[1:])
            print(f"\n=== {category}: {shown}", flush=True)
            if dry:
                continue
            done = subprocess.run(words, cwd=ROOT)
            if done.returncode:
                raise SystemExit(f"stopped: that step failed (exit {done.returncode}). Start the same command again to go on.")
            if "--search-only" in words:
                missing = [pid for pid in products[category] if pid not in searched()]
                if missing:
                    raise SystemExit(f"stopped: no search was saved for {', '.join(missing)}. Nothing was run for {category}.")
    print(f"\nsearch credits used by this command: {lines(HELD) - start} of {cap} allowed")
    print(f"next: {PY.replace(str(ROOT) + '/', '')} validation/phase7.py report {tag} --key=<the answer key>")


if __name__ == "__main__":
    main(sys.argv[1:])
