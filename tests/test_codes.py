"""Product codes and web addresses (enrichment/codes.py). No network.

The address tests moved here from the old sitemap tests (cleanup 2026-12-15)."""

import unittest

from enrichment.codes import code_in_url, codes_for


class CodeInUrlTest(unittest.TestCase):
    def test_part_code_with_dots(self):
        self.assertTrue(code_in_url("UM.QV7EE.A11", "https://www.acer.com/gb-en/monitors/pdp/UM.QV7EE.A11"))

    def test_model_name_in_path(self):
        self.assertTrue(code_in_url("VA279HAE", "https://www.asus.com/monitors/eye-care/va279hae/"))

    def test_sibling_suffix_is_not_a_match(self):
        # VA279HAE must not match VA279HAEL, and S2721D must not match S2721DS
        self.assertFalse(code_in_url("VA279HAE", "https://www.asus.com/monitors/va279hael/"))
        self.assertFalse(code_in_url("S2721D", "https://www.dell.com/en-us/shop/s2721ds/apd"))


class CodesForTest(unittest.TestCase):
    def test_title_model_name_and_part_code(self):
        row = {"name": "ASUS VA279HAE 27 inch monitor", "model_number": "90LM0790-B01"}
        self.assertEqual(codes_for(row), ["VA279HAE", "90LM0790-B01"])

    def test_short_part_code_left_out(self):
        row = {"name": "ASUS VA279HAE", "model_number": "B01"}
        self.assertEqual(codes_for(row), ["VA279HAE"])
