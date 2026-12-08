"""Rules agreed with VR on 2026-12-07, after reviewing the 10 new wrong values on test.

1. Ports split: USB-C and USB-A are downstream; USB-C up, USB-B up and Thunderbolt are their own types.
2. Refresh rate range gives its top value.
3. A color quote naming several colors fills nothing and goes to review.
4. A resolution that doesn't fit the aspect ratio the text states is removed.
5. Panel type must be IPS, VA, TN or OLED; anything else is left empty.
6. Dimensions must be the without-stand row when the quote holds both rows.
"""

import unittest

from enrichment.categories.monitors.rules import dimensions_from_stand_row, fits_aspect_ratio, port_from_quote
from enrichment.extract import process_row
from enrichment.normalize import normalize
from enrichment.prompt import TEXT_FIELDS

RUN_INFO = {"run_id": "t", "model": "fake", "prompt_version": "p4"}


def run(description, **fields):
    row = {"product_id": "p1", "name": "Brand X1", "brand": "Dell", "model_number": "", "description": description}
    ans = {f: {"quote": "", "value": ""} for f in TEXT_FIELDS}
    ans["ports"] = fields.pop("ports", [])
    for f, (quote, value) in fields.items():
        ans[f] = {"quote": quote, "value": value}
    return process_row(row, lambda prompt: {"answer": ans, "seconds": 0.1}, RUN_INFO)


class PortsSplit(unittest.TestCase):
    def test_new_types_parse(self):
        self.assertEqual(normalize("ports", "USB-C:1; USB-C up:1; USB-B up:1; Thunderbolt:2"),
                         {"USB-C": 1, "USB-C up": 1, "USB-B up": 1, "Thunderbolt": 2})

    def test_thunderbolt_is_not_usb_c(self):
        self.assertFalse(port_from_quote("USB-C", 1, "1x Thunderbolt 4 (40Gbps) with PD 3.1"))
        self.assertTrue(port_from_quote("Thunderbolt", 1, "1x Thunderbolt 4 (40Gbps) with PD 3.1"))

    def test_usb_c_counts_downstream_only(self):
        quote = "USB-C: 1 upstream, 2 downstream"
        self.assertFalse(port_from_quote("USB-C", 3, quote))
        self.assertTrue(port_from_quote("USB-C", 2, quote))
        self.assertTrue(port_from_quote("USB-C up", 1, quote))

    def test_usb_b_upstream(self):
        self.assertTrue(port_from_quote("USB-B up", 1, "USB 3.2 Type B Up Stream: 1"))
        self.assertFalse(port_from_quote("USB-C", 1, "USB 3.2 Type B Up Stream: 1"))


class ZeroWithoutQuote(unittest.TestCase):
    def test_zero_with_no_quote_is_not_mentioned(self):
        out = run("2x HDMI", ports=[{"quote": "2x HDMI", "type": "HDMI", "count": 2},
                                     {"quote": "", "type": "DP", "count": 0},
                                     {"quote": "", "type": "USB-B up", "count": 0}])
        self.assertEqual((out["ports_value"], out["ports_status"]), ("HDMI:2", "found"))

    def test_zero_with_quote_is_still_checked(self):
        out = run("2x HDMI", ports=[{"quote": "no DisplayPort", "type": "DP", "count": 0}])
        self.assertEqual(out["ports_status"], "rejected")   # quote not in the text


class RefreshRange(unittest.TestCase):
    def test_range_gives_top(self):
        self.assertEqual(normalize("refresh_rate", "48Hz - 120Hz"), 120)
        self.assertEqual(normalize("refresh_rate", "48~165 Hz"), 165)

    def test_overclock_list_is_not_a_range(self):
        self.assertEqual(normalize("refresh_rate", "144Hz, 165Hz OC"), 144)


class SeveralColors(unittest.TestCase):
    def test_two_versions_on_page_fill_nothing(self):
        quote = "Black Front Bezel, Black Back Cabinet; White Front Bezel, White Back Cabinet"
        out = run(quote, color=(quote, "Black"))
        self.assertEqual((out["color_value"], out["color_status"]), ("", "partial"))
        self.assertEqual(out["needs_review"], "true")

    def test_one_color_fills(self):
        out = run("Cabinet colour: black", color=("Cabinet colour: black", "black"))
        self.assertEqual(out["color_value"], "black")


class AspectRatio(unittest.TestCase):
    def test_msi_copied_paragraph(self):
        self.assertFalse(fits_aspect_ratio("3840x1600", "Aspect Ratio 16:9 ... 21:9 3840 x 1600 Resolution"))

    def test_rounded_ratio_names_pass(self):
        self.assertTrue(fits_aspect_ratio("3440x1440", "Aspect ratio: 21:9"))
        self.assertTrue(fits_aspect_ratio("1920x1080", "no ratio stated"))

    def test_resolution_removed_in_pipeline(self):
        text = "Aspect Ratio 16:9. 21:9 3840 x 1600 Resolution"
        out = run(text, resolution=("21:9 3840 x 1600 Resolution", "3840 x 1600"))
        self.assertEqual((out["resolution_value"], out["resolution_status"]), ("", "rejected"))


class PanelTypeList(unittest.TestCase):
    def test_not_a_panel_type_is_left_empty(self):
        quote = "feature with a 178° wide-view angle"
        out = run(quote, panel_type=(quote, "178° wide-view angle"))
        self.assertEqual((out["panel_type_value"], out["panel_type_status"]), ("", "not_found"))

    def test_va_fills(self):
        out = run("Panel Type VA", panel_type=("Panel Type VA", "VA"))
        self.assertEqual(out["panel_type_value"], "VA")


class StandRow(unittest.TestCase):
    QUOTE = "Dimensions (W x H x D) [mm] 544.3 x 374.5 x 213.9; Without stand: 544.3 x 322.2 x 53.3"

    def test_first_row_rejected(self):
        self.assertFalse(dimensions_from_stand_row("544.3 x 374.5 x 213.9", self.QUOTE))
        out = run(self.QUOTE, dimensions=(self.QUOTE, "544.3 x 374.5 x 213.9"))
        self.assertEqual(out["dimensions_status"], "rejected")

    def test_without_stand_row_fills(self):
        out = run(self.QUOTE, dimensions=(self.QUOTE, "544.3 x 322.2 x 53.3"))
        self.assertEqual(out["dimensions_value"], "54.4 x 32.2 x 5.3")

    def test_label_unit_is_not_a_value(self):
        self.assertTrue(dimensions_from_stand_row("24.2 x 14.6 x 2.7", "Physical Without Stand (in.): 24.2 x 14.6 x 2.7"))


if __name__ == "__main__":
    unittest.main()
