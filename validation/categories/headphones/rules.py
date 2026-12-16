"""Phase 5: hooks. No category has code of its own; the D92 weight rule is shared."""
import re
from enrichment import fixes
NOTES = ("\0",)
def quote_check(field, value, quote): return None
def value_check(field, value, quote, normalized, source_text):
    # D92 finding 14: a weight stated only "with cable" is not the headphones' weight
    if (fixes.on("no_cable_weight") and field == "weight"
            and re.search(r"\b(with|incl\.?|including)\s+(the\s+)?cable", quote or "", re.I)
            and not re.search(r"\bwithout\s+(the\s+)?cable", quote or "", re.I)):
        return "not_found", "weight: only stated with the cable"
    return None
def count_supported(field, kind, count, quote): return True
def cross_checks(out): return []
def weak_quote(field, quote): return False
