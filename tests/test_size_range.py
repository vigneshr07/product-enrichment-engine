"""D154 (VR, 2026-12-28): a width, height or depth given as a range is its top value."""

import unittest
from unittest.mock import patch

from enrichment import fixes
from enrichment import normalize as n

INCH = r'''(\d+(?:\.\d+)?)\s*-?\s*(?:inches\b|inch\b|in\b\.?|")'''
UNITS = [{"pattern": r"(\d+(?:\.\d+)?)\s*-?\s*(?:cm\b)", "multiply": 1},
         {"pattern": r"(\d+(?:\.\d+)?)\s*-?\s*(?:mm\b)", "multiply": 0.1},
         {"pattern": INCH, "multiply": 2.54}]


def spec(name):
    return {"name": name, "type": "number", "decimals": 1, "units": UNITS}


class SizeRange(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(fixes, "ON", {"size_range"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_range_gives_its_top_value(self):
        self.assertEqual(n.number(spec("depth"), 'Depth: 27.5"–28.3"'), 71.9)   # the Aeron's brand page
        self.assertEqual(n.number(spec("depth"), "27.5 to 28.3 inches"), 71.9)
        self.assertEqual(n.number(spec("depth"), "55.3 cm - 62.9 cm"), 62.9)
        self.assertEqual(n.number(spec("width"), "553–629 mm"), 62.9)
        self.assertEqual(n.number(spec("width"), "Width: 60 - 65 cm"), 65.0)

    def test_the_top_value_wins_whichever_end_is_written_first(self):
        self.assertEqual(n.number(spec("depth"), "65 cm to 60 cm"), 65.0)

    def test_one_size_written_in_two_units_is_not_a_range(self):
        self.assertEqual(n.number(spec("width"), "71.9 cm - 28.3 in"), 71.9)
        self.assertEqual(n.number(spec("width"), '60 cm - 23.6"'), 60.0)
        self.assertEqual(n.number(spec("width"), "719 mm - 28.3 inches"), 71.9)

    def test_a_model_number_or_a_year_before_a_size_is_not_a_range(self):
        self.assertEqual(n.number(spec("width"), "Model 4521-60 in"), 152.4)
        self.assertEqual(n.number(spec("depth"), "EKET 2023 - 35 cm"), 35.0)
        self.assertEqual(n.number(spec("depth"), "B66-40 cm"), 40.0)

    def test_the_rule_holds_with_every_other_fix_switched_on(self):
        with patch.object(fixes, "ON", fixes.ALL - fixes.TEST_ONLY):
            self.assertEqual(n.number(spec("depth"), 'Depth: 27.5"–28.3"'), 71.9)
            self.assertEqual(n.number(spec("width"), "71.9 cm - 28.3 in"), 71.9)

    def test_a_single_size_is_read_as_before(self):
        self.assertEqual(n.number(spec("depth"), "Depth: 40 cm"), 40.0)
        self.assertEqual(n.number(spec("width"), '28 inches'), 71.1)

    def test_a_field_that_is_not_a_size_is_left_alone(self):
        weight = {"name": "weight", "type": "number", "decimals": 1,
                  "units": [{"pattern": r"(\d+(?:\.\d+)?)\s*kg\b", "multiply": 1}]}
        self.assertEqual(n.number(weight, "18 kg to 20 kg"), 18.0)

    def test_switched_off_the_first_number_is_taken_as_before(self):
        with patch.object(fixes, "ON", set()):
            self.assertEqual(n.number(spec("depth"), 'Depth: 27.5"–28.3"'), 69.8)


if __name__ == "__main__":
    unittest.main()
