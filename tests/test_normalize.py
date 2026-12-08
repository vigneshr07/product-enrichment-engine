"""Code tests for normalization and the evidence check (spec section 5, Tests).

Run: uv run python -m unittest discover tests -v
"""

import unittest

from enrichment import normalize as n
from enrichment.evidence import evidence_found


class ScreenSize(unittest.TestCase):
    def test_inch_forms(self):
        for raw in ['27-inch', '27"', "27 inch", "27''", '27 Inches']:
            self.assertEqual(n.normalize("screen_size", raw), 27.0, raw)

    def test_inch_figure_beats_cm(self):
        # VR, 2026-12-07: the inch figure as the manufacturer writes it; cm is often rounded
        self.assertEqual(n.normalize("screen_size", '54.5 cm (21.4")'), 21.4)
        self.assertEqual(n.normalize("screen_size", '60.5 cm (23.8")'), 23.8)
        self.assertEqual(n.normalize("screen_size", '27" (69cm)'), 27.0)
        self.assertEqual(n.normalize("screen_size", '27" / 68 cm'), 27.0)

    def test_cm_converted_only_when_no_inches(self):
        self.assertEqual(n.normalize("screen_size", "68.6 cm"), 27.0)

    def test_decimal_comma(self):
        self.assertEqual(n.normalize("screen_size", '23,8" / 60,5 cm'), 23.8)
        self.assertEqual(n.normalize("dimensions", "61,5 x 37 x 6,9 cm"), (61.5, 37.0, 6.9))
        self.assertEqual(n.normalize("dimensions", "1,000 x 500 x 50 mm"), None)   # thousands comma: not a decimal

    def test_nothing_usable(self):
        self.assertIsNone(n.normalize("screen_size", ""))
        self.assertIsNone(n.normalize("screen_size", "large screen"))


class Resolution(unittest.TestCase):
    def test_pixels_any_spacing(self):
        self.assertEqual(n.normalize("resolution", "2560 x 1440 pixels"), "2560x1440")
        self.assertEqual(n.normalize("resolution", "FHD (1920x1080)"), "1920x1080")

    def test_pixels_beat_names(self):
        self.assertEqual(n.normalize("resolution", "Ultrawide WQHD 3440 X 1440"), "3440x1440")

    def test_names_only_from_spec(self):
        self.assertEqual(n.normalize("resolution", "Full HD"), "1920x1080")
        self.assertEqual(n.normalize("resolution", "UWQHD"), "3440x1440")
        self.assertEqual(n.normalize("resolution", "WQHD"), "2560x1440")
        self.assertEqual(n.normalize("resolution", "4K"), "3840x2160")
        self.assertIsNone(n.normalize("resolution", "HD Ready"))  # not on the list: no guess


class PanelType(unittest.TestCase):
    def test_mappings(self):
        cases = {"IPS": "IPS", "Rapid IPS": "IPS", "AH-IPS": "IPS", "IPS Black": "IPS",
                 "PLS": "IPS", "In-Plane Switching": "IPS", "MVA": "VA", "PVA": "VA",
                 "TN+Film": "TN", "QD-OLED": "OLED", "WVA": "other"}
        for raw, expected in cases.items():
            self.assertEqual(n.normalize("panel_type", raw), expected, raw)

    def test_panel_name_variants(self):
        self.assertEqual(n.normalize("panel_type", "ASUS FastIPS Display"), "IPS")
        self.assertEqual(n.normalize("panel_type", "In-Plane Switch panel"), "IPS")
        # found on the Phase 1 test set: hyphens or spaces in any position
        self.assertEqual(n.normalize("panel_type", "In-Plane-Switching technology"), "IPS")
        self.assertEqual(n.normalize("panel_type", "in plane switching"), "IPS")
        self.assertIsNone(n.normalize("panel_type", "LED technology"))
        self.assertEqual(n.normalize("panel_type", "WVA"), "other")

    def test_backlight_words_are_not_panel_types(self):
        for raw in ["LCD", "LED", "TFT", "Mini-LED"]:
            self.assertIsNone(n.normalize("panel_type", raw), raw)


class OtherFields(unittest.TestCase):
    def test_refresh_rate(self):
        self.assertEqual(n.normalize("refresh_rate", "144Hz"), 144)
        self.assertEqual(n.normalize("refresh_rate", "100 Hz"), 100)
        self.assertIsNone(n.normalize("refresh_rate", "fast"))

    def test_color_first_base_color_wins(self):
        self.assertEqual(n.normalize("color", "Midnight Black"), "black")
        self.assertEqual(n.normalize("color", "Black, Silver"), "black")
        self.assertEqual(n.normalize("color", "Gray"), "grey")
        self.assertEqual(n.normalize("color", "Champagne"), "other")

    def test_brand_aliases(self):
        self.assertEqual(n.brand("DELL"), "Dell")
        self.assertEqual(n.brand("Viewsonic"), "ViewSonic")
        self.assertEqual(n.brand("Alienware"), "Alienware")  # sub-brand kept
        self.assertEqual(n.brand("NewBrand"), "NewBrand")    # kept as written
        self.assertFalse(n.brand_is_known("NewBrand"))

    def test_ports_zero_is_a_value(self):
        self.assertEqual(n.normalize("ports", "HDMI:2; DP:1; DVI:0"), {"HDMI": 2, "DP": 1, "DVI": 0})
        self.assertIsNone(n.normalize("ports", ""))

    def test_dimensions_mm_to_cm(self):
        self.assertEqual(n.normalize("dimensions", "540 mm x 323 mm x 65 mm"), (54.0, 32.3, 6.5))
        self.assertEqual(n.normalize("dimensions", "61.1 x 36.6 x 5.3"), (61.1, 36.6, 5.3))
        self.assertIsNone(n.normalize("dimensions", "540 mm x 323 mm"))  # needs all three
        self.assertEqual(n.normalize("resolution", "Full-HD resolution"), "1920x1080")
        self.assertEqual(n.normalize("resolution", "Quad HD"), "2560x1440")
        self.assertEqual(n.normalize("dimensions", "540 x 323 x 65 mm"), (54.0, 32.3, 6.5))  # unit once at the end


class Evidence(unittest.TestCase):
    source = "Expand your view with this 54.5 cm (21.45-inch)\n diagonal, FHD monitor."

    def test_real_quote_found(self):
        self.assertTrue(evidence_found("54.5 cm (21.45-inch) diagonal", self.source))

    def test_case_and_spacing_ignored(self):
        self.assertTrue(evidence_found("FHD   MONITOR", self.source))

    def test_made_up_quote_rejected(self):
        self.assertFalse(evidence_found("144 Hz refresh rate", self.source))
        self.assertTrue(evidence_found('23.8" diagonal', "the 23.8” diagonal screen"))   # curly vs straight

    def test_empty_quote_rejected(self):
        self.assertFalse(evidence_found("", self.source))


if __name__ == "__main__":
    unittest.main()
