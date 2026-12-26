"""Phase 6b, batch 1: a wall is called a wall, an empty shell is no page, and neither costs a page.

The page texts are what the sites really sent (saved pages, 2026-12).
"""

import unittest
from unittest.mock import patch

from enrichment import agent, fixes, steps
from enrichment.page_checks import is_wall
from tests.test_extract import RUN_INFO, answer, fake
from tests.test_steps import BRAND, ROW, SHOP, SPECS, WebPages

AMAZON = ("<title>Amazon.com</title><p>Click the button below to continue shopping</p>"
          "<p>Continue shopping Conditions of Use Privacy Notice 1996-2025, Amazon.com, Inc. or its affiliates</p>")
WALMART = "<title>Robot or human?</title><p>Activate and hold the button to confirm that you're human. Thank You!</p>"
CHALLENGE = "<title>Client Challenge</title><p>JavaScript is disabled in your browser. Please enable JavaScript to proceed.</p>"
INCAPSULA = "<p>Request unsuccessful. Incapsula incident ID: 988000530065679860-206731443334548854</p>"
SHELL = "<title>TrueGether - Listing Details</title><p>Sign in</p>"
CART = SPECS + "<div>Your basket is empty. Continue shopping</div>"


class WallWords(unittest.TestCase):
    def test_the_walls_we_met(self):
        for page in (AMAZON, WALMART, CHALLENGE, INCAPSULA):
            self.assertTrue(is_wall("", page), page[:40])

    def test_a_shop_page_with_continue_shopping_in_its_basket_is_a_page(self):
        self.assertFalse(is_wall("", CART))

    def test_a_long_page_is_never_a_wall(self):
        self.assertFalse(is_wall("", "spec " * 2000 + " Robot or human? "))


class CheckPageWalls(WebPages):
    def check(self, html, url=SHOP, kind="other", pages=None, row=ROW):
        self.web(html)
        return steps.check_page(row, {"url": url, "kind": kind}, pages or self.pages(), None)

    def test_switch_off_a_wall_is_filed_as_another_product_as_before(self):
        with patch.object(fixes, "ON", set()):
            self.assertEqual(self.check(AMAZON)["result"], "low score")

    @patch.object(fixes, "ON", {"walls"})
    def test_a_wall_is_blocked_and_the_site_is_left_alone_for_this_product_only(self):
        pages = self.pages()
        self.assertEqual(self.check(AMAZON, pages=pages)["result"], "blocked: wall")
        other_page = SHOP + "/another-page"
        self.assertTrue(pages.refuses("p1", other_page))
        self.assertTrue(pages.get("p1", other_page, None)[1].startswith("skipped: site showed a wall"))
        self.assertFalse(pages.refuses("p2", other_page))   # another product may still ask: Amazon answers some

    @patch.object(fixes, "ON", {"walls"})
    def test_an_empty_shell_is_no_page(self):
        self.assertEqual(self.check(SHELL)["result"], "no content (empty page)")

    @patch.object(fixes, "ON", {"walls"})
    def test_a_short_page_that_names_our_fields_is_still_judged(self):
        self.assertEqual(self.check(SPECS, url=BRAND, kind="brand site")["result"], "pass")

    @patch.object(fixes, "ON", {"walls"})
    def test_a_real_page_with_a_basket_box_passes(self):
        self.assertEqual(self.check(CART, url=BRAND, kind="brand site")["result"], "pass")


class HopelessResults(unittest.TestCase):
    """Results that check_page would reject after the download are not opened at all."""
    RESULTS = [{"url": "https://www.dell.com/u2717d", "title": "Dell UltraSharp U2717D monitor"},
               {"url": "https://www.pcworld.com/article/1/dell-u2717d.html", "title": "Dell U2717D review: a fine monitor"},
               {"url": "https://www.pinterest.com/pin/dell-u2717d-monitor-1", "title": "Dell U2717D monitor"},
               {"url": "https://shop.example/dell-u2717d", "title": "Dell U2717D monitor"},
               {"url": "https://www.dell.com/reviews/u2717d", "title": "Dell U2717D monitor reviews"}]

    def sites(self):
        return [c["url"].split("/")[2] for c in steps.rank_results(ROW, self.RESULTS)]

    def test_switch_off_everything_is_listed(self):
        with patch.object(fixes, "ON", set()):
            self.assertEqual(len(self.sites()), 5)

    @patch.object(fixes, "ON", {"skip_hopeless"})
    def test_a_review_and_a_social_site_are_dropped_the_brands_own_page_never(self):
        self.assertEqual(self.sites(), ["www.dell.com", "www.dell.com", "shop.example"])


class PageBudget(unittest.TestCase):
    def test_switch_off_only_a_known_refusing_site_is_free(self):
        with patch.object(fixes, "ON", set()):
            self.assertFalse(steps.costs_a_page("skipped: site blocked earlier", 0))
            for result in ("blocked: bot check", "no content (403)", "low score", "pass"):
                self.assertTrue(steps.costs_a_page(result, 0), result)

    @patch.object(fixes, "ON", {"free_failures"})
    def test_walls_and_failed_downloads_are_free_pages_we_read_are_not(self):
        for result in ("blocked: wall", "blocked: bot check", "no content (403)", "no content (empty page)",
                       "no content (failed: The read operation timed out)"):
            self.assertFalse(steps.costs_a_page(result, 0), result)
        for result in ("low score", "not useful", "rejected: review or blog", "pass"):
            self.assertTrue(steps.costs_a_page(result, 0), result)

    @patch.object(fixes, "ON", {"free_failures"})
    def test_only_the_first_few_failures_are_free(self):
        self.assertFalse(steps.costs_a_page("blocked: wall", steps.FREE_FAILURES - 1))
        self.assertTrue(steps.costs_a_page("blocked: wall", steps.FREE_FAILURES))

    @patch.object(fixes, "ON", {"free_failures"})
    def test_in_a_replay_a_page_that_was_never_saved_still_costs_one(self):
        self.assertTrue(steps.costs_a_page("no content (offline: not saved)", 0))


class AgentBudget(unittest.TestCase):
    """Four walls and then the right page: with the switch on the agent still has pages left."""

    def open_all(self):
        facts = {"refresh_rate": ("Refresh rate: 60 Hz", "60")}

        def look(candidate):
            if "wall" in candidate["url"]:
                return {**candidate, "result": "blocked: wall"}
            return {**candidate, "result": "pass", "score": 1.0, "recall": 1.0, "precision": 1.0, "exact": True,
                    "text": "Dell U2717D. Refresh rate: 60 Hz.", "facts": facts}

        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        read = lambda page: steps.read_values(ROW, page, fake(answer(**page["facts"])), RUN_INFO)
        product = agent.Product(ROW, nothing, find=lambda q: [], look=look, read=read)
        product.add_results([{"url": f"https://wall{i}.com/u2717d", "title": "Dell U2717D"} for i in range(1, 5)]
                            + [{"url": "https://good.com/u2717d", "title": "Dell U2717D"}])
        said = [product.open_page(n) for n in range(1, 6)]
        return product, said

    def test_switch_off_walls_use_up_the_pages(self):
        with patch.object(fixes, "ON", set()):
            product, said = self.open_all()
        self.assertEqual(product.pages_used, 3)          # D118 then asks for a search before a 4th page
        self.assertIn("Not opened", said[3])

    def test_switch_on_walls_cost_nothing_and_the_right_page_is_read(self):
        with patch.object(fixes, "ON", {"walls", "free_failures"}):
            product, said = self.open_all()
        self.assertEqual(product.pages_used, 1)
        self.assertIn("this site refuses us, it cost no page", said[0])
        self.assertEqual(product.out["refresh_rate_value"], "60")


if __name__ == "__main__":
    unittest.main()
