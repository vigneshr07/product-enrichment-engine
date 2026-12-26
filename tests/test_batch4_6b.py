"""Phase 6b, batch 4: right values our own code threw away (docs/phase6-results.md, section 9)."""

import unittest
from unittest.mock import patch

from enrichment import checks, confidence, fixes
from enrichment.normalize import normalize

ON = {"more_wording"}


class MoreWording(unittest.TestCase):
    """The category under test is monitors: resolution and dimensions are checked here; the number
    wordings are checked on the shared helper, since monitors have no shelves or battery field."""

    def test_switch_off_by_is_not_x(self):
        with patch.object(fixes, "ON", set()):
            self.assertIsNone(checks.value_from_quote("resolution", "5120 x 2880", "5120-by-2880 resolution at 218 pixels per inch"))

    @patch.object(fixes, "ON", ON)
    def test_a_resolution_written_with_by(self):
        self.assertEqual(checks.value_from_quote("resolution", "5120 x 2880", "5120-by-2880 resolution at 218 pixels per inch"),
                         "5120x2880")

    @patch.object(fixes, "ON", ON)
    def test_three_labelled_lengths_next_to_a_weight(self):
        quote = "Without stand - width: 61.144 cm - depth: 5.433 cm - height: 35.301 cm - weight: 4.48 kg"
        self.assertEqual(normalize("dimensions", quote), (61.1, 35.3, 5.4))

    @patch.object(fixes, "ON", ON)
    def test_four_lengths_are_still_refused(self):
        self.assertIsNone(normalize("dimensions", "61.1 cm x 35.3 cm x 5.4 cm, stand 18.5 cm"))

    @patch.object(fixes, "ON", ON)
    def test_number_wordings(self):
        from enrichment.normalize import _clean
        self.assertEqual(_clean("number", "80+ hours of wireless playtime"), "80 hours of wireless playtime")
        self.assertEqual(_clean("number", "长达 100 小时"), "长达 100 hours")
        self.assertEqual(_clean("number", "Five spacious shelves offering plenty of storage"), "5 shelves offering plenty of storage")
        self.assertEqual(_clean("number", "one of our five designers"), "one of our five designers")   # nothing counted

    def test_switch_off_number_wordings_are_left_alone(self):
        from enrichment.normalize import _clean
        with patch.object(fixes, "ON", set()):
            self.assertEqual(_clean("number", "80+ hours"), "80+ hours")


class TitleSize(unittest.TestCase):
    def row(self, quote):
        return {"width_value": "193.0", "width_source": "name", "width_evidence": quote, "width_status": "found",
                "width_reason": "", "width_conflict": ""}

    def test_switch_off_a_title_size_is_medium(self):
        with patch.object(fixes, "ON", set()), patch.object(confidence.CATEGORY, "type_of", lambda f: "number"):
            self.assertEqual(confidence.level("width", self.row('76" bookcase'), False), "medium")

    def test_a_size_that_names_no_side_is_low_one_that_does_is_not(self):
        with patch.object(fixes, "ON", {"title_size"}), patch.object(confidence.CATEGORY, "type_of", lambda f: "number"):
            self.assertEqual(confidence.level("width", self.row('76" bookcase'), False), "low")
            self.assertEqual(confidence.level("width", self.row('30" wide bookcase'), False), "medium")
            self.assertEqual(confidence.level("width", self.row("77x147 cm"), False), "medium")


class PlainQuotes(unittest.TestCase):
    def test_a_backslash_before_an_inch_mark_is_dropped_everywhere(self):
        from enrichment.extract import _plain_quotes
        answer = {"width": {"quote": '31.38\\"W', "value": '31.38\\"W'}, "ports": [{"quote": 'a 27\\" panel', "count": 1}]}
        self.assertEqual(_plain_quotes(answer), {"width": {"quote": '31.38"W', "value": '31.38"W'},
                                                 "ports": [{"quote": 'a 27" panel', "count": 1}]})


if __name__ == "__main__":
    unittest.main()
