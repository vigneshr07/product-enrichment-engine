"""Phase 6b, batch 2: our own product is no longer turned away by the match step.

Each case is a page the fresh 45 run downloaded and rejected (docs/phase6-results.md, section 11).
"""

import unittest
from unittest.mock import patch

from enrichment import fixes, matching as mt
from enrichment import steps

TEE = {"product_id": "t", "name": "Under Armour Tech 2.0 Short-Sleeve T-Shirt, Graphite", "brand": "Under Armour",
       "model_number": "", "description": ""}
MONITOR = {"product_id": "m", "name": "ViewSonic VP2768a 27-inch QHD ColorPro IPS Monitor", "brand": "ViewSonic",
           "model_number": "VP2768a", "description": ""}
TURKISH = "VP2768a 27\" QHD Kalibre Edilebilen Pantone onaylı %100 sRGB USB Tip-C Fotoğraf Monitörü"
SHEET = "https://www.viewsonic.com/tr/products/sheet/VP2768A"


def score(row, name, url, text=""):
    return mt.score(row, name, f"{name}. {text}", url)


class JoinedWords(unittest.TestCase):
    NAME = "Men's Under Armour UA Tech 2.0 Short Sleeve Tee"
    URL = "https://www.zappos.com/p/mens-under-armour-ua-tech-2-0-short-sleeve-tee/product/1"

    def test_switch_off_short_sleeve_is_not_short_sleeve_with_a_hyphen(self):
        with patch.object(fixes, "ON", set()):
            self.assertIn("shortsleeve", score(TEE, self.NAME, self.URL)["why"])

    def test_switch_on_the_two_words_count_as_ours(self):
        with patch.object(fixes, "ON", set()):
            before = score(TEE, self.NAME, self.URL)
        with patch.object(fixes, "ON", {"joined_words"}):
            after = score(TEE, self.NAME, self.URL)
        self.assertNotIn("shortsleeve", after["why"].split("precision")[0])
        self.assertGreater(after["recall"], before["recall"])
        self.assertGreater(after["precision"], before["precision"])

    @patch.object(fixes, "ON", {"joined_words"})
    def test_another_garment_still_misses_its_words(self):
        other = score(TEE, "Under Armour Tech 2.0 Long Sleeve Hoodie", "https://shop.example/ua-hoodie")
        self.assertIn("shortsleeve", other["why"])


class CodeInName(unittest.TestCase):
    def test_switch_off_a_title_in_another_language_scores_low(self):
        with patch.object(fixes, "ON", set()):
            self.assertLess(score(MONITOR, TURKISH, SHEET)["score"], steps.PASS)

    @patch.object(fixes, "ON", {"code_in_name"})
    def test_our_model_number_in_the_name_makes_it_ours(self):
        s = score(MONITOR, TURKISH, SHEET)
        self.assertGreaterEqual(s["score"], steps.PASS)
        self.assertLess(s["score"], steps.STRONG)    # accepted, not "strong": it must not end the search early
        self.assertIn("our code vp2768a in the page's name", s["why"])
        self.assertLess(s["recall"], steps.STRONG)   # the halves stay as measured: values are capped at medium

    @patch.object(fixes, "ON", {"code_in_name"})
    def test_another_model_gains_nothing(self):
        other = score(MONITOR, "ViewSonic VP2468 24\" Kalibre Edilebilen Monitör", "https://www.viewsonic.com/tr/products/sheet/VP2468")
        self.assertLess(other["score"], steps.PASS)

    @patch.object(fixes, "ON", {"code_in_name"})
    def test_the_code_in_the_address_alone_is_not_enough(self):
        row = {"product_id": "b", "name": "Safco Steel 6-Shelf Open Library Bookcase (Model 5212BL), Black",
               "brand": "Safco", "model_number": "5212BL", "description": ""}
        cart = score(row, "Safco Onyx Double Mesh Mobile File Cart - 2 Shelf - 2 Drawer",
                     "https://www.grandandtoy.com/en/product/5212BL_Safco_Onyx_Double_Mesh_Mobile_File_Cart")
        self.assertLess(cart["score"], steps.PASS)

    @patch.object(fixes, "ON", {"code_in_name"})
    def test_without_the_brand_the_code_alone_is_not_enough(self):
        nobody = mt.score(MONITOR, "VP2768a", "VP2768a", "https://shop.example/item/vp2768a")
        self.assertEqual(nobody["score"], 0.0)

    @patch.object(fixes, "ON", {"code_in_name"})
    def test_a_short_code_is_left_to_the_normal_score(self):
        row = dict(MONITOR, name="HP Series 7 Pro 34-inch Monitor (734pm)", brand="HP", model_number="734pm")
        s = score(row, "HP 734pm Монитор", "https://shop.example/hp-734pm")
        self.assertNotIn("in the page's name", s["why"])


class DeepCollection(unittest.TestCase):
    LIST = "https://www.ercol.com/en-gb/collections/shalstone"
    PRODUCT = "https://www.ercol.com/en-gb/collections/shalstone/shalstone-shelving-unit"
    DESK = "https://www.ercol.com/en-gb/collections/shalstone/shalstone-desk"
    OURS = ["shalstone", "shelving", "unit"]

    def test_switch_off_both_are_lists(self):
        with patch.object(fixes, "ON", set()):
            self.assertTrue(mt.not_one_product("Shalstone Shelving Unit", self.PRODUCT, self.OURS))
            self.assertTrue(mt.not_one_product("Shalstone", self.LIST, self.OURS))

    @patch.object(fixes, "ON", {"deep_collection"})
    def test_a_page_under_the_list_that_names_our_product_is_a_product_page(self):
        self.assertEqual(mt.not_one_product("Shalstone Shelving Unit", self.PRODUCT, self.OURS), "")

    @patch.object(fixes, "ON", {"deep_collection"})
    def test_the_list_itself_and_a_sister_product_stay_out(self):
        self.assertTrue(mt.not_one_product("Shalstone", self.LIST, self.OURS))
        self.assertTrue(mt.not_one_product("Shalstone Desk", self.DESK, self.OURS))   # the desk gave 3 wrong values
        self.assertTrue(mt.not_one_product("Bookcases", "https://shop.example/category/furniture/bookcases", self.OURS))


class TitleToReader(unittest.TestCase):
    """The page reader is shown the seller's title; a quote still has to come from the page."""
    ROW = {"product_id": "c", "name": "Herman Miller Aeron Chair (Size B), Graphite", "brand": "Herman Miller",
           "model_number": "", "description": ""}
    PAGE = {"text": "Aeron Chair. Size A width 25.7 in. Size B width 27 in. Size C width 28.3 in."}

    def prompt_for(self):
        seen = []

        def ask(prompt):
            seen.append(prompt)
            raise steps.process_row.__globals__["LLMError"]("stop here")

        steps.read_values(self.ROW, self.PAGE, ask, {"run_id": "t", "model": "m", "prompt_version": "v"})
        return seen[0]

    def test_switch_off_the_reader_is_not_told_which_product(self):
        with patch.object(fixes, "ON", set()):
            self.assertNotIn("Size B", self.prompt_for().split("Manufacturer page:")[0])

    @patch.object(fixes, "ON", {"title_to_reader"})
    def test_switch_on_the_title_is_in_the_prompt_before_the_page(self):
        self.assertIn("Title: Herman Miller Aeron Chair (Size B), Graphite", self.prompt_for().split("Manufacturer page:")[0])

    @patch.object(fixes, "ON", {"title_to_reader"})
    def test_a_quote_from_the_title_is_not_accepted_as_evidence(self):
        from enrichment.checks import find_source
        page_row = {"brand": "Herman Miller", "model_number": "", "page": self.PAGE["text"], "wanted": self.ROW["name"]}
        self.assertIsNone(find_source("Size B), Graphite", page_row))
        self.assertEqual(find_source("Size B width 27 in", page_row), "page")


if __name__ == "__main__":
    unittest.main()
