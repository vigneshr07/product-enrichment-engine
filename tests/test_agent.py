"""The agent loop with a scripted model: what the loop does whatever the model decides. No network, no Ollama."""

import unittest
from unittest.mock import patch

from enrichment import agent, fixes, steps
from enrichment.normalize import FIELDS
from tests.test_extract import RUN_INFO, answer, fake
from tests.test_steps import ROW

DONE = {"role": "assistant", "content": "DONE"}


def call(tool, **arguments):
    return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": tool, "arguments": arguments}}]}


def results(*sites):
    return [{"url": f"https://{s}/u2717d", "title": f"Dell U2717D at {s}"} for s in sites]


class Loop(unittest.TestCase):
    def run_script(self, *replies, pages=None, first=("a.com", "b.com"), found=(), **options):
        """pages: site -> what the reader finds there, or a check_page result in words."""
        self.heard, self.asked, self.looked = [], [], []
        replies = iter(replies)

        def model(messages, menu):
            self.heard.append(messages[-1]["content"])
            return next(replies)

        def find(query):
            self.asked.append(query)
            if found is None:
                raise steps.NoCredits("credit limit of 0 reached")
            return results(*found)

        def look(candidate):
            site = candidate["url"].split("/")[2]
            self.looked.append(site)
            facts = (pages or {}).get(site, {})
            if isinstance(facts, str):
                return {**candidate, "result": facts}
            text = "Dell U2717D. " + ". ".join(q for q, _ in facts.values()) + "."
            return {**candidate, "result": "pass", "score": 1.0, "recall": 1.0, "precision": 1.0, "exact": True,
                    "text": text, "facts": facts}

        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        read = lambda page: steps.read_values(ROW, page, fake(answer(**page["facts"])), RUN_INFO)
        self.product, self.ended, self.taken = agent.run_product(ROW, nothing, results(*first), find, look, read, model,
                                                                 **options)
        return self.product.out

    HZ = {"refresh_rate": ("Refresh rate: 60 Hz", "60")}
    INCH = {"screen_size": ("Screen size: 27 inch", "27")}
    INCH24 = {"screen_size": ("Screen size: 24 inch", "24")}

    def test_the_model_picks_the_order_and_values_add_up(self):
        out = self.run_script(call("open_page", number=2), call("open_page", number=1), DONE, DONE,
                              pages={"a.com": self.HZ, "b.com": self.INCH})
        self.assertEqual(self.looked, ["b.com", "a.com"])
        self.assertEqual((out["screen_size_value"], out["refresh_rate_value"], self.ended), ("27.0", "60", "done"))

    def test_it_is_told_facts_and_what_is_left_never_page_text(self):
        self.run_script(call("open_page", number=1), DONE, DONE, pages={"a.com": self.INCH})
        self.assertIn("1. [other] Dell U2717D at a.com (a.com)", self.heard[0])
        self.assertIn("screen size = 27.0", self.heard[1])
        self.assertIn("4 pages and 2 searches left", self.heard[1])
        self.assertNotIn("Screen size: 27 inch", " ".join(self.heard))

    def test_stopping_early_is_nudged_once_then_accepted(self):   # D115
        self.run_script(call("open_page", number=1), DONE, DONE, pages={"a.com": self.INCH})
        self.assertTrue(self.heard[2].startswith("Not finished: blank: refresh rate"))
        self.assertEqual((self.ended, len(self.taken)), ("done", 3))

    def test_never_using_a_tool_is_its_own_ending(self):   # D106
        self.run_script(DONE, DONE)
        self.assertEqual(self.ended, "gave up without trying")

    def test_no_nudge_when_nothing_is_missing(self):
        everything = {"screen_size": self.INCH["screen_size"], "refresh_rate": self.HZ["refresh_rate"],
                      "resolution": ("Resolution: 2560 x 1440", "2560x1440"), "panel_type": ("Panel: IPS", "IPS"),
                      "color": ("Color: black", "black"),
                      "dimensions": ("Dimensions without stand: 61.0 x 35.0 x 5.0 cm", "61.0 x 35.0 x 5.0 cm"),
                      "ports": [{"type": "HDMI", "count": 1, "quote": "1x HDMI"}]}
        text = "Dell U2717D. " + ". ".join(v[0] for k, v in everything.items() if k != "ports") + ". 1x HDMI."
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        page = {"result": "pass", "score": 1.0, "recall": 1.0, "precision": 1.0, "exact": True, "text": text}
        script = iter([call("open_page", number=1), DONE])
        product, ended, taken = agent.run_product(
            ROW, nothing, results("a.com"), None, lambda c: {**c, **page},
            lambda p: steps.read_values(ROW, p, fake(answer(**everything)), RUN_INFO), lambda m, t: next(script))
        self.assertEqual((product.missing(), ended, len(taken)), ([], "done", 2))

    def test_no_nudge_when_there_is_nothing_left_to_try(self):
        self.run_script(call("open_page", number=1), call("search", query="x"), DONE, first=("a.com",), found=None,
                        pages={"a.com": self.INCH})
        self.assertEqual((self.ended, len(self.taken)), ("done", 3))

    def test_a_search_adds_to_the_list_and_the_old_numbers_stay(self):
        self.run_script(call("search", query="dell u2717d datasheet"), call("open_page", number=3), DONE, DONE,
                        found=("a.com", "c.com"), pages={"c.com": self.INCH})
        self.assertEqual((self.asked, self.looked), (["dell u2717d datasheet"], ["c.com"]))
        self.assertIn("3. [other] Dell U2717D at c.com", self.heard[1])
        self.assertNotIn("a.com", self.heard[1])

    def test_three_searches_is_the_end(self):
        self.run_script(*[call("search", query=f"words {i}") for i in range(4)], DONE, DONE)
        self.assertEqual(len(self.asked), 2)   # our own first search is the third
        self.assertIn("No searches left", self.heard[4])

    def test_the_same_search_twice_is_not_paid_twice(self):
        self.run_script(call("search", query="Dell weight"), call("search", query=" dell  WEIGHT"), DONE, DONE)
        self.assertEqual((self.asked, self.product.searches_used), (["Dell weight"], 2))
        self.assertIn("already searched", self.heard[2])

    def test_the_angle_is_logged_and_never_required(self):   # D116
        self.run_script(call("search", query="dell u2717d weight kg", angle="blank_fact"), call("search", query="u2717d"),
                        DONE, DONE)
        self.assertEqual([s["arguments"].get("angle") for s in self.taken if "tool" in s], ["blank_fact", None])
        self.assertEqual(len(self.asked), 2)

    def test_five_pages_is_the_end_whatever_the_model_wants(self):
        sites = [f"s{i}.com" for i in range(7)]
        self.run_script(call("search", query="x"), *[call("open_page", number=i) for i in range(1, 8)], first=sites,
                        pages={s: "low score" for s in sites})
        self.assertEqual((self.ended, len(self.looked)), ("page limit", 5))

    def test_a_fourth_page_needs_a_search_first(self):   # D118
        sites = [f"s{i}.com" for i in range(7)]
        opens = [call("open_page", number=i) for i in range(1, 6)]
        self.run_script(*opens[:4], call("search", query="x"), *opens[3:], first=sites, pages={s: "low score" for s in sites})
        self.assertTrue(self.heard[3].endswith("2 pages and 2 searches left, but call search before opening another page."))
        self.assertTrue(self.heard[4].startswith("Not opened. Still blank: "))
        self.assertNotIn("but call search", self.heard[5])
        self.assertEqual((self.ended, self.looked), ("page limit", sites[:5]))   # an old result is fine after the search

    def test_no_credits_left_does_not_lock_the_last_pages(self):   # D118
        sites = [f"s{i}.com" for i in range(5)]
        opens = [call("open_page", number=i) for i in range(1, 6)]
        self.run_script(*opens[:3], call("search", query="x"), *opens[3:], first=sites, found=None,
                        pages={s: "low score" for s in sites})
        self.assertEqual(len(self.looked), 5)

    def test_exact_model_numbers_are_marked_and_passing_one_over_is_logged(self):   # D117
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        first = [{"url": "https://a.com/dell-u2718q", "title": "Dell U2718Q or U2717D", "content": ""},
                 {"url": "https://b.com/x", "title": "Dell UltraSharp monitor", "content": "Dell UltraSharp U2717D"}]
        script, heard = iter([call("open_page", number=2), call("open_page", number=1), DONE, DONE]), []
        product, _, _ = agent.run_product(ROW, nothing, first, None, lambda c: {**c, "result": "low score"}, None,
                                          lambda m, t: heard.append(m[-1]["content"]) or next(script))
        listed = [l for l in heard[0].splitlines() if l[:2] in ("1.", "2.")]
        self.assertEqual([agent.MARK in l for l in listed], [True, False])
        self.assertEqual(product.passed_over, [{"opened": 2, "marked": [1]}])

    def test_a_site_that_refused_before_costs_no_page(self):
        self.run_script(call("open_page", number=1), DONE, DONE, pages={"a.com": "skipped: site blocked earlier"})
        self.assertEqual(self.product.pages_used, 0)
        self.assertIn("refuses us", self.heard[1])

    def test_it_never_stops_so_the_step_limit_does(self):
        self.run_script(*[call("open_page", number=1)] * 4, max_steps=4)
        self.assertEqual((self.ended, self.looked), ("out of steps", ["a.com"]))   # opened once only
        self.assertIn("already opened", self.heard[2])

    def test_nonsense_comes_back_as_words(self):
        self.run_script(call("open_page", number=9), call("open_page", number="two"), call("open_page", number=0),
                        call("ask_expert", question="?"), call("search"), DONE, DONE)
        for heard, words in zip(self.heard[1:], ("no result 9", "no result two", "no result 0", "no tool called ask_expert",
                                                 "search needs query")):
            self.assertIn(words, heard)

    def test_disagreeing_pages_are_told_and_nudged(self):   # D111 rule 4
        out = self.run_script(call("open_page", number=1), call("open_page", number=2), DONE, DONE,
                              pages={"a.com": self.INCH, "b.com": self.INCH24})
        self.assertIn("in doubt: screen size (one page says", self.heard[2])
        self.assertEqual(out["screen_size_confidence"], "low")

    def test_a_page_that_may_not_be_ours_is_told_as_a_doubt(self):   # D120
        nothing = steps.process_row(ROW, fake(answer()), RUN_INFO)
        page = {"result": "pass", "score": 0.8, "recall": 0.8, "precision": 0.8, "exact": False,
                "text": "Dell monitor. Screen size: 27 inch."}
        script, heard = iter([call("open_page", number=1), DONE, DONE]), []
        with patch.object(fixes, "ON", {"unsure_page"}):
            agent.run_product(ROW, nothing, results("a.com", "b.com"), None, lambda c: {**c, **page},
                              lambda p: steps.read_values(ROW, p, fake(answer(**self.INCH)), RUN_INFO),
                              lambda m, t: heard.append(m[-1]["content"]) or next(script))
        self.assertIn("in doubt: screen size (only on a page that may be another product)", heard[1])
        self.assertTrue(heard[2].startswith("Not finished"))

    def test_the_menu_and_the_fields(self):
        self.assertEqual([t["function"]["name"] for t in agent.MENU], ["open_page", "search"])
        self.assertIn("refresh_rate", FIELDS)


if __name__ == "__main__":
    unittest.main()
