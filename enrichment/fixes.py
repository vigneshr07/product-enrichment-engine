"""On/off switches for the Phase 5 fixes (D92), so each one can be turned off alone.

Set before the engine is imported:  ENRICH_FIXES=all  (every fix on), a comma list of names
(only those on), or unset / empty (all off: the engine behaves exactly as before D92).
The names match the findings in docs/phase5-results.md.
"""

import os

ALL = {
    "quote_spaces",      # 6: the quote finder ignores spaces around quote marks and brackets
    "label_units",       # 7: a unit in the field's label, a bare number for a named field
    "unit_words",        # 7: more unit spellings (centimetres, Zoll, gm/m2, 60W), thousands commas
    "count_phrases",     # 8: "1 fixed shelf and 4 adjustable shelves" = 5, "4x2 cubes" = 8
    "synonyms",          # 9: "retail fit" = regular
    "inch_fractions",    # 10: "34-1/2 in." = 34.5 in
    "largest_quote",     # 11: pick-largest also reads the quote
    "specific_choice",   # 12: the longest matching phrase wins ("classic fit" over "loose")
    "size_pairs",        # 13: "77x147 cm" is width x height
    "no_cable_weight",   # 14: a weight stated "with cable" is left blank
    "say_no",            # 15: a yes/no field the brand's full spec page never mentions is "no"
    "one_product",       # 1: listing, article and forum pages are not product pages
    "amazon_name",       # 2: the product title, not section labels, is the page's name
    "variant_cap",       # 4: a missing or extra rare model word caps the page at medium
    "own_code_ending",   # 21: our code without its ending is ours, not a sibling
    "spec_words",        # 21b: spec-looking title words ("144hz", "1ms") count little
    "unsure_page",       # D120: a value only a page that may be another product has is low, so always reviewed
    "other_languages",   # D121: "ohne Standfuß" = without stand, "schwarzen" = black, Japanese port words
    "port_words",        # D121: "2DP", "USB3.0"; the quote decides the port's type ("D-Sub" is VGA, not DVI)
    "none_is_no",        # D121: "Noise control None" = no, for yes/no fields
    "size_in_quote",     # D121: a size written in the quote, though the reader left the value or unit out
    "silent_no",         # D122: a stray "Yes" or "No" on the page no longer blocks say_no; an exact page is enough
    "other_version",     # D122: a page whose name says youth, long sleeve or a sister code is not surely ours
    "always_one",        # D122: VGA and headphone ports named without a number count as one
    "title_rounding",    # D112: a title's 77 cm and a page's 76.5 cm agree; a big gap makes the page doubtful
    "walls",             # 6b: a "continue shopping" or "robot or human" page is a wall, an empty shell is no page;
                         #     the site is left alone for that product
    "free_failures",     # 6b: walls and failed downloads cost no page of the budget (the first few per product)
    "skip_hopeless",     # 6b: a review (by the result's title or address) or a social site is never opened
    "joined_words",      # 6b: the page's "Short Sleeve" matches our "Short-Sleeve"
    "code_in_name",      # 6b: our model number in the page's own name or address makes it our product
    "deep_collection",   # 6b: /collections/<list>/<product> is a product page when <product> names ours
    "title_to_reader",   # 6b: the page reader is shown the seller's title, to take our size or version
    "more_wording",      # 6b: "80+ hours", "100 小时", "5120-by-2880", "five shelves", a size next to a weight
    "fuller_counts",     # 6b: port types the winning page leaves out are taken from the next pages
    "title_size",        # 6b: a size in the seller's title that names no side is low, so reviewed
    "plain_quotes",      # 6b: a backslash the reader puts before an inch mark is dropped before the quote check
    "rich_stop",         # 6b: a strong brand page that mentions under 3 of our fields does not end the search
    "agent_sees_more",   # 6b: the agent sees each result's whole title and what the page says, and is told
                         #     what our checks turn away
    "size_range",        # D154 (VR): "27.5 to 28.3 inches" for a width, height or depth is its top value
    "all_results",       # VR's idea, TRY ONLY until decided: no title filter, every search result is opened
    "third_party_copy",  # 6b, TEST ONLY (D124): a page we could not download is read from what the search
                         #     provider holds of it (the passages it matched and the start of its page text)
}
TEST_ONLY = {"third_party_copy", "all_results"}   # "all" never turns these on: name them too, "all,third_party_copy"

_raw = os.environ.get("ENRICH_FIXES", "").strip()
_names = {n.strip() for n in _raw.split(",") if n.strip()}
ON = ((ALL - TEST_ONLY) if "all" in _names else set()) | (_names - {"all"})
_unknown = ON - ALL
if _unknown:
    raise ValueError(f"unknown fix names: {', '.join(sorted(_unknown))}")


def on(name):
    if name not in ALL:
        raise ValueError(f"unknown fix name: {name}")
    return name in ON
