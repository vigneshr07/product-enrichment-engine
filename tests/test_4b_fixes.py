"""Phase 4b extraction fixes: D60 ("up to" resolution) and D61 (dimension order).

Run: uv run python -m unittest discover tests -v
"""

import unittest

from enrichment import normalize as n
from enrichment.category import CATEGORY


class DimensionOrder(unittest.TestCase):   # D61
    def test_philips_width_depth_height_is_reordered(self):
        self.assertEqual(n.normalize("dimensions", "806.1 x 114.7 x 356.5 mm"), (80.6, 35.6, 11.5))

    def test_already_in_order_is_unchanged(self):
        self.assertEqual(n.normalize("dimensions", "540 x 323 x 65 mm"), (54.0, 32.3, 6.5))

    def test_depth_first(self):
        self.assertEqual(n.normalize("dimensions", "5.3 x 61.1 x 36.6"), (61.1, 36.6, 5.3))

    def test_still_needs_three(self):
        self.assertIsNone(n.normalize("dimensions", "540 mm x 323 mm"))


class UpToResolution(unittest.TestCase):   # D60
    def check(self, quote):
        return CATEGORY.rules.quote_check("resolution", "3840x2160", quote)

    def test_up_to_is_rejected(self):
        self.assertEqual(self.check("up to 4K UHD resolution")[0], "rejected")
        self.assertEqual(self.check("Supports resolutions Up To 3840 x 2160")[0], "rejected")

    def test_plain_resolution_passes(self):
        self.assertIsNone(self.check("Native resolution 3840 x 2160"))

    def test_other_fields_untouched(self):   # "up to 165Hz" is a real refresh rate
        self.assertIsNone(CATEGORY.rules.quote_check("refresh_rate", "165", "up to 165Hz"))



class ScreenSizeFixes(unittest.TestCase):   # 4b, VR 2026-12-15
    def test_dash_in(self):
        self.assertEqual(n.normalize("screen_size", "23.8-in"), 23.8)
        self.assertEqual(n.normalize("screen_size", "23.8 in"), 23.8)

    def test_chinese_inch_units(self):
        self.assertEqual(n.normalize("screen_size", "19 吋 / 48.1 公分"), 19.0)
        self.assertEqual(n.normalize("screen_size", "25 英寸 （63.4 厘米）"), 25.0)

    def test_plausible_range(self):
        check = CATEGORY.rules.value_check
        self.assertEqual(check("screen_size", "102", "102 inch", 102.0, "")[0], "rejected")
        self.assertEqual(check("screen_size", "8", "8 inch", 8.0, "")[0], "rejected")
        self.assertIsNone(check("screen_size", "65", "65 inch", 65.0, ""))

    def test_inside_a_word_is_not_inches(self):   # "in" must stand alone
        self.assertIsNone(n.normalize("screen_size", "27 index"))


class ColorDepth(unittest.TestCase):   # fix 5: already rejected, kept that way
    def test_color_depth_is_not_a_color(self):
        self.assertEqual(CATEGORY.rules.quote_check("color", "16.7M", "Colors: 16.7M")[0], "rejected")
        self.assertEqual(CATEGORY.rules.quote_check("color", "1.07 billion", "1.07 billion colors")[0], "rejected")


if __name__ == "__main__":
    unittest.main()
