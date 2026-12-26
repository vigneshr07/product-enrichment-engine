"""Phase 6b: a third party's copy of a page we could not get (test only, D124), what the agent is
shown, and the record that lets the runs of one test meet the same web.

No network, no model.
"""

import csv
import importlib
import json
import os
import unittest
from unittest.mock import patch

from enrichment import agent, combine, fixes, page_search, steps
from tests.test_extract import RUN_INFO, answer, fake
from tests.test_steps import BRAND, ROW, SHOP, SPECS, WebPages

REFUSED = ("403", "", b"")
TIMEOUT = ("failed: The read operation timed out", "", b"")
SAYS = "Dell UltraSharp U2717D monitor. Screen size: 27 inch. Resolution: 2560 x 1440. Panel type: IPS. Refresh rate: 60 Hz."
RESULT = {"url": SHOP, "title": "Dell UltraSharp U2717D monitor", "content": "Refresh rate: 60 Hz",
          "raw_content": "# Dell UltraSharp U2717D monitor\n\n* **Screen size:** 27 inch\n* [Resolution: 2560 x 1440](/specs)\n"
                         "![photo](data:image/gif;base64,AAAA)\nPanel type: IPS"}
OTHER = {"url": SHOP, "title": "Dell P2419H monitor",
         "raw_content": "Dell P2419H monitor. Screen size: 24 inch. Resolution: 1920 x 1080. Panel type: IPS. " * 6}
ON = {"third_party_copy"}


def candidate(result=RESULT, kind="other"):
    with patch.object(fixes, "ON", ON):
        return {**steps.rank_results(ROW, [result])[0], "kind": kind}


class HeldText(unittest.TestCase):
    def test_markdown_becomes_plain_words(self):
        text = steps.held_text(RESULT)
        self.assertTrue(text.startswith("Dell UltraSharp U2717D monitor"))   # the page's own start comes first
        self.assertTrue(text.endswith("Refresh rate: 60 Hz"))                # then the passages matched to our search
        self.assertIn("Screen size: 27 inch", text)
        self.assertIn("Resolution: 2560 x 1440", text)
        for mark in ("**", "](", "data:image", "#"):
            self.assertNotIn(mark, text)

    def test_a_star_between_numbers_and_an_inch_mark_are_kept(self):
        self.assertEqual(steps.plain("Resolution: 1920*1080"), "Resolution: 1920*1080")
        self.assertEqual(steps.plain('61 cm (24\\")'), '61 cm (24")')
        self.assertEqual(steps.plain("* one\n* **two** and *three*"), "one\ntwo and three")
        self.assertEqual(steps.plain("model U27\\_D 5\\-shelf"), "model U27_D 5-shelf")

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
        found = steps.rank_results(ROW, [RESULT])[0]
        self.assertEqual(found["title"], RESULT["title"])
        self.assertIn("Panel type: IPS", found["held"])


class OurOwnLookNeverUsesACopy(WebPages):
    """check_page is our own download and nothing else, whatever the switch."""

    def refused(self, on):
        with patch.object(fixes, "ON", on):
            self.web(REFUSED)
            return steps.check_page(ROW, candidate(), self.pages(), None)

    def test_switch_off_a_refusal_stays_a_refusal(self):
        page = self.refused(set())
        self.assertEqual(page["result"], "no content (403)")
        self.assertNotIn("copy", page)

    def test_switch_on_a_refusal_stays_a_refusal_too(self):
        page = self.refused(ON)
        self.assertEqual(page["result"], "no content (403)")
        self.assertNotIn("copy", page)

    def test_which_results_we_could_not_get(self):
        for result in ("skipped: site blocked earlier", "skipped: site showed a wall for this product",
                       "blocked: wall", "blocked: bot check", "no content (403)", "no content (empty page)"):
            self.assertTrue(steps.could_not_get(result), result)
        for result in ("pass", "low score", "not useful", "rejected: review or blog"):
            self.assertFalse(steps.could_not_get(result), result)


class JudgingACopy(unittest.TestCase):
    def test_the_same_checks_pass_it_and_it_never_proves_the_exact_product(self):
        page = steps.check_copy(ROW, candidate(), "no content (403)")
        self.assertEqual((page["result"], page["copy"], page["file"]), ("pass", True, ""))
        self.assertEqual(page["http"], "copy (no content (403))")
        self.assertIn("Resolution: 2560 x 1440", page["text"])
        self.assertFalse(page["exact"])
        self.assertTrue(page["exact_why"].startswith("a third party's copy: "))

    def test_nothing_usable_held_is_no_copy(self):
        empty = {"url": SHOP, "kind": "other", "title": "Dell UltraSharp U2717D monitor", "held": ""}
        self.assertIsNone(steps.check_copy(ROW, empty, "no content (403)"))
        sign_in = {**empty, "held": "Sign in to see this page"}
        self.assertIsNone(steps.check_copy(ROW, sign_in, "no content (403)"))

    def test_a_copy_of_another_product_fails_like_a_page_would(self):
        other = {"url": SHOP, "kind": "other", "title": OTHER["title"], "held": steps.held_text(OTHER)}
        page = steps.check_copy(ROW, other, "no content (403)")
        self.assertEqual((page["result"], page["copy"]), ("low score", True))

    def test_a_pdf_is_named_by_its_first_lines_not_by_the_address_the_provider_gives_as_title(self):
        url = "https://docs.example/files/datasheet-0042.pdf"
        pdf = {"url": url, "kind": "other", "title": url,
               "held": "Dell UltraSharp U2717D monitor\nScreen size: 27 inch. Resolution: 2560 x 1440. Panel type: IPS."}
        self.assertEqual(steps.check_copy(ROW, pdf, "no content (403)")["result"], "pass")
        self.assertEqual(steps.check_copy(ROW, {**pdf, "url": SHOP}, "no content (403)")["result"], "low score")

    def test_a_look_costs_a_page_as_before(self):
        self.assertTrue(steps.costs_a_page("pass", 0))
        self.assertTrue(steps.costs_a_page("low score", 0))
        self.assertFalse(steps.costs_a_page("skipped: site blocked earlier", 0))


class ValuesFromACopy(unittest.TestCase):
    def read(self, value, **page):
        page = {"url": BRAND, "kind": "brand site", "score": 0.9, "recall": 1.0, "precision": 1.0, "exact": True,
                "text": f"Dell U2717D. Resolution: {value}.", **page}
        asked = fake(answer(resolution=(f"Resolution: {value}", value.replace(" ", ""))))
        return page, steps.read_values(ROW, page, asked, RUN_INFO)

    def nothing(self):
        return steps.process_row(ROW, fake(answer()), RUN_INFO)

    def test_the_brands_own_page_is_high_its_copy_only_medium(self):
        page, got = self.read("2560 x 1440")
        self.assertEqual(steps.add_values(self.nothing(), got, page)["resolution_confidence"], "high")
        page, got = self.read("2560 x 1440", copy=True)
        out = steps.add_values(self.nothing(), got, page)
        self.assertEqual(out["resolution_confidence"], "medium")
        self.assertIn("(a third party's copy)", out["review_reason"])

    def test_a_page_we_downloaded_comes_before_a_copy_with_a_better_score(self):
        ours = self.read("2560 x 1440", url=SHOP, kind="other", score=0.6, exact=False)
        copy = self.read("1920 x 1080", score=0.9, exact=False, copy=True)
        for order in ([ours, copy], [copy, ours]):
            self.assertEqual(combine.combine_pages(self.nothing(), order)[0]["resolution_value"], "2560x1440")


class SwitchNames(unittest.TestCase):
    def names(self, value):
        try:
            with patch.dict(os.environ, {"ENRICH_FIXES": value}):
                return set(importlib.reload(fixes).ON)
        finally:
            importlib.reload(fixes)          # back to this test run's own setting, outside the patch

    def test_all_never_turns_on_the_test_only_route(self):
        on = self.names("all")
        self.assertNotIn("third_party_copy", on)
        self.assertIn("walls", on)
        self.assertEqual(on, fixes.ALL - fixes.TEST_ONLY)

    def test_it_is_on_only_when_named(self):
        self.assertIn("third_party_copy", self.names("all,third_party_copy"))
        self.assertEqual(self.names("walls,third_party_copy"), {"walls", "third_party_copy"})

    def test_the_setting_is_put_back_afterwards(self):
        before = set(fixes.ON)
        self.names("walls,third_party_copy")
        self.assertEqual(set(fixes.ON), before)


class SearchWithPageText(unittest.TestCase):
    def body(self, **more):
        sent = {}

        class Reply:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b'{"results": []}'

        def urlopen(request, timeout, context):
            sent.update(json.loads(request.data))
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


class TheAgentReadsACopy(unittest.TestCase):
    """Our own look fails, the copy is read: it costs none of the 5 pages, and only a few are read."""

    def product(self, sites, look_copy=True):
        def look(c):
            return {**c, "result": "no content (403)"}

        def copy_of(c, why):
            return {"url": c["url"], "kind": "other", "result": "pass", "score": 0.9, "recall": 1.0, "precision": 1.0,
                    "exact": False, "copy": True, "http": f"copy ({why})", "text": "Dell U2717D. Refresh rate: 60 Hz."}
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        read = lambda page: steps.read_values(ROW, page, fake(answer(refresh_rate=("Refresh rate: 60 Hz", "60"))), RUN_INFO)
        product = agent.Product(ROW, nothing, find=lambda q: [], look=look, read=read,
                                look_copy=copy_of if look_copy else None)
        with patch.object(fixes, "ON", ON):
            product.add_results([{"url": f"https://shop{i}.example/dell-u2717d", "title": "Dell U2717D monitor",
                                  "raw_content": SAYS} for i in range(sites)])
        return product

    def test_without_the_copy_route_a_refusal_is_a_refusal(self):
        product = self.product(1, look_copy=False)
        self.assertIn("not usable, no content (403)", product.open_page(1))
        self.assertEqual((product.copies_read, product.out["refresh_rate_value"]), (0, ""))

    def test_the_copy_is_read_and_costs_no_page_beyond_what_the_refusal_cost(self):
        with patch.object(fixes, "ON", {"free_failures"}):
            product = self.product(1)
            said = product.open_page(1)
        self.assertIn("read from a copy, new facts: refresh rate; it cost no page", said)
        self.assertEqual((product.pages_used, product.copies_read, product.out["refresh_rate_value"]), (0, 1, "60"))

    def test_only_a_few_copies_are_read_per_product(self):
        with patch.object(fixes, "ON", {"free_failures"}):
            product = self.product(steps.COPY_PAGES + 1)
            said = [product.open_page(n) for n in range(1, steps.COPY_PAGES + 2)]
        self.assertEqual(product.copies_read, steps.COPY_PAGES)
        self.assertIn("not usable, no content (403)", said[-1])


class TheRunsOfOneTestMeetTheSameWeb(WebPages):
    """steps.Pages with a shared record: a recorded outcome is replayed as if it happened to this run."""

    def setUp(self):
        super().setUp()
        self.record = self.folder / "outcomes.csv"

    def run_of_the_test(self):
        return steps.Pages(self.folder, [self.status], self.status, False, self.record)

    def recorded(self):
        return [(r["url"], r["http"], r["result"]) for r in csv.DictReader(self.record.open())]

    def test_a_first_refusal_is_recorded_once_and_costs_the_next_run_the_same(self):
        self.web(REFUSED)
        first = self.run_of_the_test()
        self.assertEqual(steps.check_page(ROW, {"url": SHOP, "kind": "other"}, first, None)["result"], "no content (403)")
        self.assertEqual(self.recorded(), [(SHOP, "403", "blocked")])
        self.assertFalse(self.status.exists())                       # what was known before the test is not touched
        second = self.run_of_the_test()                              # a new run: no download, the same answer
        page = steps.check_page(ROW, {"url": SHOP, "kind": "other"}, second, None)
        self.assertEqual((page["result"], self.calls), ("no content (403)", [SHOP]))
        self.assertTrue(steps.costs_a_page(page["result"], 0))       # not "skipped": it costs what it cost the first run
        # having met the refusal itself, the run leaves the site alone from then on
        self.assertEqual(second.get("p1", SHOP + "/other-page", None), (None, "skipped: site blocked earlier"))
        self.assertTrue(second.refuses("p1", SHOP + "/other-page"))

    def test_a_site_known_to_refuse_before_the_test_is_skipped_by_every_run(self):
        self.pages().save("p0", SHOP + "/old", "", "403", "blocked")  # an earlier phase
        self.web()
        self.assertEqual(self.run_of_the_test().get("p1", SHOP, None), (None, "skipped: site blocked earlier"))
        self.assertEqual(self.calls, [])

    def test_a_page_is_downloaded_once_and_served_to_the_next_run(self):
        self.web(SPECS)
        body, http = self.run_of_the_test().get("p1", BRAND, None)
        again, http_again = self.run_of_the_test().get("p1", BRAND, None)
        self.assertEqual((body, self.calls), (again, [BRAND]))
        self.assertEqual(str(http_again), "200")

    def test_a_first_timeout_is_not_tried_again_by_a_later_run(self):
        self.web(TIMEOUT, TIMEOUT)                                   # the try and its one retry
        self.run_of_the_test().get("p1", SHOP, None)
        second = self.run_of_the_test()
        self.assertEqual(second.get("p1", SHOP, None), (None, TIMEOUT[0]))
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(second.get("p1", SHOP + "/x", None), (None, "skipped: site timed out for this product"))
        self.assertEqual(second.get("p2", SHOP, None), (None, TIMEOUT[0]))   # the same address, another product: the record

    def test_a_site_this_run_met_refusing_is_skipped_even_where_a_page_is_on_disk(self):
        self.web(SPECS)
        self.run_of_the_test().get("p1", SHOP + "/page", None)       # some run saved this page
        run = self.run_of_the_test()
        run.skip.add("shop.example")                                 # this run then met the site's refusal
        self.assertEqual(run.get("p1", SHOP + "/page", None), (None, "skipped: site blocked earlier"))
        self.assertTrue(run.refuses("p1", SHOP + "/page"))

    def test_without_a_record_nothing_changes(self):
        self.web(REFUSED)
        pages = self.pages()
        self.assertEqual(pages.get("p1", SHOP, None), (None, "403"))
        self.assertEqual(self.saved(), ["blocked"])
        self.assertFalse(self.record.exists())


if __name__ == "__main__":
    unittest.main()
