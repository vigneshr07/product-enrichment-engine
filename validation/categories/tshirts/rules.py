"""Phase 5: empty hooks. This category has no code of its own."""
NOTES = ("\0",)
def quote_check(field, value, quote): return None
def value_check(field, value, quote, normalized, source_text): return None
def count_supported(field, kind, count, quote): return True
def cross_checks(out): return []
def weak_quote(field, quote): return False
