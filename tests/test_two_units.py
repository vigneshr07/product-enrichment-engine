"""VR's review of run D: a weight written in two units, and the "skinny" fit."""

import unittest
from unittest.mock import patch

from enrichment import fixes
from enrichment import normalize as n

KG = {"name": "weight", "type": "number", "decimals": 1,
      "units": [{"pattern": r"(\d+(?:\.\d+)?)\s*-?\s*(?:kg\b|kilograms?\b)", "multiply": 1},
                {"pattern": r"(\d+(?:\.\d+)?)\s*-?\s*(?:lbs?\b|pounds?\b)", "multiply": 0.4536}]}
GRAMS = {"name": "weight", "type": "number", "decimals": 0,
         "units": [{"pattern": r"(\d+(?:\.\d+)?)\s*-?\s*(?:kg\b)", "multiply": 1000},
                   {"pattern": r"(\d+(?:\.\d+)?)\s*-?\s*(?:grams?\b|gms?\b|g\b)", "multiply": 1}]}


def weight(spec, text):
    return n.number(spec, n._clean("number", text))


class TwoUnits(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(fixes, "ON", {"two_units"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_kilograms_and_grams_are_one_weight(self):
        self.assertEqual(weight(KG, "Item Weight 27 kg 200 g"), 27.2)
        self.assertEqual(weight(KG, "27 kilograms and 50 grams"), 27.1)   # 27.05, one decimal
        self.assertEqual(weight(GRAMS, "1 kg 200 g"), 1200)

    def test_pounds_and_ounces_are_one_weight(self):
        self.assertEqual(weight(KG, "5 lb 4 oz"), 2.4)   # 5.25 lb

    def test_one_weight_written_in_two_systems_is_left_alone(self):
        self.assertEqual(weight(KG, "27 kg 59.5 lb"), 27.0)
        self.assertEqual(weight(KG, "27 kg (59 lb 8 oz)"), 27.0)

    def test_a_plain_weight_is_read_as_before(self):
        self.assertEqual(weight(KG, "27 kg"), 27.0)
        self.assertEqual(weight(GRAMS, "254 g"), 254)

    def test_switched_off_the_second_unit_is_dropped_as_before(self):
        with patch.object(fixes, "ON", set()):
            self.assertEqual(weight(KG, "27 kg 200 g"), 27.0)


if __name__ == "__main__":
    unittest.main()
