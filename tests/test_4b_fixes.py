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


if __name__ == "__main__":
    unittest.main()
