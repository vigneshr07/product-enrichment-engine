"""Page checks for the Phase 4b page finder (enrichment/page_checks.py)."""

import unittest

from enrichment.page_checks import (COPY_THRESHOLD, MIN_SPECS, icecat_copy_score,
                                    spec_count)

ICECAT = {"data": {"FeaturesGroups": [{"Features": [
    {"Feature": {"Name": {"Value": "Display diagonal"}}, "PresentationValue": '54.6 cm (21.5")'},
    {"Feature": {"Name": {"Value": "Display resolution"}}, "PresentationValue": "1920 x 1080 pixels"},
    {"Feature": {"Name": {"Value": "Response time"}}, "PresentationValue": "5 ms"},
    {"Feature": {"Name": {"Value": "Native aspect ratio"}}, "PresentationValue": "16:9"},
    {"Feature": {"Name": {"Value": "Built-in speaker(s)"}}, "PresentationValue": "Yes"},
]}]}}

class PageChecksTest(unittest.TestCase):
    def test_spec_page_counts_values_with_units(self):
        text = "Size 27 inch, 144 Hz, 1 ms, 350 cd/m², 1920 x 1080, weight 4.5 kg, 65 W"
        self.assertGreaterEqual(spec_count(text), MIN_SPECS)

    def test_javascript_shell_counts_almost_nothing(self):
        shell = '<div data-v="1.0" class="x2"> Loading... version="2.0" 300" width</div>'
        self.assertLess(spec_count(shell), MIN_SPECS)

    def test_same_value_twice_counts_once(self):
        self.assertEqual(spec_count("144 Hz and 144Hz and 144 hz"), 1)

    def test_icecat_table_on_a_page_is_a_copy(self):
        page = ('Buy now. Display diagonal: 54.6 cm (21.5") Display resolution 1920 x 1080 pixels '
                "Response time 5 ms")
        self.assertGreaterEqual(icecat_copy_score(page, ICECAT), COPY_THRESHOLD)

    def test_manufacturer_wording_is_not_a_copy(self):
        page = 'Screen size 21.5" (54.6 cm). Resolution: Full HD 1920 x 1080. Response 5ms GtG.'
        self.assertLess(icecat_copy_score(page, ICECAT), COPY_THRESHOLD)

    def test_yes_no_rows_are_ignored(self):
        # "Built-in speaker(s): Yes" says nothing about copying; only 4 rows count
        page = "Display diagonal 54.6 cm (21.5\")"
        self.assertEqual(icecat_copy_score(page, ICECAT), 0.25)
