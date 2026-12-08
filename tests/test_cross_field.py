"""Cross-field check: refresh rate quote vs the product's resolution (VR, 2026-12-08)."""

import unittest

from enrichment.categories.monitors.rules import names_other_resolution
from enrichment.extract import process_row
from enrichment.prompt import TEXT_FIELDS


class NamesOtherResolution(unittest.TestCase):
    def test_sibling_row(self):
        self.assertTrue(names_other_resolution("Maximum resolution FHD 1920 x 1080 @ 144Hz", "2560x1440"))

    def test_own_row(self):
        self.assertFalse(names_other_resolution("Maximum resolution QHD 2560 x 1440 @ 60Hz", "2560x1440"))

    def test_dual_mode_names_own_resolution(self):
        self.assertFalse(names_other_resolution("160Hz at 3840 x 2160, 320Hz at 1920 x 1080", "3840x2160"))

    def test_no_pixels_in_quote(self):
        self.assertFalse(names_other_resolution("Refresh Rate 144Hz", "2560x1440"))

    def test_no_resolution_found(self):
        self.assertFalse(names_other_resolution("1920 x 1080 @ 144Hz", ""))


class InProcessRow(unittest.TestCase):
    def test_sibling_refresh_rejected(self):
        page = "Maximum resolution QHD 2560 x 1440 @ 60Hz\nMaximum resolution FHD 1920 x 1080 @ 144Hz"
        row = {"product_id": "p1", "name": "Dell U2717D", "brand": "Dell", "model_number": "", "description": page}
        ans = {f: {"quote": "", "value": ""} for f in TEXT_FIELDS}
        ans["resolution"] = {"quote": "QHD 2560 x 1440 @ 60Hz", "value": "2560 x 1440"}
        ans["refresh_rate"] = {"quote": "FHD 1920 x 1080 @ 144Hz", "value": "144"}
        ans["ports"] = []
        out = process_row(row, lambda p: {"answer": ans, "seconds": 0}, {"run_id": "t", "model": "f", "prompt_version": "p4"})
        self.assertEqual(out["resolution_value"], "2560x1440")
        self.assertEqual((out["refresh_rate_status"], out["refresh_rate_value"]), ("rejected", ""))
        self.assertIn("refresh_rate: quote names a different resolution", out["review_reason"])


if __name__ == "__main__":
    unittest.main()
