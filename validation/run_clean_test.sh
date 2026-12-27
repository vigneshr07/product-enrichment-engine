#!/bin/sh
# Phase 6b, the clean test (D132): 40 products nobody has worked on, four runs on the same searches.
#   run_clean_test.sh fixed <category> ...   the first searches for every product, then the fixed
#                                            pipeline's three runs: C, B, A
#   run_clean_test.sh agent <category> ...   the agent's run, G (after "fixed" for that category)
#   A: Phase 6 rules.  B: today's rules.  C: B plus the third party's copy (test only, D124).
#   G: the agent, with C's rules.
# The fixed pipeline's runs go first, so that if the credits run short it is the agent's own extra
# searches that go short and never the first searches all four runs share. (The 10 monitors ran
# all four in one go, 2026-12-26.) A run that stopped can be started again: finished products are skipped.
# Search credits: never more than CAP lines in the shared search file (1 line = 1 credit).
# Tags clean2A, clean2B, clean2C, clean2G. (Tags cleanA to cleanG are the first attempt of 2026-12-26,
# kept but not used: a review found its runs did not meet the same web, see docs/phase6b-plan.md.)
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
HELD=data/validation/tavily_results_held.jsonl
CAP=145   # 150 allowed by VR; about 3 went into the probes, 2 kept spare
PHASE6="always_one,amazon_name,count_phrases,inch_fractions,label_units,largest_quote,no_cable_weight,none_is_no,one_product,other_languages,other_version,own_code_ending,port_words,quote_spaces,say_no,silent_no,size_in_quote,size_pairs,spec_words,specific_choice,synonyms,title_rounding,unit_words,unsure_page,variant_cap"
left() { n=0; [ -f "$HELD" ] && n=$(wc -l < "$HELD"); echo $((CAP - n)); }
ids() { $PY -c "import csv,sys; print(' '.join(r['product_id'] for r in csv.DictReader(open('validation/products_clean.csv')) if r['category']==sys.argv[1]))" "$1"; }
run() { tag=$1; fix=$2; c=$3; shift 3
  echo "=== $tag $c  $(date '+%H:%M')  credits left $(left)"
  $PY validation/round_b.py --tag "$tag" --titles clean --held --products $(ids "$c") --fixes "$fix" --read all --pages 5 --early-stop --max-credits "$(left)" "$@" 2>&1 | grep -v Ignoring
}
mode=$1; shift
for c in "$@"; do
  if [ "$mode" = fixed ]; then
    echo "=== searches $c  $(date '+%H:%M')  credits left $(left)"
    $PY validation/round_b.py --tag cleanS --titles clean --held --search-only --products $(ids "$c") --max-credits "$(left)" 2>&1 | grep -v Ignoring
    run clean2C "all,third_party_copy" "$c"
    run clean2B "all" "$c"
    run clean2A "$PHASE6" "$c"
  elif [ "$mode" = agent ]; then
    run clean2G "all,third_party_copy" "$c" --agent --decider qwen3:8b-q4_K_M
  else
    echo "first word: fixed or agent"; exit 2
  fi
done
echo "=== done $mode $(date '+%H:%M')  credits left $(left)"
