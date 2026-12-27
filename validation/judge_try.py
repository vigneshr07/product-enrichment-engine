"""The hosted judge on ONE product from a run we already have (Phase 7, item 2).

Saved pages and saved reader answers only: no search, no download, no credits.

  dry   builds the request, counts its tokens per model (free) and shows the most it could cost.
        No model is called and nothing is spent.
  paid  calls the models and checks every claim. Costs money. Needs --yes on the command line.

  .venv/bin/python validation/judge_try.py dry  furniture all20f NF1
  .venv/bin/python validation/judge_try.py paid furniture all20f NF1 --models opus,sonnet,haiku --yes

Output (local only): data/validation/judge_request_<product>.txt (what is sent) and, for paid,
data/validation/judge_try_<product>.json (every model's checked claims).
"""
import json
import os
import sys

os.environ.setdefault("ENRICH_FIXES", "all")   # as the runs were made
sys.path[:0] = [".", "validation"]

import agreement_replay as replay  # noqa: E402

MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else True) for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 4 or args[0] not in ("dry", "paid"):
        raise SystemExit(__doc__)
    mode, category, tag, pid = args
    names = (flags.get("--models") or "opus,sonnet,haiku").split(",") if flags.get("--models") is not True else []
    models = [MODELS[n] for n in names]
    if mode == "paid" and not flags.get("--yes"):
        raise SystemExit("paid mode spends money: add --yes when VR is here to count the result")

    rows, out, read_pages, dropped, ask, _ = replay.replayed(category, tag)
    from enrichment import hosted, steps
    from enrichment import hosted_judge as hj

    row = next(r for r in rows if r["product_id"] == pid)
    read, _ = read_pages(row)
    pages = hj.pages_for(read, steps.host)
    system, user = hj.build_request(row, out[pid], pages)
    request_path = replay.DATA / f"judge_request_{pid}.txt"
    request_path.write_text(f"--- SYSTEM ---\n{system}\n\n--- USER ---\n{user}\n")

    print(f"{pid}: {row['name']}")
    print(f"fields asked: {', '.join(hj.fields())}")
    print(f"pages sent: {len(pages)} (reader answers not saved: {ask.calls}; pages that no longer pass: {len(dropped)})")
    for p in pages:
        took = "; ".join(f"{f}={p['read'][f + '_value']}" for f in hj.fields() if p["read"].get(f + "_value")) or "nothing"
        print(f"  {p['id']} {p['kind']:<10} {len(p['text']):>6} chars  {p['site']}  | reader took: {took}")
    print("our rule picked: " + ("; ".join(f"{f}={out[pid][f + '_value']}" for f in hj.fields() if out[pid].get(f + "_value")) or "nothing"))
    print(f"request: {len(system) + len(user)} characters, saved to {request_path}")

    model = hosted.Hosted(hosted.make_client())
    print(f"\nspent so far: ${model.ledger.spent():.4f} of ${model.ledger.limit:.2f}")
    if mode == "dry":
        print("dry mode: tokens counted by the provider (free), no model called")
        for name in models:
            e = model.estimate(name, system, user)
            print(f"  {name:<18} {e['prompt_tokens']:>7} tokens in | at most ${e['worst_case']:.4f} "
                  f"(all {e['max_tokens']} output tokens used) | likely about ${e['likely']:.4f}")
        return

    results = {}
    for name in models:
        checked, facts = hj.judge(model, name, row, out[pid], pages)
        results[name] = {"facts": {k: v for k, v in facts.items() if k != "answer"}, "raw": facts["answer"], "checked": checked}
        print(f"\n{name}" + (f" ({facts['problem']})" if facts["problem"] else ""))
        for field, c in checked.items():
            where = f"{c['page']} {c['kind']}" if c["page"] else ""
            print(f"  {field:<16} {c['status']:<12} {c['value'] or '-':<12} {where:<16} {c['reason']}")
            if c["quote"]:
                print(f"  {'':<16} quote: {c['quote'][:110]}")
            if c["proof"]:
                print(f"  {'':<16} proof: {c['proof'][:110]}")
            if c["why"]:
                print(f"  {'':<16} why:   {c['why'][:160]}")
    path = replay.DATA / f"judge_try_{pid}.json"
    path.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(f"\nsaved: {path}; spent so far ${model.ledger.spent():.4f}")


if __name__ == "__main__":
    main()
