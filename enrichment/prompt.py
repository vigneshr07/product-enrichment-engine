"""The prompt and the answer shape for one product (docs/phase1-extraction-design.md, sections 3 to 5).

Three things live here:
- PROMPT_VERSION: from the category's settings; change it whenever the wording changes.
- SCHEMA: the fixed JSON shape Ollama forces the model's answer into.
- build_prompt(row): fills the template with one product's text.

The field descriptions come from the category's settings.toml (VR: that wording is yours to edit).
Brand is not asked for: code copies it from the brand column (docs/requirements.md, section 3: brand is an input).
"""

import json

from enrichment.category import CATEGORY

PROMPT_VERSION = CATEGORY.settings["prompt"]["version"]

# Single-value fields the model extracts, in column order. Count fields (ports) have
# their own shape (a list) and come last in the prompt.
TEXT_FIELDS = CATEGORY.of_type("number", "pair", "choice", "size3d")
COUNT_FIELDS = CATEGORY.of_type("counts")

# ---------- the instructions ----------

HEADER = """You extract product specifications for {product}.

Use ONLY the product text below. Do not use memory or general knowledge about this model, its series or similar models. Do not guess, estimate or work a value out from other clues. If the text does not state a field, leave its value and quote empty. A missing value is fine; a wrong value is not.

For every value, first copy the exact quote from the text that states it, word for word, then give the value as written in that quote, with its unit.

Fields:"""

INSTRUCTIONS = "\n".join([HEADER.format(product=CATEGORY.product)] +
                         [f"- {f}: {CATEGORY.fields[f]['prompt']}" for f in TEXT_FIELDS + COUNT_FIELDS])


# ---------- the answer shape ----------

def _quote_then_value():
    # Quote comes before value on purpose: the model writes the quote first,
    # then the value it just copied, instead of a value it then justifies.
    return {
        "type": "object",
        "properties": {"quote": {"type": "string"}, "value": {"type": "string"}},
        "required": ["quote", "value"],
    }


def _quote_type_count(field):
    return {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "quote": {"type": "string"},
                "type": {"type": "string", "enum": CATEGORY.fields[field]["types"]},
                "count": {"type": ["integer", "null"]},
            },
            "required": ["quote", "type", "count"],
        },
    }


SCHEMA = {
    "type": "object",
    "properties": {
        **{field: _quote_then_value() for field in TEXT_FIELDS},
        **{field: _quote_type_count(field) for field in COUNT_FIELDS},
    },
    "required": TEXT_FIELDS + COUNT_FIELDS,
}


# ---------- filling the template ----------

def product_text(row):
    """The product text the model sees. Empty parts are left out."""
    # "wanted" (6b): the seller's title shown to the page reader, so it knows which size or version
    # is ours on a page that lists several. It is not an input column: a quote can't be taken from it.
    parts = [("Title", row.get("name") or row.get("wanted")),
             ("Brand", row.get("brand")),
             ("Model number", row.get("model_number")),
             ("Description", row.get("description")),
             ("Manufacturer page", row.get("page"))]  # Phase 2 page tier only
    return "\n".join(f"{label}: {text.strip()}" for label, text in parts
                     if text and text.strip())


def build_prompt(row):
    return (f"{INSTRUCTIONS}\n\n"
            f"Product text:\n{product_text(row)}\n\n"
            f"Answer in JSON.")


if __name__ == "__main__":
    # Print the prompt for one product, to read it as the model will.
    # Usage: uv run python -m enrichment.prompt
    print(build_prompt(CATEGORY.settings["prompt"].get("example", {})))
    print("\n--- schema ---")
    print(json.dumps(SCHEMA, indent=2)[:600], "...")
