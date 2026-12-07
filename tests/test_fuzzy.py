"""Fuzzy tier: best page by cosine similarity; a suggestion only above the threshold.

A fake embedding stands in for Ollama: each text becomes counts of a few letters,
so the test runs in milliseconds and needs no model.
"""

import unittest

import numpy as np

from enrichment.fuzzy import FuzzyIndex, suggestion


def fake_embed(texts):
    rows = []
    for t in texts:
        t = t.split(": ", 1)[1].lower()
        rows.append([t.count(c) + 0.01 for c in "abcdexyz"])
    v = np.array(rows, dtype=float)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


class FuzzyTest(unittest.TestCase):
    def setUp(self):
        index = [("p-abc", "aaa bbb ccc", ""), ("p-xyz", "xxx yyy zzz", "")]
        self.fuzzy = FuzzyIndex(index, embed_fn=fake_embed)

    def test_best_page(self):
        page, score = self.fuzzy.best("abc abc")
        self.assertEqual(page, "p-abc")
        self.assertGreater(score, 0.9)

    def test_no_suggestion_below_threshold(self):
        self.assertEqual(suggestion(self.fuzzy, "dddd eeee"), "")   # unlike both pages

    def test_suggestion_text(self):
        self.assertTrue(suggestion(self.fuzzy, "xyz").startswith("possible match: p-xyz"))
