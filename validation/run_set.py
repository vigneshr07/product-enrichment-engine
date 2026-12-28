"""One command: from a product file to a filled file, a review list and a run report (Phase 7).

For a test set whose products have never been searched (the never-seen test, run E). Per category,
one after another (the engine holds one category per process):
  1. the first search of every product (search credits; saved, so nothing is searched twice)
  2. the pipeline: our own downloads, the page checks, the local model reads every page
  3. with --copies: the local model reads every held copy that passes our checks (test only, D144, D146)
  4. agreement, the hosted judge (--judge), the release rule: the filled file and the review list
The report against an answer key is a separate step on purpose: this command never reads a key.

  .venv/bin/python validation/run_set.py new E --max-credits 80 --judge=paid --yes
  .venv/bin/python validation/run_set.py new EC --copies --max-credits 0 --judge=paid --yes
  .venv/bin/python validation/run_set.py new E --dry          shows the steps, runs nothing

  then:  .venv/bin/python validation/phase7.py report E --key=<the answer key>

A second tag on the same products (E without copies, EC with) spends no more search credits: the
searches are shared. A run that stopped can be started again: finished products are skipped and
saved judge answers are not paid twice.
"""
import csv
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


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else True) for a in argv if a.startswith("--")}
    values = dict(zip(argv, argv[1:]))   # "--max-credits 80" and "--categories a,b" are given as two words
    if len(args) < 2 or args[0] not in FILES:
        raise SystemExit(__doc__)
    titles, tag = args[0], args[1]
    cap = int(values.get("--max-credits", 0))
    judge = flags.get("--judge", "saved")
    if judge == "paid" and not flags.get("--yes"):
        raise SystemExit("--judge=paid spends money: add --yes after VR's yes")
    products = by_category(FILES[titles])
    wanted = values.get("--categories")
    categories = [c for c in products if not wanted or c in wanted.split(",")]
    start = lines(HELD)
    print(f"{titles} set, tag {tag}: {sum(len(products[c]) for c in categories)} products in {len(categories)} categories; "
          f"copies {'on (test only)' if flags.get('--copies') else 'off'}; judge {judge}; search credits allowed {cap}")
    for category in categories:
        for words in steps_for(titles, tag, category, products[category], bool(flags.get("--copies")), judge,
                               bool(flags.get("--yes")), 0):
            left = max(0, cap - (lines(HELD) - start))
            words = [str(left) if before == "--max-credits" else w for before, w in zip([""] + words, words)]
            shown = " ".join(w if len(w) < 40 else w[:37] + "..." for w in words[1:])
            print(f"\n=== {category}: {shown}", flush=True)
            if flags.get("--dry"):
                continue
            done = subprocess.run(words, cwd=ROOT)
            if done.returncode:
                raise SystemExit(f"stopped: that step failed (exit {done.returncode}). Start the same command again to go on.")
    print(f"\nsearch credits used by this command: {lines(HELD) - start} of {cap} allowed")
    print(f"next: {PY.replace(str(ROOT) + '/', '')} validation/phase7.py report {tag} --key=<the answer key>")


if __name__ == "__main__":
    main(sys.argv[1:])
