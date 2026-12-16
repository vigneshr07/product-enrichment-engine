"""Phase 5 (D79), throwaway: the three field lists, written 2026-12-15 BEFORE any page was seen.

A field list is what a catalog team could give us: field name, kind, allowed values with the
words people use for them, or a unit. make_settings() turns it into the settings file the
engine already reads. No category has any code of its own (rules.py only holds empty hooks).
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Units are regular expressions; a unit that ends in a letter ends at a word boundary (\\b),
# so 11.8"W and "5.3 oz/yd²" are read but "in" never matches the start of "inside".
LENGTH = [(r"cm\b", 1), (r"mm\b", 0.1), (r'inches\b|inch\b|in\b\.?|"|”|″', 2.54)]   # to cm
WEIGHT = [(r"kg\b", 1000), (r"grams?\b|gms?\b|g\b", 1), (r"ounces?\b|oz\b", 28.35)]       # to g

CATEGORIES = {
    "headphones": ("a pair of headphones", "headphones", [
        ("wearing_style", "choice", {"over-ear": ["over ear", "over the ear", "around ear", "around the ear", "circumaural"],
                                     "on-ear": ["on ear", "supra aural"], "in-ear": ["in ear", "earbuds", "earbud"]},
         "how the headphones are worn: over-ear, on-ear or in-ear."),
        ("connection", "choice", {"wireless": ["wireless", "bluetooth"], "wired": ["wired", "cable", "cord"]},
         "wireless if the headphones work over Bluetooth or radio, otherwise wired."),
        ("noise_cancelling", "choice", {"no": ["no active noise", "no noise", "without noise", "without active noise"],
                                        "yes": ["noise cancelling", "noise canceling", "noise cancellation", "anc"]},
         "yes if the headphones have active noise cancelling, no if the text says they do not. Noise cancelling only for the microphone does not count."),
        ("battery_life", "largest", [(r"hours?\b|hrs?\b|h\b", 1)],
         "the longest stated music playtime on one charge, in hours, with unit. Not charging time and not talk time."),
        ("weight", "number", WEIGHT, "the weight of the headphones, with unit. Not the package or shipping weight."),
    ]),
    "tshirts": ("a t-shirt", "t-shirt", [
        ("material", "first", {"cotton": ["cotton"], "polyester": ["polyester"], "linen": ["linen"], "wool": ["wool"],
                               "viscose": ["viscose", "rayon"], "nylon": ["nylon", "polyamide"]},
         "the main fabric material: the one with the highest share."),
        ("fit", "choice", {"oversized": ["oversized", "boxy"], "relaxed": ["relaxed", "loose"], "slim": ["slim", "fitted"],
                           "regular": ["regular", "classic fit", "standard fit"]},
         "the fit of this t-shirt: regular, slim, relaxed (also called loose) or oversized."),
        ("sleeve_length", "choice", {"sleeveless": ["sleeveless"], "short": ["short sleeve", "short sleeved"],
                                     "long": ["long sleeve", "long sleeved"]},
         "the sleeve length: short, long or sleeveless."),
        ("neckline", "choice", {"crew": ["crew", "crewneck", "round neck"], "v-neck": ["v neck"], "henley": ["henley"], "polo": ["polo"]},
         "the neckline: crew (also called round neck), v-neck, henley or polo."),
        ("fabric_weight", "number", [(r"g\s*/\s*m²|g\s*/\s*m2\b|gsm\b|g\s*/\s*sq\.?\s*m\b", 1),
                                      (r"oz\.?\s*/\s*(?:sq\.?\s*)?yd(?:²|2)?|ounces?\b|oz\b", 33.906)],
         "the weight of the fabric, with unit (for example 180 g/m² or 5.3 oz). Not the weight of the shirt."),
    ]),
    "bookcases": ("a bookcase or shelf unit", "bookcase", [
        ("material", "first", {"particleboard": ["particleboard", "particle board", "chipboard"], "mdf": ["mdf", "fibreboard", "fiberboard"],
                               "engineered wood": ["engineered wood", "laminated wood"], "solid wood": ["solid wood", "solid pine", "pine", "oak"],
                               "metal": ["metal", "steel", "iron"]},
         "the main material of the frame and shelves."),
        ("width", "number", LENGTH, "the overall width of the product, with unit."),
        ("height", "number", LENGTH, "the overall height of the product, with unit."),
        ("depth", "number", LENGTH, "the overall depth of the product, with unit."),
        ("shelves", "count", [(r"shelves\b|shelf\b|tiers?\b", 1)], "the number of shelves or tiers, with the word."),
    ]),
}
# D92 finding 9: words added after Round B, used only when the "synonyms" switch is on
MORE = {("tshirts", "fit"): {"regular": ["retail fit"]}}

RULES = '''"""Phase 5: hooks. No category has code of its own; the D92 weight rule is shared."""
import re
from enrichment import fixes
NOTES = ("\\0",)
def quote_check(field, value, quote): return None
def value_check(field, value, quote, normalized, source_text):
    # D92 finding 14: a weight stated only "with cable" is not the headphones' weight
    if (fixes.on("no_cable_weight") and field == "weight"
            and re.search(r"\\b(with|incl\\.?|including)\\s+(the\\s+)?cable", quote or "", re.I)
            and not re.search(r"\\bwithout\\s+(the\\s+)?cable", quote or "", re.I)):
        return "not_found", "weight: only stated with the cable"
    return None
def count_supported(field, kind, count, quote): return True
def cross_checks(out): return []
def weak_quote(field, quote): return False
'''


def words(value, options):
    """'over-ear', ['over ear'] -> one pattern; a space or hyphen matches either.

    The value's own word is always one of its patterns: the model answers with the value
    ("yes"), and the check only passes if that answer reads as the same value as its quote.
    """
    alts = [re.escape(o).replace(r"\ ", r"[\s-]*").replace(r"\-", r"[\s-]*") for o in [value] + options]
    return r"\b(?:" + "|".join(dict.fromkeys(alts)) + r")\b"


def toml(text):
    return "'''" + text + "'''"


def make_settings(name):
    product, word, fields = CATEGORIES[name]
    out = [f"# Phase 5 (D79): made by validation/fields.py from a plain field list", "[category]", f'name = "{name}"',
           f'product = "{product}"', f'search_word = "{word}"', "", "[prompt]", 'version = "v1"', "",
           "[[fields]]", 'name = "brand"', 'type = "brand"']
    for field, kind, spec, prompt in fields:
        out += ["", "[[fields]]", f'name = "{field}"', f'type = "{"number" if kind in ("number", "count", "largest") else "choice"}"',
                "prompt = " + toml(prompt)]
        if kind in ("choice", "first"):
            out.append(f'pick = "{"first_in_text" if kind == "first" else "first_in_list"}"')
            out.append("values = [")
            out += [f'  {{ value = "{v}", pattern = {toml(words(v, w))} }},' for v, w in spec.items()]
            out.append("]")
            if (name, field) in MORE:
                out.append("more = [")
                out += [f'  {{ value = "{v}", pattern = {toml(words(v, w))} }},' for v, w in MORE[(name, field)].items()]
                out.append("]")
        else:
            if kind == "largest":   # several values on the page: the largest is the answer (D90)
                out.append('pick = "largest"')
            out += [f"decimals = {1 if field in ('width', 'height', 'depth') else 0}", "decimal_comma = true", "units = ["]
            for unit, factor in spec:
                out.append("  { pattern = " + toml(r"(\d+(?:\.\d+)?)\s*-?\s*(?:" + unit + r")") + f", multiply = {factor} }},")
                if kind == "count":   # "Number of shelves: 5"
                    out.append("  { pattern = " + toml(r"(?:" + unit + r")\s*[:=-]?\s*(\d+)") + " },")
            out.append("]")
    folder = HERE / "categories" / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "settings.toml").write_text("\n".join(out) + "\n")
    (folder / "rules.py").write_text(RULES)
    (folder / "__init__.py").write_text("")


if __name__ == "__main__":
    for name in CATEGORIES:
        make_settings(name)
        print("made", HERE / "categories" / name / "settings.toml")
