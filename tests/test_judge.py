import unittest

from enrichment.judge import (_is_checked, blind_order, build_items, field_definition, judge_meaning,
                              show_value, vr_meaning)


def sheet_row(ok, true, **extra):
    return {"answer_key_ok (yes/no/unclear)": ok, "true_value": true, **extra}


class BlindOrder(unittest.TestCase):
    def test_same_order_on_every_rerun(self):
        self.assertEqual(blind_order("5A", "key", "model"), blind_order("5A", "key", "model"))

    def test_key_lands_in_both_positions_across_items(self):
        positions = {blind_order(f"{n}A", "key", "model")[2] for n in range(20)}
        self.assertEqual(positions, {"A", "B"})

    def test_key_is_names_the_key(self):
        a, b, key_is = blind_order("7A", "key", "model")
        self.assertEqual({"A": a, "B": b}[key_is], "key")


class Meanings(unittest.TestCase):
    def test_judge_letter_translated_back(self):
        self.assertEqual(judge_meaning("A", "A"), "key right")
        self.assertEqual(judge_meaning("A", "B"), "model right")
        self.assertEqual(judge_meaning("cant_tell", "A"), "cant_tell")

    def test_vr_meanings(self):
        key = lambda value: {"answer_key": value}
        self.assertEqual(vr_meaning(sheet_row("yes", "1", **key("1")), "2", "ports:DP"), "key right")
        self.assertEqual(vr_meaning(sheet_row("no", "3", **key("1")), "3", "ports:USB-A"), "model right")
        self.assertEqual(vr_meaning(sheet_row("no", "5", **key("1")), "3", "ports:USB-A"), "neither")
        self.assertEqual(vr_meaning(sheet_row("unclear", "unclear", **key("1")), "2", "ports:DP"), "cant_tell")

    def test_true_value_read_with_our_normalizer(self):   # the bugs found on 2026-12-14
        # blank "ok" column: the true value still decides, against the key too
        self.assertEqual(vr_meaning(sheet_row("", "1920 x 1080", answer_key="1920x1080"),
                                    "3840x2160", "resolution"), "key right")
        # a unit on the true value
        self.assertEqual(vr_meaning(sheet_row("No", "75Hz", answer_key="60"), "75", "refresh_rate"), "model right")
        # millimetres on the page, centimetres in the sheet
        self.assertEqual(vr_meaning(sheet_row("", "806.1 x 356.5 x 114.7 mm", answer_key="(80.6, 35.6, 11.5)"),
                                    "(80.6, 11.5, 35.6)", "dimensions"), "key right")
        self.assertEqual(vr_meaning(sheet_row("no", "24.0", answer_key="23.8"), "24", "screen_size"), "model right")
        self.assertFalse(_is_checked(sheet_row("", "")))   # not filled in: skipped by grade, not cant_tell
        self.assertTrue(_is_checked(sheet_row("unclear", "")))


class Prompt(unittest.TestCase):
    def test_ports_use_the_inputs_only_rule(self):   # D57, not the p4 prompt
        self.assertIn("inputs only", field_definition("ports:DP"))

    def test_values_shown_with_units(self):
        self.assertEqual(show_value("dimensions", "(54.0, 32.7, 4.5)"),
                         "54.0 x 32.7 x 4.5 cm (width x height x depth)")
        self.assertEqual(show_value("screen_size", "24.0"), "24.0 inch")
        self.assertIn("could not be read", show_value("screen_size", "None"))

    def test_one_item_per_distinct_model_value(self):
        sheet = [{"row": "1", "split": "dev", "product_id": "ic-1", "field": "ports:HDMI",
                  "answer_key": "2", "value_A": "1", "value_B": "4"}]
        key = [{"row": "1", "model": "4B", "letter": "A"}, {"row": "1", "model": "8B", "letter": "B"}]
        items = build_items(sheet, key)
        self.assertEqual([i["model_value"] for i in items], ["1", "4"])
        self.assertEqual([i["models"] for i in items], ["4B", "8B"])


if __name__ == "__main__":
    unittest.main()
