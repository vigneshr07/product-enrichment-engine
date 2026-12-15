"""Guards decided by VR on 2026-12-06 after the page-tier pilot.

1. Dimensions: only a quote that clearly says "without stand" counts. A quote that
   says "with stand", says both, or says neither is unclear: value removed, flagged.
2. USB-A counts downstream ports only. If the quote mentions an upstream port, the
   count must be the stated downstream number.
"""

import unittest

from enrichment.categories.monitors.rules import port_from_quote, says_without_stand
from enrichment.extract import process_row
from enrichment.prompt import TEXT_FIELDS


class WithoutStand(unittest.TestCase):
    def test_clear_without_stand(self):
        for quote in ["Product without stand (mm): 528 x 336 x 33 mm",
                      "Dimensions w/o stand: 61.1 x 36.4 x 5.0 cm",
                      "Dimensions (without base) 611.3 x 364.0 x 50.0 mm",
                      "Monitor head only: 539.8 x 323.6 x 50.4 mm"]:
            self.assertTrue(says_without_stand(quote), quote)

    def test_with_stand_or_unclear(self):
        for quote in ["Product with stand (mm): 528 x 410 x 184 mm",
                      "Dimensions (WxHxD): 528 x 336 x 33 mm",
                      "with stand 528 x 410 x 184, without stand 528 x 336 x 33"]:
            self.assertFalse(says_without_stand(quote), quote)


class DownstreamUsb(unittest.TestCase):
    def test_upstream_not_counted(self):
        quote = "5 x USB 3.0 ports (1 upstream, 4 downstream)"
        self.assertFalse(port_from_quote("USB-A", 5, quote))
        self.assertTrue(port_from_quote("USB-A", 4, quote))

    def test_plain_hub_count_still_works(self):
        self.assertTrue(port_from_quote("USB-A", 4, "USB HUB x4 (v. 3.2 Gen 1)"))

    def test_other_port_types_unaffected(self):
        self.assertTrue(port_from_quote("HDMI", 1, "1 x HDMI 1.4, USB upstream"))


class DimensionsInProcessRow(unittest.TestCase):
    def answer(self, quote, value):
        a = {f: {"quote": "", "value": ""} for f in TEXT_FIELDS}
        a["dimensions"] = {"quote": quote, "value": value}
        a["ports"] = []
        return lambda prompt: {"answer": a, "seconds": 1.0}

    def run_dims(self, page, quote, value):
        row = {"product_id": "p", "brand": "Philips", "page": page}
        info = {"run_id": "t", "model": "m", "prompt_version": "p3"}
        return process_row(row, self.answer(quote, value), info)

    def test_with_stand_quote_is_rejected_and_flagged(self):
        q = "Product with stand (mm): 528 x 410 x 184 mm"
        out = self.run_dims(q, q, "528 x 410 x 184 mm")
        self.assertEqual((out["dimensions_status"], out["dimensions_value"]), ("rejected", ""))
        self.assertIn("without stand", out["review_reason"])   # recorded; review decided by level (VR, 2026-12-08)

    def test_without_stand_quote_is_kept(self):
        q = "Product without stand (mm): 528 x 336 x 33 mm"
        out = self.run_dims(q, q, "528 x 336 x 33 mm")
        self.assertEqual((out["dimensions_status"], out["dimensions_value"]),
                         ("found", "52.8 x 33.6 x 3.3"))


if __name__ == "__main__":
    unittest.main()


class StandPositionAndQuoteUnitTest(unittest.TestCase):
    """VR, 2026-12-07: stand height positions are with-stand sizes; a unitless value takes its quote's unit."""

    def test_position_rows_make_the_quote_unclear(self):
        quote = ("Lowest Position 613.5 x 220.4 x 397.8 mm Highest Position 613.5 x 220.4 x 549.8 mm "
                 "Head Only 613.5 x 76.4 x 372.9 mm")
        self.assertFalse(says_without_stand(quote))

    def test_head_only_alone_still_counts(self):
        self.assertTrue(says_without_stand("Head Only 613.5 x 76.4 x 372.9 mm"))

    def test_unitless_value_takes_inches_from_quote(self):
        from enrichment.checks import value_from_quote
        quote = "Physical Without Stand (in.): 24.2 x 14.6 x 2.7"
        self.assertEqual(value_from_quote("dimensions", "24.2 x 14.6 x 2.7", quote), (61.5, 37.1, 6.9))

    def test_two_units_in_quote_left_alone(self):
        from enrichment.checks import value_from_quote
        quote = "613.5 x 76.4 x 372.9 mm (24.15 x 3.01 x 14.68 inches)"
        self.assertEqual(value_from_quote("dimensions", "613.5 x 76.4 x 372.9 mm", quote), (61.4, 37.3, 7.6))   # D61: largest first
