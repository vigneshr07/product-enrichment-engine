"""D122: silence means no, sister products are not ours, a VGA or headphone port needs no number. Near misses included."""

import unittest
from unittest.mock import patch

from enrichment import category, fingerprint, fixes, steps
from enrichment.categories.monitors import rules
from enrichment.category import CATEGORY
from enrichment.extract import process_row
from tests.test_extract import RUN_INFO, answer, fake
from tests.test_fingerprint import check

YES_NO = {"name": "noise_cancelling", "type": "choice", "pick": "first_in_list", "values": [
    {"value": "no", "pattern": r"\b(?:no|no[\s-]*noise)\b"},
    {"value": "yes", "pattern": r"\b(?:yes|noise[\s-]*cancell?ing|anc)\b"}]}
SPECS = ("Refresh rate 60 Hz. Screen 27 inch. Resolution 2560 x 1440. IPS panel. This is the sound of the studio, made "
         "for you and for your music with the best of parts. ")


class On(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(fixes, "ON", {"silent_no", "other_version", "always_one", "port_words", "other_languages"})
        patcher.start()
        self.addCleanup(patcher.stop)


class SilentNo(On):
    def value(self, text):
        out = {"noise_cancelling_value": ""}
        with patch.dict(CATEGORY.fields, {"noise_cancelling": YES_NO}):
            steps.say_no(out, SPECS + text)
        return out["noise_cancelling_value"]

    def test_stray_yes_and_no_do_not_block_it(self):
        self.assertEqual(self.value("Cable detachable: Yes. Was this review helpful? Yes No"), "no")
        self.assertEqual(self.value("Passive isolation from ambient noise."), "no")

    def test_any_mention_blocks_it(self):
        for text in ("Active noise cancelling.", "It cancels noise well.", "Hybrid ANC.", "Noise-cancelled calls"):
            self.assertEqual(self.value(text), "", text)

    def test_a_page_we_cannot_read_blocks_it(self):
        out = {"noise_cancelling_value": ""}
        with patch.dict(CATEGORY.fields, {"noise_cancelling": YES_NO}):
            steps.say_no(out, "60 Hz, 27 inch, 2560 x 1440, IPS. Kopfhörer mit aktiver Geräuschunterdrückung und Mikrofon")
        self.assertEqual(out["noise_cancelling_value"], "")


class Sisters(On):
    OURS = ("Gildan Men's Heavy Cotton Short Sleeve T-Shirt, Style G5000, Navy",)

    def page(self, name):
        return check(*self.OURS, name, "Gildan", "5000", text=name + " Gildan. See also G5000, G5000B, G5000L")

    def test_sister_products_that_list_our_number(self):
        for name in ("G5000B | Heavy Cotton Youth T-shirt", "G5000L | Heavy Cotton Women's T-shirt",
                     "G5400 | Heavy Cotton Adult Long Sleeve T-shirt"):
            ok, why = self.page(name)
            self.assertFalse(ok, name)
            self.assertIn("another version", why)

    def test_our_own_pages(self):
        for name in ("G5000 | Heavy Cotton Adult T-shirt", "Gildan 5000 Unisex Heavy Cotton T-Shirt", "Gildan Heavy Cotton Tee"):
            self.assertEqual(self.page(name), (True, "id on the page"), name)

    def test_a_shop_that_mislabels_our_number(self):
        style = {"name": "wearing_style", "type": "choice", "pick": "first_in_list", "values": [
            {"value": "over-ear", "pattern": "over[ -]?ear"}, {"value": "on-ear", "pattern": r"\bon[ -]ear"}]}
        with patch.dict(CATEGORY.fields, {"wearing_style": style}):
            self.assertTrue(check("Sony WH-CH520 On-Ear Headphones", "Sony Overear Headphone WH-CH520", "Sony", "WH-CH520")[0])
            self.assertFalse(check("Acme Alto On-Ear Headphones", "Acme Alto Over-Ear Headphones", "Acme")[0])


class AlwaysOne(On):
    def test_named_is_enough(self):
        for kind, quote in [("VGA", "Signal Input: VGA (Analog ), HDMI"), ("Audio", "Earphone Jack : Yes"),
                            ("Audio", "Kopfhörer\xadanschluss"), ("Audio", "3.5 mm headphone jack"), ("VGA", "15-pin D-Sub")]:
            self.assertTrue(rules.port_from_quote(kind, 1, quote), quote)

    def test_not_these(self):
        for kind, quote in [("HDMI", "HDMI and VGA"), ("DP", "DisplayPort"), ("Audio", "Audio Speaker : Yes(2Wx2)"),
                            ("Audio", "Headphone out: No"), ("VGA", "VGA cable included"), ("VGA", "2 x VGA"),
                            ("Audio", "Audio In No")]:
            self.assertFalse(rules.port_from_quote(kind, 1, quote), quote)
        self.assertFalse(rules.port_from_quote("VGA", 2, "VGA"))

    def test_a_type_without_a_count_becomes_one(self):
        page = "Input: VGA (Analog), HDMI"
        row = {"product_id": "x", "brand": "Dell", "model_number": "", "page": page}
        out = process_row(row, fake(answer(ports=[{"type": "VGA", "count": None, "quote": page}])), RUN_INFO)
        self.assertEqual((out["ports_value"], out["ports_status"]), ("VGA:1", "found"))
        self.assertIn("read by", out["ports_reason"])


if __name__ == "__main__":
    unittest.main()
