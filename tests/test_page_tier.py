"""Tests for the Phase 2 strict tier: identity check and merge rules."""

import tempfile
import unittest
from pathlib import Path

from enrichment.extract import output_columns
from enrichment.library import model_candidates, page_for
from enrichment.page_tier import flag, merge


def row_with(**fields):
    """An output row; fields like screen_size=("27.0", "found")."""
    out = {c: "" for c in output_columns()}
    for field, (value, status) in fields.items():
        out[f"{field}_value"], out[f"{field}_status"] = value, status
    return out


class ModelName(unittest.TestCase):
    def test_code_like_words_from_title(self):
        self.assertEqual(model_candidates("DELL UltraSharp U2717D"), ["U2717D"])
        self.assertEqual(model_candidates("iiyama ProLite XUB2292HSU-W6"), ["XUB2292HSU-W6"])
        self.assertEqual(model_candidates("Acer X32X QD-OLED monitor - 31.5\", 170Hz"), ["X32X"])


class Identity(unittest.TestCase):
    def check(self, title, page_html):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p1.html").write_text(page_html)
            return page_for({"product_id": "p1", "name": title}, Path(d))

    def test_model_name_in_heading_matches(self):
        text, reason = self.check("Dell U2717D", "<title>Dell U2717D spec</title><p>27 inch</p>")
        self.assertIn("27 inch", text)
        self.assertIn("exact match", reason)

    def test_model_name_only_in_body_does_not_match(self):
        text, reason = self.check("Dell U2717D", "<h1>Dell U2719D</h1><p>replaces U2717D</p>")
        self.assertIsNone(text)

    def test_different_suffix_does_not_match(self):
        text, _ = self.check("iiyama XUB2292HSU-W6", "<h1>ProLite XUB2292HSU-B6</h1>")
        self.assertIsNone(text)

    def test_case_and_hyphens_ignored(self):
        text, _ = self.check("Lenovo E24q-20", "<title>ThinkVision E24Q 20</title>")
        self.assertIsNotNone(text)

    def test_no_page(self):
        with tempfile.TemporaryDirectory() as d:
            text, reason = page_for({"product_id": "none", "name": "Dell U2717D"}, Path(d))
        self.assertEqual((text, reason), (None, "no page in library"))


class Merge(unittest.TestCase):
    def test_page_fills_a_gap(self):
        out = merge(row_with(dimensions=("", "not_found")),
                    row_with(dimensions=("61.1 x 36.4 x 5.0", "found")))
        self.assertEqual((out["dimensions_value"], out["dimensions_status"]),
                         ("61.1 x 36.4 x 5.0", "found"))

    def test_disagreement_is_a_conflict_and_page_wins(self):
        out = merge(row_with(screen_size=("24.0", "found")),
                    row_with(screen_size=("23.8", "found")))
        self.assertEqual((out["screen_size_value"], out["screen_size_status"]), ("23.8", "conflict"))
        self.assertEqual(out["screen_size_conflict"], "text: 24.0")

    def test_agreement_is_found(self):
        out = merge(row_with(panel_type=("IPS", "found")), row_with(panel_type=("IPS", "found")))
        self.assertEqual(out["panel_type_status"], "found")

    def test_page_silent_keeps_text(self):
        out = merge(row_with(color=("black", "found")), row_with(color=("", "not_found")))
        self.assertEqual((out["color_value"], out["color_status"]), ("black", "found"))

    def test_page_rejected_does_not_replace_a_text_value(self):
        out = merge(row_with(color=("black", "found")), row_with(color=("", "rejected")))
        self.assertEqual(out["color_status"], "found")

    def test_page_rejected_shows_when_text_had_nothing(self):
        out = merge(row_with(color=("", "not_found")), row_with(color=("", "rejected")))
        self.assertEqual(out["color_status"], "rejected")

    def test_rejection_reason_survives_merge_and_flag(self):   # D78
        page = row_with(color=("", "rejected"))
        page["color_reason"] = "color: quote not in text"
        out = flag(merge(row_with(color=("", "not_found")), page), ["page: exact match on X"])
        self.assertEqual(out["color_reason"], "color: quote not in text")

    def test_conflict_flags_review(self):
        out = flag(row_with(screen_size=("23.8", "conflict")), ["page: exact match on X"])
        self.assertEqual(out["needs_review"], "true")
        self.assertIn("screen_size: conflict", out["review_reason"])


if __name__ == "__main__":
    unittest.main()


class SavedPageErrorTest(unittest.TestCase):
    """A replay must repeat a saved page error, not replay the text answer stored in that row."""

    def test_error_is_found(self):
        from enrichment.page_tier import saved_page_error

        class Saved:
            stored = {"ic-1": {"review_reason": "page: exact match on X; page error: context too small"},
                      "ic-2": {"review_reason": "page: exact match on Y"}}
        self.assertEqual(saved_page_error(Saved, "ic-1"), "context too small")
        self.assertEqual(saved_page_error(Saved, "ic-2"), "")
        self.assertEqual(saved_page_error(Saved, "ic-3"), "")
