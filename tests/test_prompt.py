import unittest

from enrichment.prompt import SCHEMA, TEXT_FIELDS, build_prompt, product_text


class TestPrompt(unittest.TestCase):
    def test_empty_description_is_left_out(self):
        text = product_text({"name": "Dell S2719DGF", "description": "  ",
                             "model_number": "S2719DGF", "brand": "Dell"})
        self.assertNotIn("Description", text)
        self.assertIn("Title: Dell S2719DGF", text)

    def test_gtin_never_shown(self):
        prompt = build_prompt({"name": "X", "gtin": "5025303000000"})
        self.assertNotIn("5025303000000", prompt)

    def test_schema_asks_for_seven_fields_not_brand(self):
        self.assertEqual(set(SCHEMA["required"]), set(TEXT_FIELDS) | {"ports"})
        self.assertNotIn("brand", SCHEMA["properties"])


if __name__ == "__main__":
    unittest.main()
