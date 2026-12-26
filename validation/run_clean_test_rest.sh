#!/bin/sh
# Phase 6b, the clean test (D132): the four categories after the monitors (run_clean_test.sh).
#   run_clean_test_rest.sh <category> [<category> ...]
# The same four runs on the same searches. Differences from the monitors' script: the fixed
# pipeline's three runs (C, B, A) go first for every category and the agent (G) last for all,
# so that if the credit cap is reached it is the agent's own extra searches that go short,
# and never the first searches that all four runs share.
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
HELD=data/validation/tavily_results_held.jsonl
CAP=145   # 150 allowed by VR; about 3 went into the probes, 2 kept spare
PHASE6="always_one,amazon_name,count_phrases,inch_fractions,label_units,largest_quote,no_cable_weight,none_is_no,one_product,other_languages,other_version,own_code_ending,port_words,quote_spaces,say_no,silent_no,size_in_quote,size_pairs,spec_words,specific_choice,synonyms,title_rounding,unit_words,unsure_page,variant_cap"
left() { n=0; [ -f "$HELD" ] && n=$(wc -l < "$HELD"); echo $((CAP - n)); }
ids() { $PY -c "import csv,sys; print(' '.join(r['product_id'] for r in csv.DictReader(open('validation/products_clean.csv')) if r['category']==sys.argv[1]))" "$1"; }
run() { tag=$1; fix=$2; c=$3; shift 3
  echo "=== $tag $c  $(date '+%H:%M')  credits left $(left)"
  $PY validation/round_b.py --tag "$tag" --titles clean --held --products $(ids "$c") --fixes "$fix" --read all --max-credits "$(left)" "$@" 2>&1 | grep -v Ignoring
}
for c in "$@"; do
  echo "=== searches $c  $(date '+%H:%M')  credits left $(left)"
  $PY validation/round_b.py --tag cleanS --titles clean --held --search-only --products $(ids "$c") --max-credits "$(left)" 2>&1 | grep -v Ignoring
  run cleanC "all,third_party_copy" "$c"
  run cleanB "all" "$c"
  run cleanA "$PHASE6" "$c"
done
for c in "$@"; do
  run cleanG "all,third_party_copy" "$c" --agent --decider qwen3:8b-q4_K_M
done
echo "=== done $(date '+%H:%M')  credits left $(left)"
