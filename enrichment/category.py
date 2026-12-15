"""The active product category: its settings file and its rules file.

A category lives in enrichment/categories/<name>/:
  settings.toml   fields, types, words and patterns, prompt wording, scoring tolerances
  rules.py        checks that can't be written as settings (see monitors/rules.py)

Pick the category with the ENRICH_CATEGORY environment variable (default: monitors):

    ENRICH_CATEGORY=monitors uv run python -m enrichment.run ...

It is read once, when the engine is first imported.
"""

import importlib
import os
import tomllib
from pathlib import Path

CATEGORIES_DIR = Path(__file__).resolve().parent / "categories"
DEFAULT = "monitors"


class Category:
    def __init__(self, name):
        folder = CATEGORIES_DIR / name
        if not (folder / "settings.toml").exists():
            known = sorted(p.name for p in CATEGORIES_DIR.iterdir() if (p / "settings.toml").exists())
            raise ValueError(f"unknown category {name!r}; known: {', '.join(known)}")
        with open(folder / "settings.toml", "rb") as f:
            self.settings = tomllib.load(f)
        self.name = name
        self.product = self.settings["category"]["product"]
        self.search_word = self.settings["category"].get("search_word", "")
        self.fields = {f["name"]: f for f in self.settings["fields"]}   # in output column order
        self.brands = self.settings.get("brands", {})
        self._rules = None

    @property
    def rules(self):
        """The category's rules.py, loaded on first use (it imports the engine, which imports this)."""
        if self._rules is None:
            self._rules = importlib.import_module(f"enrichment.categories.{self.name}.rules")
        return self._rules

    def field_names(self):
        return list(self.fields)

    def of_type(self, *types):
        return [name for name, f in self.fields.items() if f["type"] in types]

    def type_of(self, field):
        return self.fields[field]["type"]


CATEGORY = Category(os.environ.get("ENRICH_CATEGORY", DEFAULT))
