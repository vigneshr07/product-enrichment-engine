"""D113: the title's checklist. Every case below is a real page or title from the old 40, shortened."""

import json
import unittest
from unittest.mock import patch

from enrichment import category, fingerprint
from enrichment import matching as mt


def check(title, name, brand, model="", text="", url="https://shop.example/x", raw="", gtin="", other=""):
    row = {"product_id": "p", "name": title, "brand": brand, "model_number": model, "gtin": gtin, "description": ""}
    return fingerprint.check(row, name, text or name, url, raw, other)


class Ids(unittest.TestCase):
    def test_a_model_number_on_the_page_settles_it(self):
        self.assertTrue(check("Sony WH-CH520 Wireless Headphones, Blue", "Sony WH-CH520 Blue", "Sony", "WH-CH520")[0])

    def test_a_short_given_number_counts(self):
        self.assertEqual(check("Carhartt Men's K87 Pocket T-Shirt", "Carhartt Pocket T-shirt - K87 - Black", "Carhartt",
                               "K87"), (True, "id on the page"))

    def test_a_number_with_a_space(self):
        for name in ("HP Z23n G2 Display", "HP Z23nG2 Display"):
            self.assertTrue(check("HP Z23n G2", name, "HP", "1JS06AT#ABB")[0], name)

    def test_our_number_only_in_the_web_address_is_a_dead_page(self):
        self.assertFalse(check("Sony WH-CH520 Wireless Headphones", "Wireless Headphones | The Good Guys", "Sony", "WH-CH520",
                               text="Sony Bose JBL", url="https://thegoodguys.example/whch520b")[0])

    def test_our_number_missing_or_a_near_copy_of_it(self):
        self.assertFalse(check("Dell U2717D monitor", "Dell UltraSharp monitor", "Dell", "U2717D")[0])
        self.assertFalse(check("Dell U2717D monitor", "Dell U2717D U2718D", "Dell", "U2717D", other="u2718d")[0])

    def test_barcodes(self):
        title, raw = "Acme Alto Lamp", json.dumps({"gtin13": "0027242923232"})
        self.assertEqual(check(title, "Acme lamp", "Acme", raw=raw, gtin="27242923232"), (True, "same barcode"))
        self.assertEqual(check(title, "Acme Alto Lamp", "Acme", raw=raw, gtin="4010118474743"), (False, "another barcode"))
        self.assertTrue(check(title, "Acme Alto Lamp", "Acme", raw=raw)[0])   # the seller gave none


class Names(unittest.TestCase):
    def test_other_wording_is_fine(self):
        self.assertTrue(check("beyerdynamic DT 770 PRO 80 Ohm Closed Studio Headphones, Wired",
                              "Beyerdynamic DT 770 PRO-80 Closed Studio Headphones, 80 ohms", "beyerdynamic")[0])

    def test_a_missing_product_word(self):
        ok, why = check("Nike Sportswear Club T-Shirt, Black", "Nike Sportswear T-Shirt", "Nike")
        self.assertFalse(ok)
        self.assertIn("club", why)

    def test_a_lone_letter_is_a_product_word(self):
        self.assertFalse(check("Uniqlo U Crew Neck T-Shirt, White", "Crew Neck T-Shirt | UNIQLO US", "Uniqlo",
                               text="Ships in the U.S. only")[0])
        self.assertTrue(check("Uniqlo U Crew Neck T-Shirt, White", "Uniqlo U Crew Neck T-Shirt", "Uniqlo")[0])

    def test_another_color_is_still_our_product(self):
        self.assertTrue(check("Levi's Original Housemark T-Shirt, White", "Levi's Original Housemark Tee T-Shirt, Navy", "Levi's")[0])

    def test_another_brand(self):
        self.assertEqual(check("Acme Alto Lamp", "Zenith Alto Lamp", "Acme"), (False, "brand not on the page"))


class Versions(unittest.TestCase):
    KALLAX = "IKEA KALLAX Shelf Unit, 4x2 Cubes, White, 77x147 cm"

    def test_with_doors_is_another_version(self):
        self.assertEqual(check(self.KALLAX, "KALLAX shelf unit with doors, white, 77x147 cm - IKEA", "IKEA"),
                         (False, "another version: with doors"))
        self.assertFalse(check(self.KALLAX, "KALLAX shelf unit with 4 inserts, white, 147x77 cm - IKEA", "IKEA")[0])
        self.assertFalse(check(self.KALLAX, "KALLAX shelving unit, with 4 doors/white, 77x147 cm - IKEA", "IKEA")[0])

    def test_with_a_spec_is_not_another_version(self):
        self.assertTrue(check("Soundcore Life Q30 Headphones", "Soundcore Life Q30 Headphones with 50H Playtime", "Soundcore")[0])

    def test_a_feature_praised_in_one_piece_of_the_name_only(self):
        self.assertTrue(check("Soundcore Life Q30 Headphones", "Soundcore Life Q30 Headphones with 50H Playtime | Soundcore Life Q30 "
                              "Headphones", "Soundcore")[0])

    def test_with_something_our_title_has_too(self):
        self.assertTrue(check("Acme Theo Ladder Bookcase with Metal Frame",
                              "Acme Theo Ladder Bookcase with Industrial Metal Frame", "Acme")[0])

    def test_another_size_in_the_name(self):
        self.assertEqual(check(self.KALLAX, "KALLAX shelf unit, white, 42x147 cm - IKEA", "IKEA"),
                         (False, "another size: 42x147"))
        self.assertTrue(check(self.KALLAX, "KALLAX shelf unit, white, 147x76.5 cm - IKEA", "IKEA")[0])   # lying down

    def test_another_count(self):
        shelves = {"name": "shelves", "type": "number", "exact": True, "decimals": 0,
                   "units": [{"pattern": r"(\d+)\s*-?\s*(?:shelf|shelves|tier)"}]}
        with patch.dict(category.CATEGORY.fields, shelves=shelves):
            self.assertTrue(check("Acme Cabot 5-Shelf Bookcase", "Acme Cabot Tall 5 Shelf Bookcase", "Acme")[0])
            self.assertFalse(check("Acme Cabot 5-Shelf Bookcase", "Acme Cabot 2 Shelf Bookcase", "Acme")[0])


class Results(unittest.TestCase):   # D117: which search results are marked for the agent
    def marked(self, title, brand, model, name, url="https://shop.example/x"):
        row = {"product_id": "p", "name": title, "brand": brand, "model_number": model, "gtin": "", "description": ""}
        return fingerprint.result_has_id(row, name, url)

    def test_the_sellers_number_decides_not_the_series_name(self):
        samsung = ("Samsung Smart Monitor M70F", "Samsung", "LS43FM702UUXEN")
        self.assertTrue(self.marked(*samsung, "Smart Monitor M7 43", "https://samsung.example/it/smart-tv-ls43fm702uuxen/"))
        self.assertFalse(self.marked(*samsung, 'M7 M70F 43" 4K UHD Smart AI Monitor', "https://samsung.example/us/ls43fm700unxza"))

    def test_short_numbers_and_sizes(self):
        self.assertTrue(self.marked("Carhartt Men's K87 T-Shirt", "Carhartt", "K87", "Pocket T-Shirt", "https://c.example/product/K87-BLK"))
        self.assertFalse(self.marked("IKEA KALLAX Shelf Unit, 77x147 cm", "IKEA", "", "KALLAX with doors, 77x147 cm"))


if __name__ == "__main__":
    unittest.main()
