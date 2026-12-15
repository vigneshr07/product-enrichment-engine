import tempfile
import unittest
from pathlib import Path

from enrichment.library import build_index, library_page_for, model_names, models_listed, name_in_head


def page(title, body="specs 1920 x 1080 60 hz hdmi"):
    return f"<html><head><title>{title}</title></head><body>{body}</body></html>"


class ModelNamesTest(unittest.TestCase):
    def test_generation_marker_kept(self):
        self.assertEqual(model_names("HP E24u G5 FHD USB-C Monitor"), ["E24u G5"])

    def test_region_tail_dropped(self):
        self.assertEqual(model_names("LG 34WP65CP-B.AEU"), ["34WP65CP-B"])

    def test_plain_name(self):
        self.assertEqual(model_names("DELL UltraSharp U2717D"), ["U2717D"])

    def test_no_code(self):
        self.assertEqual(model_names("Lenovo Tiny-in-One 23"), [])


class WholeCodeTest(unittest.TestCase):
    def test_longer_code_does_not_match(self):
        self.assertFalse(name_in_head("S2721D", "Dell 27 Monitor - S2721DS"))

    def test_exact_code_matches_with_neighbours(self):
        self.assertTrue(name_in_head("S2721D", "Dell S2721D/S2721DS Monitor User's Guide"))

    def test_spaces_hyphens_case_ignored(self):
        self.assertTrue(name_in_head("E24q-20", "ThinkVision e24q 20 - Overview"))

    def test_generation_must_match(self):
        self.assertFalse(name_in_head("E24u G5", "QuickSpecs HP E24u G4 FHD USB-C Monitor"))
        self.assertTrue(name_in_head("E24u G5", "QuickSpecs HP E24u G5 FHD USB-C Monitor"))

    def test_letters_glued_in_front_allowed(self):
        self.assertTrue(name_in_head("EV2736W", 'FlexScanEV2736W 27" LCD Monitor'))

    def test_digit_glued_in_front_blocks(self):
        self.assertFalse(name_in_head("2717D", "Monitor 32717D"))

    def test_suffix_differs(self):
        self.assertFalse(name_in_head("XUB2292HSU-W6", "ProLite XUB2292HSU-B6"))

    # dots (2026-12-15): part codes keep their dots in page heads
    def test_part_code_with_dots_matches(self):
        self.assertTrue(name_in_head("UM.JX2EE.P04", 'Acer Nitro XZ2 80 cm (31.5") Quad HD (UM.JX2EE.P04)'))
        self.assertTrue(name_in_head("9H.LCGLB.QPL", "BenQ - LED monitor - 19.5pulg - Black - 9H.LCGLB.QPL"))

    def test_dotted_part_code_other_ending_still_differs(self):
        self.assertFalse(name_in_head("UM.QB8EE.001", "Acer Vero B8 B248YEbemiqprcuzx (UM.QB8EE.E01)"))

    def test_dot_between_digits_is_not_skipped(self):
        # break-it: a screen size must never read as a code
        self.assertFalse(name_in_head("E238", "Monitor E23.8 inch"))
        self.assertFalse(name_in_head("X238H", "Acer 23.8 X23.8H"))


class LibrarySearchTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = Path(self.dir.name)
        (d / "ic-1.html").write_text(page("Dell 27 Monitor S2721D"))
        (d / "sib-1.html").write_text(page("Dell 27 Monitor S2721DS"))
        (d / "ic-2.html").write_text(page("ProLite XUB2292HSU-W6"))
        (d / "ic-3.html").write_text(page("ProLite XUB2292HSU-W6 regional copy"))
        (d / "ic-4.html").write_text(page("ProLite XUB2292HSU-W6"))   # byte-identical to ic-2
        self.index = build_index(d, status_file=None)

    def tearDown(self):
        self.dir.cleanup()

    def test_sibling_does_not_steal_match(self):
        text, reason, page_id = library_page_for({"name": "DELL S2721D"}, self.index)
        self.assertEqual(page_id, "ic-1")

    def test_two_pages_is_ambiguous(self):
        text, reason, page_id = library_page_for({"name": "iiyama ProLite XUB2292HSU-W6"}, self.index)
        self.assertIsNone(text)
        self.assertIn("ambiguous: 2 pages", reason)   # identical copy counted once

    def test_break_it_page_removed(self):
        index = [p for p in self.index if p[0] != "ic-1"]
        text, reason, page_id = library_page_for({"name": "DELL S2721D"}, index)
        self.assertIsNone(page_id)   # never falls back to the S2721DS page


if __name__ == "__main__":
    unittest.main()


class SeveralModelsTest(unittest.TestCase):
    """VR, 2026-12-07: a page whose head lists several models fills nothing; product goes to review."""

    def test_lists_found(self):
        self.assertEqual(models_listed("HP Compaq LE1902x, LE2002x,\nLE2002xm, and LE2202x User Guide"),
                         ["le1902x", "le2002x", "le2002xm", "le2202x"])
        self.assertTrue(models_listed("HP v185w / v185ws / w185 LCD Monitor"))
        self.assertTrue(models_listed("Dell S2721D/S2721DS Monitor"))

    def test_single_model_and_resolution_lists_ignored(self):
        self.assertEqual(models_listed("iiyama - G-Master G2445HSU-B2 Get ahead with the G2445HSU"), [])
        self.assertEqual(models_listed("Modes 640x480, 720x400, 1920x1080"), [])
        self.assertEqual(models_listed("Lenovo L25e-40 Monitor PSREF"), [])

    def test_multi_model_page_is_not_used(self):
        index = [("ic-1", "HP Compaq LE1902x, LE2002x, and LE2202x User Guide", "specs")]
        text, reason, page_id = library_page_for({"name": "HP Compaq LE2002x 20in monitor"}, index)
        self.assertIsNone(text)
        self.assertIsNone(page_id)
        self.assertTrue(reason.startswith("several models"), reason)
