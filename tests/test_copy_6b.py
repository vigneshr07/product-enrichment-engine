"""Phase 6b: a third party's copy of a page we could not get (test only, D124), and what the agent is shown.

No network, no model.
"""

import importlib
import os
import unittest
from unittest.mock import patch

from enrichment import agent, fixes, page_search, steps
from tests.test_extract import RUN_INFO, answer, fake
from tests.test_steps import BRAND, ROW, SHOP, WebPages

REFUSED = ("403", "", b"")
SAYS = "Dell UltraSharp U2717D monitor. Screen size: 27 inch. Resolution: 2560 x 1440. Panel type: IPS. Refresh rate: 60 Hz."
RESULT = {"url": SHOP, "title": "Dell UltraSharp U2717D monitor", "content": "Refresh rate: 60 Hz",
          "raw_content": "# Dell UltraSharp U2717D monitor\n\n* **Screen size:** 27 inch\n* [Resolution: 2560 x 1440](/specs)\n"
                         "![photo](data:image/gif;base64,AAAA)\nPanel type: IPS"}
OTHER = {"url": SHOP, "title": "Dell P2419H monitor",
         "raw_content": "Dell P2419H monitor. Screen size: 24 inch. Resolution: 1920 x 1080. Panel type: IPS. " * 6}
ON = {"third_party_copy"}


class HeldText(unittest.TestCase):
    def test_markdown_becomes_plain_words(self):
        text = steps.held_text(RESULT)
        self.assertTrue(text.startswith("Dell UltraSharp U2717D monitor"))   # the page's own start comes first
        self.assertTrue(text.endswith("Refresh rate: 60 Hz"))                # then the passages matched to our search
        self.assertIn("Screen size: 27 inch", text)
        self.assertIn("Resolution: 2560 x 1440", text)
        for mark in ("**", "](", "data:image", "#"):
            self.assertNotIn(mark, text)

    def test_a_result_with_nothing_held_gives_nothing(self):
        self.assertEqual(steps.held_text({"url": SHOP, "title": "Dell U2717D"}), "")

    def test_matched_passages_alone_are_no_copy(self):
        # they were picked because they hold our search words: no way to tell whose page it is
        self.assertEqual(steps.held_text({"url": SHOP, "title": "Dell U2717D", "content": SAYS}), "")

    def test_switch_off_a_result_carries_no_copy(self):
        with patch.object(fixes, "ON", set()):
            self.assertNotIn("held", steps.rank_results(ROW, [RESULT])[0])

    @patch.object(fixes, "ON", ON)
    def test_switch_on_a_result_carries_its_title_and_copy(self):
        candidate = steps.rank_results(ROW, [RESULT])[0]
        self.assertEqual(candidate["title"], RESULT["title"])
        self.assertIn("Panel type: IPS", candidate["held"])


class CopyInsteadOfThePage(WebPages):
    def candidate(self, result=RESULT, kind="other"):
        with patch.object(fixes, "ON", ON):
            return {**steps.rank_results(ROW, [result])[0], "kind": kind}

    def test_switch_off_a_refusal_stays_a_refusal(self):
        self.web(REFUSED)
        with patch.object(fixes, "ON", set()):
            page = steps.check_page(ROW, self.candidate(), self.pages(), None)
        self.assertEqual(page["result"], "no content (403)")
        self.assertNotIn("copy", page)

    @patch.object(fixes, "ON", ON)
    def test_a_refused_page_is_judged_from_the_copy(self):
        self.web(REFUSED)
        page = steps.check_page(ROW, self.candidate(), self.pages(), None)
        self.assertEqual((page["result"], page["copy"]), ("pass", True))
        self.assertEqual(page["http"], "copy (no content (403))")
        self.assertIn("Resolution: 2560 x 1440", page["text"])

    @patch.object(fixes, "ON", ON)
    def test_a_copy_never_proves_it_is_our_exact_product(self):
        self.web(REFUSED)
        page = steps.check_page(ROW, self.candidate(), self.pages(), None)
        self.assertFalse(page["exact"])
        self.assertTrue(page["exact_why"].startswith("a third party's copy: "))

    @patch.object(fixes, "ON", ON)
    def test_a_site_known_to_refuse_us_is_not_asked_again_and_the_copy_is_read(self):
        pages = self.pages()
        pages.skip.add("shop.example")
        self.web()                                   # any download would raise StopIteration
        page = steps.check_page(ROW, self.candidate(), pages, None)
        self.assertEqual((page["result"], self.calls), ("pass", []))
        self.assertTrue(page["http"].startswith("copy (skipped: site blocked earlier"))

    @patch.object(fixes, "ON", ON)
    def test_a_page_we_can_download_is_never_replaced_by_its_copy(self):
        self.web("<title>Dell UltraSharp U2717D monitor</title><p>Screen size: 27 inch. Resolution: 2560 x 1440. "
                 "Panel type: IPS. Refresh rate: 60 Hz. Our own download.</p>")
        page = steps.check_page(ROW, self.candidate(), self.pages(), None)
        self.assertEqual(page["result"], "pass")
        self.assertNotIn("copy", page)
        self.assertIn("Our own download", page["text"])

    @patch.object(fixes, "ON", ON)
    def test_a_copy_that_says_nothing_leaves_the_refusal(self):
        self.web(REFUSED)
        empty = {"url": SHOP, "title": "Dell UltraSharp U2717D monitor", "content": "Sign in to see this page"}
        page = steps.check_page(ROW, self.candidate(empty), self.pages(), None)
        self.assertEqual(page["result"], "no content (403)")

    @patch.object(fixes, "ON", ON)
    def test_a_copy_of_another_product_fails_like_a_page_would_and_costs_no_page(self):
        self.web(REFUSED)
        candidate = {"url": SHOP, "kind": "other", "title": OTHER["title"], "held": steps.held_text(OTHER)}
        page = steps.check_page(ROW, candidate, self.pages(), None)
        self.assertEqual((page["result"], page["copy"]), ("low score", True))
        self.assertFalse(steps.costs_a_page(page["result"], 0, page.get("copy")))

    def test_a_copy_that_passes_costs_a_page_like_any_page_we_read(self):
        self.assertTrue(steps.costs_a_page("pass", 0, True))
        self.assertTrue(steps.costs_a_page("low score", 0))          # a page we did download


class ValuesFromACopy(unittest.TestCase):
    def values(self, **page):
        page = {"url": BRAND, "kind": "brand site", "score": 0.9, "recall": 1.0, "precision": 1.0, "exact": True,
                "text": "Dell U2717D. Resolution: 2560 x 1440.", **page}
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        got = steps.read_values(ROW, page, fake(answer(resolution=("Resolution: 2560 x 1440", "2560x1440"))), RUN_INFO)
        return steps.add_values(nothing, got, page)

    def test_the_brands_own_page_is_high_its_copy_only_medium(self):
        self.assertEqual(self.values()["resolution_confidence"], "high")
        out = self.values(copy=True)
        self.assertEqual(out["resolution_confidence"], "medium")
        self.assertIn("(a third party's copy)", out["review_reason"])


class SwitchNames(unittest.TestCase):
    def names(self, value):
        with patch.dict(os.environ, {"ENRICH_FIXES": value}):
            try:
                return set(importlib.reload(fixes).ON)
            finally:
                importlib.reload(fixes)          # back to this test run's own setting

    def test_all_never_turns_on_the_test_only_route(self):
        on = self.names("all")
        self.assertNotIn("third_party_copy", on)
        self.assertIn("walls", on)
        self.assertEqual(on, fixes.ALL - fixes.TEST_ONLY)

    def test_it_is_on_only_when_named(self):
        self.assertIn("third_party_copy", self.names("all,third_party_copy"))
        self.assertEqual(self.names("walls,third_party_copy"), {"walls", "third_party_copy"})


class SearchWithPageText(unittest.TestCase):
    def body(self, **more):
        sent = {}

        class Reply:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b'{"results": []}'

        def urlopen(request, timeout, context):
            sent.update(__import__("json").loads(request.data))
            return Reply()
        with patch.object(page_search.urllib.request, "urlopen", urlopen):
            page_search.search("dell u2717d", "key", None, **more)
        return sent

    def test_a_plain_search_asks_for_no_page_text(self):
        self.assertNotIn("include_raw_content", self.body())

    def test_page_text_is_asked_from_saved_copies_only(self):
        body = self.body(page_text=True)
        self.assertEqual((body["include_raw_content"], body["max_age_hours"]), ("markdown", -1))


class WhatTheAgentSees(unittest.TestCase):
    RESULTS = [{"url": SHOP, "title": "Dell UltraSharp U2717D monitor " + "x" * 120,
                "content": "Refresh rate: 60 Hz. Panel type: IPS."}]

    def listed(self, refuses=lambda url: False, results=None):
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        product = agent.Product(ROW, nothing, find=lambda q: [], look=None, read=None, refuses=refuses)
        return product, product.add_results(results or self.RESULTS)

    def test_switch_off_a_cut_title_and_the_site_as_before(self):
        with patch.object(fixes, "ON", set()):
            _, lines = self.listed()
            self.assertEqual(agent.rules(), agent.RULES)
        self.assertNotIn("Refresh rate", lines)
        self.assertNotIn("x" * 70, lines)            # the title is cut at 90 characters

    @patch.object(fixes, "ON", {"agent_sees_more"})
    def test_switch_on_the_whole_title_and_what_the_page_says(self):
        _, lines = self.listed()
        self.assertIn(" - Refresh rate: 60 Hz. Panel type: IPS.", lines)
        self.assertIn("x" * 100, lines)
        self.assertIn("turned away by our checks", agent.rules())

    def test_a_refusing_site_is_hidden_unless_a_copy_of_the_page_can_be_read(self):
        with patch.object(fixes, "ON", set()):
            product, lines = self.listed(refuses=lambda url: True)
        self.assertEqual((product.results, product.hidden), ([], [SHOP]))
        with patch.object(fixes, "ON", ON):
            product, lines = self.listed(refuses=lambda url: True, results=[RESULT])
        self.assertEqual((len(product.results), product.hidden), (1, []))


if __name__ == "__main__":
    unittest.main()
