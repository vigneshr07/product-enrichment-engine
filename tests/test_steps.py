"""Each Phase 5 step as its own tool (Phase 6): no network, no model, no waiting."""

import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from enrichment import steps
from tests.test_extract import RUN_INFO, answer, fake

ROW = {"product_id": "p1", "name": "Dell UltraSharp U2717D monitor", "brand": "Dell",
       "model_number": "U2717D", "description": ""}
BRAND = "https://www.dell.com/u2717d"
SHOP = "https://shop.example/dell-u2717d"
SPECS = ("<title>Dell UltraSharp U2717D monitor</title><h1>Dell UltraSharp U2717D monitor</h1>"
         "<p>Screen size: 27 inch. Resolution: 2560 x 1440. Panel type: IPS. Refresh rate: 60 Hz.</p>")
TIMEOUT = ("failed: The read operation timed out", "", b"")


class WebPages(unittest.TestCase):
    """A Pages store in a temporary folder, with a scripted web."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.status = self.folder / "status.csv"
        self.calls = []
        sleep = patch("enrichment.steps.time.sleep")
        sleep.start()
        self.addCleanup(sleep.stop)

    def web(self, *replies):
        """fetch() gives these replies in order: page text, or a (http, url, body) error."""
        replies = iter(replies)

        def fetch(url, context):
            self.calls.append(url)
            reply = next(replies)
            return reply if isinstance(reply, tuple) else (200, url, reply.encode())
        fake_fetch = patch("enrichment.steps.fetch", fetch)
        fake_fetch.start()
        self.addCleanup(fake_fetch.stop)

    def pages(self, offline=False):
        return steps.Pages(self.folder, [self.status], self.status, offline)

    def saved(self):
        return [r["result"] for r in csv.DictReader(self.status.open())]


class Search(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "searches.jsonl"
        web = patch("enrichment.steps.page_search.search", return_value=[{"url": BRAND, "title": "Dell"}])
        self.web = web.start()
        self.addCleanup(web.stop)

    def searches(self, cap=5, offline=False):
        return steps.Searches([self.file], self.file, SimpleNamespace(used=0, cap=cap), offline=offline)

    def test_the_same_words_are_paid_for_once_even_in_a_later_run(self):
        first = self.searches()
        self.assertEqual(first.find("p1", "Dell U2717D width")[1], 1)
        self.assertEqual(first.find("p1", " dell  u2717d WIDTH")[1], 0)
        results, spent = self.searches(offline=True).find("p1", "Dell U2717D width")
        self.assertEqual((results[0]["url"], spent, self.web.call_count), (BRAND, 0, 1))

    def test_the_credit_limit_stops_the_search_before_it_is_made(self):
        searches = self.searches(cap=1)
        searches.find("p1", "one")
        with self.assertRaises(steps.NoCredits):
            searches.find("p1", "two")
        self.assertEqual((self.web.call_count, searches.credits.used), (1, 1))

    def test_offline_never_searches(self):
        with self.assertRaises(steps.NoCredits):
            self.searches(offline=True).find("p1", "new words")
        self.assertEqual(self.web.call_count, 0)


class RankResults(unittest.TestCase):
    def test_brand_site_first_and_other_products_dropped(self):
        found = steps.rank_results(ROW, [
            {"url": SHOP, "title": "Dell U2717D"},
            {"url": "https://shop.example/lamp", "title": "Desk lamp"},
            {"url": BRAND, "title": "Dell U2717D"},
            {"url": BRAND, "title": "the same address again"}])
        self.assertEqual([c["url"] for c in found], [BRAND, SHOP])
        self.assertEqual(found[0]["kind"], "brand site")


class GetPage(WebPages):
    def test_downloaded_once_then_read_from_disk(self):
        self.web(SPECS)
        pages = self.pages()
        self.assertIn(b"2560", pages.get("p1", BRAND, None)[0])
        self.assertIn(b"2560", pages.get("p1", BRAND, None)[0])
        self.assertIn(b"2560", self.pages(offline=True).get("p1", BRAND, None)[0])
        self.assertEqual(len(self.calls), 1)

    def test_one_timeout_is_retried(self):   # D107
        self.web(TIMEOUT, SPECS)
        self.assertIn(b"2560", self.pages().get("p1", BRAND, None)[0])
        self.assertEqual(len(self.calls), 2)

    def test_two_timeouts_skip_the_site_for_this_product_only(self):   # D107
        self.web(TIMEOUT, TIMEOUT, SPECS)
        pages = self.pages()
        self.assertIsNone(pages.get("p1", BRAND, None)[0])
        self.assertTrue(pages.get("p1", BRAND + "/specs", None)[1].startswith("skipped"))
        self.assertEqual(len(self.calls), 2)
        self.assertIsNotNone(pages.get("p2", BRAND + "/other", None)[0])
        self.assertEqual(self.saved(), ["timed out", ""])

    def test_a_refusal_is_not_retried_and_skips_the_site_for_everyone(self):
        self.web((403, "", b""))
        pages = self.pages()
        pages.get("p1", BRAND, None)
        self.assertTrue(pages.get("p2", BRAND + "/other", None)[1].startswith("skipped"))
        self.assertEqual(len(self.calls), 1)
        self.assertTrue(self.pages().get("p2", BRAND, None)[1].startswith("skipped"))   # next run too

    def test_a_new_run_tries_a_slow_site_again_and_a_replay_does_not(self):
        self.web(TIMEOUT, TIMEOUT, SPECS)
        self.pages().get("p1", BRAND, None)
        self.assertTrue(self.pages(offline=True).get("p1", BRAND, None)[1].startswith("skipped"))
        self.assertIsNotNone(self.pages().get("p1", BRAND, None)[0])

    def test_replay_of_a_run_from_before_d107_skips_the_whole_site(self):
        self.pages().save("p1", BRAND, "", TIMEOUT[0], "blocked")
        self.assertTrue(self.pages(offline=True).get("p2", BRAND, None)[1].startswith("skipped"))


class CheckPage(WebPages):
    def check(self, html, url=BRAND, kind="brand site"):
        self.web(html)
        return steps.check_page(ROW, {"url": url, "kind": kind}, self.pages(), None)

    def test_our_product_passes_and_keeps_its_text(self):
        page = self.check(SPECS)
        self.assertEqual(page["result"], "pass")
        self.assertGreaterEqual(page["score"], steps.STRONG)
        self.assertIn("2560", page["text"])

    def test_another_product_scores_low_and_keeps_no_text(self):
        page = self.check(SPECS.replace("U2717D", "P2419H").replace("UltraSharp", "Professional"),
                          url="https://www.dell.com/p2419h")
        self.assertEqual(page["result"], "low score")
        self.assertNotIn("text", page)

    def test_right_product_without_specs_is_not_useful(self):
        self.assertEqual(self.check("<title>Dell UltraSharp U2717D monitor</title><p>Buy now.</p>")["result"],
                         "not useful")

    def test_no_content_is_said_in_words(self):
        self.assertEqual(self.check((404, "", b""))["result"], "no content (404)")


class BestPage(unittest.TestCase):
    def test_score_times_trust(self):
        shop = {"url": SHOP, "kind": "other", "score": 1.0}
        brand = {"url": BRAND, "kind": "brand site", "score": 0.85}
        self.assertIs(steps.best_page([shop, brand]), brand)
        self.assertIsNone(steps.best_page([]))


class ReadAndAdd(unittest.TestCase):
    def run_on(self, **page):
        page = {"url": BRAND, "kind": "brand site", "score": 1.0, "recall": 1.0, "precision": 1.0,
                "text": "Dell U2717D. Resolution: 2560 x 1440.", **page}
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        got = steps.read_values(ROW, page, fake(answer(resolution=("Resolution: 2560 x 1440", "2560x1440"))), RUN_INFO)
        return steps.add_values(nothing, got, page)

    def test_value_from_a_strong_brand_page_is_high(self):
        out = self.run_on()
        self.assertEqual((out["resolution_status"], out["resolution_confidence"]), ("found", "high"))
        self.assertIn("2560", out["resolution_value"])

    def test_value_from_a_shop_page_is_capped_at_medium(self):
        self.assertEqual(self.run_on(kind="other")["resolution_confidence"], "medium")

    def test_a_quote_that_is_not_on_the_page_is_rejected(self):
        self.assertEqual(self.run_on(text="Dell U2717D. A fine monitor.")["resolution_value"], "")


if __name__ == "__main__":
    unittest.main()
