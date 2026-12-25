"""D111: two pages, two values. VR's rule, one test per part. No network, no model."""

import unittest

from unittest.mock import patch

from enrichment import combine, compare, fixes, steps
from enrichment.confidence import review_by_level
from tests.test_extract import RUN_INFO, answer, fake
from tests.test_steps import ROW

SIZE = {"27": ("Screen size: 27 inch", "27"), "26.8": ("Screen size: 26.8 inch", "26.8"),
        "24": ("Screen size: 24 inch", "24")}


def page(site, kind="other", score=0.9, exact=True, **fields):
    """A page that passed, and what the (fake) model read from it: field=(quote, value)."""
    text = "Dell U2717D. " + ". ".join(quote for quote, _ in fields.values()) + "."
    p = {"url": f"https://{site}/u2717d", "kind": kind, "score": score, "recall": score, "precision": score,
         "exact": exact, "text": text}
    return p, steps.read_values(ROW, p, fake(answer(**fields)), RUN_INFO)


def combine_all(*read):
    nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
    return combine.combine_pages(nothing, list(read))


class SameValue(unittest.TestCase):
    def check(self, field, a, b, same):
        self.assertEqual(combine.same_value(field, a, b), same, (field, a, b))

    def test_sizes_may_differ_a_little(self):
        self.check("screen_size", "27.0", "26.8", True)
        self.check("screen_size", "27.0", "24.0", False)

    def test_one_percent_on_a_big_number_half_a_unit_on_a_small_one(self):
        self.check("screen_size", "100", "101", True)
        self.check("screen_size", "100", "102", False)
        self.check("screen_size", "4.0", "4.5", True)
        self.check("screen_size", "4.0", "4.6", False)

    def test_exact_specs_must_match(self):
        self.check("refresh_rate", "144", "144", True)
        self.check("refresh_rate", "144", "143", False)   # within 1%, still another spec
        self.check("resolution", "2560x1440", "2560x1441", False)
        self.check("panel_type", "IPS", "VA", False)

    def test_a_port_type_left_out_is_no_disagreement(self):
        self.check("ports", "HDMI:2; DP:1", "HDMI:2", True)
        self.check("ports", "HDMI:2; DP:1", "HDMI:1", False)

    def test_each_side_of_a_3d_size(self):
        self.check("dimensions", "61.2 x 39.4 x 20.0", "61.0 x 40.0 x 20.5", True)
        self.check("dimensions", "61.2 x 39.4 x 20.0", "61.2 x 53.0 x 20.0", False)


class CombinePages(unittest.TestCase):
    def test_one_page_is_exactly_the_old_step(self):
        p, read = page("dell.com", "brand site", screen_size=SIZE["27"])
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        self.assertEqual(combine.combine_pages(nothing, [(p, read)]), (steps.add_values(nothing, read, p), []))

    def unsure(self, *read, text=None):
        """D120, switched on. text: what the seller's own text says."""
        nothing = steps.process_row(ROW, fake(answer(**(text or {}))), RUN_INFO)
        with patch.object(fixes, "ON", {"unsure_page"}):
            return combine.combine_pages(nothing, list(read))

    def test_a_blank_filled_by_a_page_that_may_not_be_ours_is_kept_low_and_reviewed(self):   # D120
        maybe = page("a.com", exact=False, screen_size=SIZE["27"])
        for read in ([maybe], [maybe, page("b.com", refresh_rate=("Refresh rate: 60 Hz", "60"))]):
            out, unsettled = self.unsure(*read)
            self.assertEqual((out["screen_size_value"], out["screen_size_confidence"], unsettled),
                             ("27.0", "low", ["screen_size"]))
            self.assertIn(combine.UNSURE_NOTE, out["screen_size_reason"])
            self.assertEqual(review_by_level(out)["needs_review"], "true")
        self.assertNotEqual(out["refresh_rate_confidence"], "low")   # from the page that is ours

    def test_a_sure_page_with_the_same_value_settles_it(self):   # D120
        out, unsettled = self.unsure(page("a.com", exact=False, score=1.0, screen_size=SIZE["27"]),
                                     page("b.com", score=0.8, screen_size=SIZE["27"]))
        self.assertEqual((out["screen_size_confidence"] == "low", unsettled), (False, []))

    def test_a_value_the_seller_gives_too_is_not_in_doubt(self):   # D120
        row = {**ROW, "description": "Screen size: 27 inch"}
        text = steps.process_row(row, fake(answer(screen_size=SIZE["27"])), RUN_INFO)
        with patch.object(fixes, "ON", {"unsure_page"}):
            out, unsettled = combine.combine_pages(text, [page("a.com", exact=False, screen_size=SIZE["27"])])
        self.assertEqual((out["screen_size_source"], out["screen_size_confidence"] == "low", unsettled), ("page", False, []))

    def test_off_means_as_before(self):   # D120
        p, read = page("a.com", exact=False, screen_size=SIZE["27"])
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        self.assertEqual(combine.combine_pages(nothing, [(p, read)]), (steps.add_values(nothing, read, p), []))

    def test_pages_fill_each_others_gaps(self):
        out, unsettled = combine_all(page("a.com", screen_size=SIZE["27"]),
                                     page("b.com", score=0.8, refresh_rate=("Refresh rate: 60 Hz", "60")))
        self.assertEqual((out["screen_size_value"], out["refresh_rate_value"]), ("27.0", "60"))
        self.assertEqual((out["needs_review"], unsettled), ("false", []))

    def test_rounding_is_no_disagreement(self):
        out, unsettled = combine_all(page("a.com", screen_size=SIZE["27"]),
                                     page("b.com", score=0.8, screen_size=SIZE["26.8"]))
        self.assertEqual((out["screen_size_status"], unsettled), ("found", []))

    def test_brand_wins_but_is_marked_and_reviewed(self):
        shops = [page(f"{s}.com", score=1.0, screen_size=SIZE["24"]) for s in ("a", "b")]
        out, unsettled = combine_all(*shops, page("dell.com", "brand site", 0.85, screen_size=SIZE["27"]))
        self.assertEqual((out["screen_size_value"], out["screen_size_status"], out["screen_size_confidence"]),
                         ("27.0", "conflict", "medium"))
        self.assertIn("24.0 (a.com)", out["screen_size_conflict"])
        self.assertEqual((out["needs_review"], unsettled), ("true", []))
        self.assertIn("screen_size: conflict", review_by_level(out)["review_reason"])

    def test_no_brand_page_is_unsettled_and_low(self):
        out, unsettled = combine_all(page("b.com", score=0.8, screen_size=SIZE["24"]),
                                     page("a.com", score=1.0, screen_size=SIZE["27"]))
        self.assertEqual((out["screen_size_value"], out["screen_size_confidence"], out["needs_review"]),
                         ("27.0", "low", "true"))   # the better match goes in
        self.assertEqual(unsettled, ["screen_size"])

    def test_two_brand_pages_disagree_best_match_goes_in_low(self):
        out, unsettled = combine_all(page("dell.com", "brand site", 0.85, screen_size=SIZE["24"]),
                                     page("dell.co.uk", "brand site", 0.95, screen_size=SIZE["27"]))
        self.assertEqual((out["screen_size_value"], out["screen_size_confidence"], unsettled), ("27.0", "low", []))

    def test_a_page_that_is_not_surely_ours_has_no_say(self):
        for ours, other in (("other", "other"), ("other", "brand site")):   # even the brand's page
            out, unsettled = combine_all(page("a.com", ours, 0.8, screen_size=SIZE["27"]),
                                         page("dell.com", other, 0.95, exact=False, screen_size=SIZE["24"]))
            self.assertEqual((out["screen_size_value"], out["screen_size_status"], unsettled), ("27.0", "found", []))
            self.assertIn("ignored, not surely our product: 24.0", out["screen_size_reason"])

    def test_nobody_is_surely_ours_so_even_the_brand_page_does_not_settle_it(self):
        out, unsettled = combine_all(page("a.com", exact=False, screen_size=SIZE["27"]),
                                     page("dell.com", "brand site", exact=False, screen_size=SIZE["24"]))
        self.assertEqual((out["screen_size_confidence"], unsettled), ("low", ["screen_size"]))

    def test_the_order_pages_were_read_in_changes_nothing(self):
        read = [page("a.com", score=1.0, screen_size=SIZE["24"]), page("dell.com", "brand site", screen_size=SIZE["27"]),
                page("b.com", score=0.7, refresh_rate=("Refresh rate: 60 Hz", "60"))]
        self.assertEqual(combine_all(*read)[0], {**combine_all(*read[::-1])[0],
                                                 "timestamp": combine_all(*read)[0]["timestamp"]})

    def test_a_page_the_model_failed_on_is_left_out(self):
        good = page("a.com", screen_size=SIZE["27"])
        failed = page("dell.com", "brand site", 1.0)
        failed[1].update(overall_status="error", error="too long")
        self.assertEqual(combine_all(failed, good)[0]["screen_size_value"], "27.0")

    def test_five_pages_is_the_end(self):
        self.assertTrue(combine.keep_looking(["width"], 4))
        self.assertFalse(combine.keep_looking(["width"], 5))
        self.assertFalse(combine.keep_looking([], 1))


TITLED = {**ROW, "name": 'Dell UltraSharp U2717D 27" monitor'}


@patch.object(fixes, "ON", {"title_rounding"})
class TitleAgainstPage(unittest.TestCase):
    """D112: the seller's title says 27 inch; what does the page say?"""

    def rows(self, *read):
        title = steps.process_row(TITLED, fake(answer(screen_size=('27"', "27"))), RUN_INFO)
        return combine.combine_pages(title, list(read))[0]

    def test_rounding_is_no_conflict_and_the_page_value_goes_in(self):
        out = self.rows(page("dell.com", "brand site", screen_size=SIZE["26.8"]))
        self.assertEqual((out["screen_size_value"], out["screen_size_status"], out["screen_size_conflict"]),
                         ("26.8", "found", ""))
        self.assertEqual((out["screen_size_confidence"], out["needs_review"]), ("high", "false"))

    def test_a_big_gap_is_low_and_says_maybe_another_product(self):
        out = self.rows(page("dell.com", "brand site", screen_size=SIZE["24"]))
        self.assertEqual((out["screen_size_status"], out["screen_size_confidence"], out["needs_review"]),
                         ("conflict", "low", "true"))
        self.assertIn("maybe another product", out["screen_size_reason"])

    def test_a_big_gap_means_keep_looking_until_another_page_agrees_with_the_title(self):
        title = steps.process_row(TITLED, fake(answer(screen_size=('27"', "27"))), RUN_INFO)
        far = page("dell.com", "brand site", screen_size=SIZE["24"])
        self.assertEqual(combine.combine_pages(title, [far])[1], ["screen_size"])
        self.assertEqual(combine.combine_pages(title, [far, page("a.com", screen_size=SIZE["27"])])[1], [])
        # also when neither page is surely ours (IKEA KALLAX: every page found is the shelf with doors)
        out, unsettled = combine.combine_pages(title, [page("dell.com", "brand site", 1.0, exact=False, screen_size=SIZE["24"]),
                                                       page("a.com", exact=False, screen_size=SIZE["27"])])
        self.assertEqual((out["screen_size_value"], out["screen_size_status"], unsettled), ("27.0", "found", []))

    def test_a_page_far_from_the_title_has_no_say_even_the_brands(self):
        out = self.rows(page("dell.com", "brand site", 1.0, screen_size=SIZE["24"]),
                        page("a.com", score=0.8, screen_size=SIZE["27"]))
        self.assertEqual((out["screen_size_value"], out["screen_size_status"]), ("27.0", "found"))

    def test_switched_off_nothing_changes(self):
        with patch.object(fixes, "ON", set()):
            out = self.rows(page("dell.com", "brand site", screen_size=SIZE["26.8"]))
        self.assertEqual((out["screen_size_status"], out["screen_size_conflict"]), ("conflict", "text: 27.0"))

    def test_the_titles_own_rounding(self):   # a title in cm for a field in inches: 1 cm steps
        near = compare.near_title
        self.assertTrue(near("screen_size", "4.0", "4 inch", "4.5"))
        self.assertFalse(near("screen_size", "4.0", "4.0 inch", "4.6"))
        with patch.dict(compare.CATEGORY.fields["screen_size"], units=[{"pattern": "", "multiply": 2.54}]):
            self.assertTrue(near("screen_size", "76.2", "30 in", "77.4"))    # 30 in may be 30.47 in
            self.assertFalse(near("screen_size", "76.2", "30.0 in", "77.4"))
            self.assertFalse(near("screen_size", "76.2", "30 in", "78.5"))
        self.assertFalse(near("refresh_rate", "144", "144 Hz", "143"))


if __name__ == "__main__":
    unittest.main()
