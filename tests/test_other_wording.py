"""D121: right values written in another language or in unusual words pass our checks; near misses still don't.

The category here is monitors (the default); the yes/no rule uses a made-up field.
"""

import unittest
from unittest.mock import patch

from enrichment import agent, checks, fixes, steps
from enrichment.categories.monitors import rules
from enrichment.category import CATEGORY
from enrichment.extract import process_row
from tests.test_extract import RUN_INFO, answer, fake

NEW = {"unit_words", "other_languages", "port_words", "none_is_no", "size_in_quote"}


def read(page, ports=(), **facts):
    row = {"product_id": "x", "brand": "Dell", "model_number": "", "page": page}
    result = answer(ports=[{"type": t, "count": n, "quote": q} for t, n, q in ports], **facts)
    return process_row(row, fake(result), RUN_INFO)


class On(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(fixes, "ON", NEW)
        patcher.start()
        self.addCleanup(patcher.stop)


class WithoutStand(On):
    def test_other_languages(self):
        for quote in ["Set-Abmessungen ohne Standfuß (B x H x T) 629.8x371.6x76.8 mm",
                      "Dimensioni unità senza base (LxAxP) 965.5 x 559.8 x 25.7 mm",
                      "Dimensions sans le pied 611 x 364 x 50 mm", "Dimensiones sin la base 611 x 364 x 50 mm",
                      "Afmetingen zonder voet 611 x 364 x 50 mm", "本体寸法(スタンドなし) 611 x 364 x 50 mm"]:
            self.assertTrue(rules.says_without_stand(quote), quote)

    def test_with_stand_both_or_neither_is_still_unclear(self):
        for quote in ["Abmessungen mit Standfuß 629.8x571.6x216 mm", "Dimensioni con base 965 x 620 x 200 mm",
                      "mit Standfuß 629 x 571 x 216, ohne Standfuß 629 x 371 x 76 mm", "Abmessungen 629 x 371 x 76 mm",
                      "ohne Verpackung 629 x 371 x 76 mm", "本体寸法(スタンド含む) 611 x 464 x 200 mm"]:
            self.assertFalse(rules.says_without_stand(quote), quote)

    def test_off_means_english_only(self):
        with patch.object(fixes, "ON", set()):
            self.assertFalse(rules.says_without_stand("ohne Standfuß 629.8x371.6x76.8 mm"))

    def test_size_quoted_but_value_left_empty(self):
        quote = "Dimensioni unità senza base (LxAxP) 965.5 x 559.8 x 25.7 mm"
        out = read(quote, dimensions=(quote, ""))
        self.assertEqual(out["dimensions_value"], "96.5 x 56.0 x 2.6")
        self.assertIn("read by size in the quote (note)", out["dimensions_reason"])   # so medium at most
        quote = "Dimensioni con base 965.5 x 620.8 x 225.7 mm"
        self.assertEqual(read(quote, dimensions=(quote, ""))["dimensions_value"], "")


class Colors(On):
    def test_other_languages(self):
        for value, quote, want in [("schwarz", "Gehäusefarbe: schwarz", "black"), ("nero", "Colore: nero", "black"),
                                   ("black", "mit der schwarzen Rückseite", "black"), ("blanche", "Couleur blanche", "white")]:
            self.assertEqual(read(quote, color=(quote, value))["color_value"], want, quote)

    def test_two_colors_are_still_not_guessed(self):
        for value, quote in [("schwarz", "Farbe: schwarz/rot"), ("schwarz", "Farbe: schwarz oder weiß"),
                             ("glossy", "Superb glossy finish")]:
            self.assertEqual(read(quote, color=(quote, value))["color_value"], "", quote)


class Ports(On):
    def test_missing_spaces_and_japanese(self):
        self.assertTrue(rules.port_from_quote("DP", 2, "2DP"))
        self.assertTrue(rules.port_from_quote("HDMI", 2, "2HDMI"))
        self.assertTrue(rules.port_from_quote("USB-A", 2, "USB3.0ダウンストリーム×2を装備"))
        self.assertTrue(rules.port_from_quote("Audio", 1, "1x Kopfhörer\xadanschluss"))

    def test_no_number_is_still_no_count(self):   # D26: looser counting was tried and rejected
        for kind, quote in [("HDMI", "Signal Input Connectors • HDMI"), ("DP", "入力端子 Display Port ●"),
                            ("Audio", "Earphone Jack : Yes"), ("HDMI", "HDMI 2.0"), ("DP", "DP1.4")]:
            self.assertFalse(rules.port_from_quote(kind, 1, quote), quote)
        self.assertFalse(rules.port_from_quote("USB-A", 2, "USB3.0アップストリーム×2"))

    def test_the_quote_decides_the_type(self):
        out = read("D-Sub 1 EA", ports=[("DVI", 1, "D-Sub 1 EA")])
        self.assertEqual(out["ports_value"], "VGA:1")
        self.assertIn("read by", out["ports_reason"])

    def test_not_when_listed_twice_unclear_or_upstream(self):
        out = read("D-Sub 1 EA. HDMI and VGA 1", ports=[("DVI", 1, "D-Sub 1 EA"), ("VGA", 1, "D-Sub 1 EA")])
        self.assertEqual(out["ports_value"], "VGA:1")
        self.assertEqual(rules.port_kind("DVI", "HDMI and VGA 1"), "DVI")
        self.assertEqual(rules.port_kind("USB-C up", "1 x USB 3.0 (upstream)"), "USB-C up")
        self.assertEqual(rules.port_kind("Audio", "Bluetooth Sì(5.2)"), "Audio")


class ScreenSize(On):
    def test_reader_adds_the_inch_mark(self):
        page = "Screen Size (Class) 43\nThe 43 inch smart monitor"
        self.assertEqual(read(page, screen_size=("Screen Size (Class) 43", '43"'))["screen_size_value"], "43.0")

    def test_not_when_the_page_says_cm(self):
        page = "Screen Size (Class) 43\nScreen size 43 cm. A 17 inch monitor"
        self.assertEqual(read(page, screen_size=("Screen Size (Class) 43", '43"'))["screen_size_value"], "")


class PlainNone(On):
    def value(self, value, quote):
        field = {"name": "noise_cancelling", "type": "choice", "pick": "first_in_list",
                 "values": [{"value": "no", "pattern": r"\bno\b"}, {"value": "yes", "pattern": r"\b(?:yes|noise cancell?ing)\b"}]}
        with patch.dict(CATEGORY.fields, {"noise_cancelling": field}):
            return checks.value_from_quote("noise_cancelling", value, quote)

    def test_none_after_the_label(self):
        self.assertEqual(self.value("None", "Noise control None"), "no")
        self.assertEqual(self.value("None", "Noise control: none"), "no")

    def test_none_about_something_else_or_unknown(self):
        for value, quote in [("None", "Water resistance None"), ("N/A", "Noise control N/A"), ("None", "None"),
                             ("None", "Noise control None of the rivals match it")]:
            self.assertIsNone(self.value(value, quote), quote)


class RefusingSites(unittest.TestCase):
    def product(self, refuses, look=None):
        row = {"product_id": "x", "name": "Dell U2717D", "brand": "Dell", "model_number": "U2717D"}
        nothing = process_row({**row, "description": ""}, fake(answer()), RUN_INFO)
        product = agent.Product(row, nothing, None, look, None, refuses)
        listed = product.add_results([{"url": f"https://{s}/u2717d", "title": f"Dell U2717D {s}"}
                                      for s in ("a.com", "b.com", "a.com/2", "c.com")])
        return product, listed

    def test_known_refusers_are_not_listed(self):
        product, listed = self.product(lambda url: "a.com" in url)
        self.assertNotIn("a.com", listed)
        self.assertEqual((len(product.results), len(product.hidden)), (2, 2))

    def test_a_site_that_refuses_now_closes_its_other_results(self):
        refused = set()

        def look(candidate):
            refused.add("a.com")
            return {**candidate, "result": "no content (403)"}

        product, _ = self.product(lambda url: any(s in url for s in refused), look)
        first = next(n for n, c in enumerate(product.results, 1) if "a.com" in c["url"])
        said = product.open_page(first)
        self.assertIn("Closed too, same site", said)
        self.assertEqual((len(product.opened), product.pages_used), (2, 1))


if __name__ == "__main__":
    unittest.main()
