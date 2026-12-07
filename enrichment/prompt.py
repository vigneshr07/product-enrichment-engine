"""The prompt and the answer shape for one product (extraction spec sections 3 to 5).

Three things live here:
- PROMPT_VERSION: change it whenever the wording changes, so runs can be compared.
- SCHEMA: the fixed JSON shape Ollama forces the model's answer into.
- build_prompt(row): fills the template with one product's text.

Brand is not asked for: code copies it from the brand column (spec section 4).
"""

import json

from enrichment.normalize import PORT_TYPES

PROMPT_VERSION = "p4"   # bump to p2, p3... after any wording change
# p2 (2026-12-02): color, ports and resolution lines tightened after the p1 error analysis
# p3 (2026-12-02): refresh rate = highest at native resolution, no overclock; ports count inputs and outputs
# p4 (2026-12-07): ports split: USB-C/USB-A downstream, USB-C up, USB-B up, Thunderbolt (VR)

# The 6 single-value fields the model extracts. Ports has its own shape (a list).
TEXT_FIELDS = ["screen_size", "refresh_rate", "resolution",
               "color", "panel_type", "dimensions"]

# ---------- the instructions (VR: this wording is yours to edit) ----------

INSTRUCTIONS = """You extract product specifications for a computer monitor.

Use ONLY the product text below. Do not use memory or general knowledge about this model, its series or similar models. Do not guess, estimate or work a value out from other clues. If the text does not state a field, leave its value and quote empty. A missing value is fine; a wrong value is not.

For every value, first copy the exact quote from the text that states it, word for word, then give the value as written in that quote, with its unit.

Fields:
- screen_size: the diagonal screen size, with unit (e.g. 27", 68.6 cm).
- refresh_rate: the highest refresh rate at the native resolution, with unit (e.g. 144Hz). Not an overclocked value, and not a rate that needs a lower resolution.
- resolution: the native (maximum) resolution of THIS model in pixels (e.g. 2560 x 1440), or its name if no pixels are given (e.g. Full HD, 4K). Ignore "up to" claims and other display modes.
- color: the physical color of the monitor's frame and body, only if the text names a color (e.g. black, white, silver). Words about finish, material or design (glossy, metal, slim) are not colors. Not color technology, color gamut or number of colors. If no color is named, leave it empty.
- panel_type: the display panel technology (e.g. IPS, VA, TN, OLED). LED, LCD and TFT are not panel types.
- dimensions: width x height x depth WITHOUT the stand, with unit. If only the size with stand is given, leave it empty.
- ports: one entry per connector type the text mentions: HDMI, DP (DisplayPort), USB-C, USB-A, USB-C up, USB-B up, Thunderbolt, VGA, DVI, Audio (headphone or audio jack). Inputs and outputs both count (e.g. a DisplayPort output is a DP port). USB-C and USB-A are downstream ports only (for devices). The upstream port that connects to the computer is "USB-C up" or "USB-B up" by its shape. A Thunderbolt port is "Thunderbolt" only, not also USB-C or DP. Leave out any type the text does not mention; never give a count of 0 for a port that is not mentioned. Give the count only if the text states it; otherwise leave count empty."""


# ---------- the answer shape ----------

def _quote_then_value():
    # Quote comes before value on purpose: the model writes the quote first,
    # then the value it just copied, instead of a value it then justifies.
    return {
        "type": "object",
        "properties": {"quote": {"type": "string"}, "value": {"type": "string"}},
        "required": ["quote", "value"],
    }


SCHEMA = {
    "type": "object",
    "properties": {
        **{field: _quote_then_value() for field in TEXT_FIELDS},
        "ports": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "quote": {"type": "string"},
                    "type": {"type": "string", "enum": PORT_TYPES},
                    "count": {"type": ["integer", "null"]},
                },
                "required": ["quote", "type", "count"],
            },
        },
    },
    "required": TEXT_FIELDS + ["ports"],
}


# ---------- filling the template ----------

def product_text(row):
    """The product text the model sees. Empty parts are left out."""
    parts = [("Title", row.get("name")),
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
    example = {"name": "iiyama G-MASTER G2445HSU-B2", "brand": "iiyama",
               "model_number": "G2445HSU-B2",
               "description": "Indulge in exceptional gaming with the 24\" G2445HSU monitor..."}
    print(build_prompt(example))
    print("\n--- schema ---")
    print(json.dumps(SCHEMA, indent=2)[:600], "...")
