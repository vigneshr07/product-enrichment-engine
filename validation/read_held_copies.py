"""D146: the local model reads the saved copies of the clean test's products that the run skipped.

Free: no search, no download, no paid model, no answer key. Needs Ollama running. The answers go
into the reader's answer cache, so later replays need no model. One category per process:

  .venv/bin/python validation/read_held_copies.py <category> <tag>      e.g. monitors pages20C
"""
import sys

sys.path[:0] = [".", "validation"]

import agreement_replay as replay  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    rows, out, read_pages, dropped, ask, _ = replay.replayed(sys.argv[1], sys.argv[2], live=True)
    pages = copies = errors = 0
    for row in rows:
        read, _ = read_pages(row)
        pages += len(read)
        copies += sum(bool(p.get("copy")) for p, _ in read)
        errors += sum(page_out.get("overall_status") == "error" for _, page_out in read)
        print(f"{row['product_id']:<14} pages {len(read):>2}, of them copies {sum(bool(p.get('copy')) for p, _ in read):>2}", flush=True)
    print(f"{sys.argv[2]} {sys.argv[1]}: pages {pages}, copies {copies}; read by the model now {ask.calls}, "
          f"from saved answers {ask.hits}; reads that failed {errors}; pages that no longer pass {len(dropped)}")
