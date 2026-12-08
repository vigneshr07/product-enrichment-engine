"""VR's confidence rules (decisions 2026-12-07), one test per rule, using the real dev cases."""

import json
import unittest

from enrichment.confidence import MEDIUM_SAMPLE_PERCENT, add_levels, in_sample, level, review_by_level
from enrichment.extract import process_row
from enrichment.prompt import TEXT_FIELDS


def row(field, value, source, quote="", status="found", answer=None):
    return {f"{field}_value": value, f"{field}_source": source, f"{field}_evidence": quote,
            f"{field}_status": status, "model_answer": json.dumps(answer or {})}


class Levels(unittest.TestCase):
    def test_empty_has_no_level(self):
        self.assertEqual(level("color", row("color", "", "", status="rejected"), True), "")

    def test_brand_is_high(self):
        self.assertEqual(level("brand", row("brand", "Acer", "brand"), False), "high")

    def test_rule1_page_silent_text_used(self):
        # AOC U32G4: page found, said nothing about resolution, text said "Full HD"
        out = row("resolution", "1920x1080", "description", "Full HD")
        self.assertEqual(level("resolution", out, page_found=True), "low")

    def test_rule2_resolution_name(self):
        # Acer Nitro XZ2: "FHD VA display", no page
        out = row("resolution", "1920x1080", "description", "FHD VA display")
        self.assertEqual(level("resolution", out, False), "low")

    def test_rule2_up_to(self):
        # Acer V7: "up to 4K UHD resolution", no page
        out = row("resolution", "3840x2160", "description", "up to 4K UHD resolution")
        self.assertEqual(level("resolution", out, False), "low")

    def test_rule3_text_with_numbers(self):
        out = row("resolution", "2560x1440", "description", "2560 x 1440 resolution")
        self.assertEqual(level("resolution", out, False), "medium")

    def test_rule4_screen_size_from_text(self):
        # LG 45GX900A-B: "The 45-inch", key 44.5
        out = row("screen_size", "45.0", "description", "The 45-inch")
        self.assertEqual(level("screen_size", out, False), "medium")

    def test_page_value_is_high(self):
        out = row("refresh_rate", "75", "page", "1920 x 1080 @75Hz")
        self.assertEqual(level("refresh_rate", out, True), "high")

    def test_conflict_is_medium(self):
        out = row("refresh_rate", "75", "page", "1920 x 1080 @75Hz", status="conflict")
        self.assertEqual(level("refresh_rate", out, True), "medium")

    def test_rule5_ports_added_up(self):
        # Lenovo T24v-30: USB-A from "1x USB 2.0" and "3x USB 3.2 ... downstream"
        answer = {"ports": [{"type": "USB-A", "count": 1, "quote": "1x USB 2.0"},
                            {"type": "USB-A", "count": 3, "quote": "3x USB 3.2 Gen 1, USB downstream"},
                            {"type": "HDMI", "count": 1, "quote": "1x HDMI 1.4"}]}
        out = row("ports", "HDMI:1; USB-A:4", "page", answer=answer)
        self.assertEqual(level("ports", out, True), "medium")

    def test_ports_one_entry_each_is_high(self):
        answer = {"ports": [{"type": "HDMI", "count": 2, "quote": "2x HDMI"},
                            {"type": "DP", "count": 0, "quote": ""}]}   # an ignored zero is not a second entry
        out = row("ports", "HDMI:2", "page", answer=answer)
        self.assertEqual(level("ports", out, True), "high")


class InPipeline(unittest.TestCase):
    def test_added_up_ports_and_levels_written(self):
        text = "1x USB 2.0. 3x USB 3.2 Gen 1, USB downstream. 1x HDMI 1.4"
        product = {"product_id": "p1", "name": "Lenovo T24v-30", "brand": "Lenovo",
                   "model_number": "", "description": text}
        ans = {f: {"quote": "", "value": ""} for f in TEXT_FIELDS}
        ans["ports"] = [{"type": "USB-A", "count": 1, "quote": "1x USB 2.0"},
                        {"type": "USB-A", "count": 3, "quote": "3x USB 3.2 Gen 1, USB downstream"},
                        {"type": "HDMI", "count": 1, "quote": "1x HDMI 1.4"}]
        out = process_row(product, lambda p: {"answer": ans, "seconds": 0}, {"run_id": "t", "model": "f", "prompt_version": "p4"})
        self.assertEqual(out["ports_value"], "HDMI:1; USB-A:4")
        self.assertEqual(out["ports_source"], "description")
        add_levels(out)
        self.assertEqual(out["ports_confidence"], "medium")   # from seller text, no page: rule 3
        self.assertEqual(out["brand_confidence"], "high")
        self.assertEqual(out["color_confidence"], "")


def leveled(pid, **levels):
    out = {"product_id": pid, "overall_status": "done", "needs_review": "false", "review_reason": ""}
    out.update({f"{f}_confidence": lv for f, lv in levels.items()})
    return out


class ReviewByLevel(unittest.TestCase):
    def test_low_always_goes_to_review(self):
        out = review_by_level(leveled("p1", resolution="low", brand="high"))
        self.assertEqual(out["needs_review"], "true")
        self.assertIn("low confidence: resolution", out["review_reason"])

    def test_high_only_is_not_flagged_here(self):
        out = review_by_level(leveled("p1", brand="high", color="high"))
        self.assertEqual(out["needs_review"], "false")

    def test_medium_is_sampled_and_repeatable(self):
        ids = [f"p{i}" for i in range(1000)]
        picked = [pid for pid in ids if review_by_level(leveled(pid, ports="medium"))["needs_review"] == "true"]
        self.assertTrue(MEDIUM_SAMPLE_PERCENT * 7 <= len(picked) <= MEDIUM_SAMPLE_PERCENT * 13)   # about 20% of 1000
        again = [pid for pid in ids if review_by_level(leveled(pid, ports="medium"))["needs_review"] == "true"]
        self.assertEqual(picked, again)   # a rerun picks the same products

    def test_existing_flag_kept(self):
        out = leveled("p1", resolution="low")
        out.update({"needs_review": "true", "review_reason": "color: rejected"})
        out = review_by_level(out)
        self.assertEqual(out["review_reason"], "color: rejected; low confidence: resolution")

    def test_error_rows_untouched(self):
        out = leveled("p1", resolution="low")
        out["overall_status"] = "error"
        self.assertEqual(review_by_level(out)["needs_review"], "false")

    def test_one_or_two_rejected_alone_not_flagged(self):
        out = leveled("p1", brand="high", color="high")
        out.update({"ports_status": "rejected", "dimensions_status": "rejected"})
        self.assertEqual(review_by_level(out)["needs_review"], "false")

    def test_three_rejected_flagged(self):
        out = leveled("p1", brand="high")
        out.update({f"{f}_status": "rejected" for f in ("ports", "dimensions", "color")})
        out = review_by_level(out)
        self.assertEqual(out["needs_review"], "true")
        self.assertIn("3 rejected fields", out["review_reason"])

    def test_rejected_plus_medium_flagged(self):
        # LG 45GX900A-B: ports rejected, screen size "45-inch" from text (medium, key 44.5)
        ids = [f"p{i}" for i in range(50)]
        for pid in ids:
            out = leveled(pid, brand="high", screen_size="medium")
            out["ports_status"] = "rejected"
            self.assertEqual(review_by_level(out)["needs_review"], "true")   # every time, not sampled

    def test_medium_sample_independent_of_random_10(self):
        both = sum(in_sample(f"p{i}", 20, "medium") and in_sample(f"p{i}", 10, "x") for i in range(2000))
        self.assertLess(both, 100)   # independent: about 2% of 2000 = 40, not 10%


if __name__ == "__main__":
    unittest.main()
