"""Phase 7: one product through agreement, the judge's checked claims and the release rule; the
saved judge answers; the report's counting. No model, no network, no answer key."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "validation"))

import os  # noqa: E402

_FIXES = os.environ.get("ENRICH_FIXES")
import phase7  # noqa: E402  (the command switches the fixes on for its own runs)

# put the switch back, so the other tests in this process see the settings they expect
if _FIXES is None:
    os.environ.pop("ENRICH_FIXES", None)
else:
    os.environ["ENRICH_FIXES"] = _FIXES


def page(url, kind="other", copy=False):
    return {"url": url, "kind": kind, "copy": copy}


def same(field, a, b):
    return a == b


def host(url):
    return url.split("/")[2]


def claim(status, value, url, kind="other", copy=False):
    return {"status": status, "value": value, "url": url, "kind": kind, "copy": copy, "quote": "q", "proof": "p",
            "why": "w", "reason": ""}


def by_field(lines):
    return {d["field"]: d for d in lines}


class DecideProduct(unittest.TestCase):
    def setUp(self):
        self.read = [(page("https://a.com/x"), {"width_value": "70", "depth_value": "40"}),
                     (page("https://b.com/x"), {"width_value": "70", "depth_value": "41"}),
                     (page("https://c.com/x"), {"width_value": "70", "depth_value": ""}),
                     (page("https://brand.com/x", "brand site"), {"width_value": "", "depth_value": ""})]
        self.out = {"width_value": "70", "width_source": "page", "depth_value": "40", "depth_source": "page",
                    "ports_value": "HDMI:2", "ports_source": "page", "weight_value": "", "weight_source": ""}
        self.fields = ["width", "depth", "weight", "ports"]

    def decide(self, claims):
        return by_field(phase7.decide_product({"product_id": "X"}, self.out, self.read, claims, self.fields,
                                              ["ports"], same, host))

    def test_without_a_judge_only_three_agreeing_sites_go_out(self):
        got = self.decide(None)
        self.assertEqual([got[f]["route"] for f in self.fields], ["out", "review", "blank", "review"])
        self.assertEqual(got["depth"]["value"], "40")

    def test_only_fields_that_are_not_settled_are_open(self):
        self.assertEqual(phase7.needs_judge(self.out, self.read, self.fields, ["ports"], same, host,
                                            ["width", "depth", "weight"]), ["depth", "weight"])
        self.assertEqual(phase7.needs_judge(self.out, [], self.fields, ["ports"], same, host, self.fields), [])

    def test_the_judges_brand_page_value_is_held_back_while_a_page_is_against(self):
        got = self.decide({"depth": claim("accepted", "42", "https://brand.com/x", "brand site")})
        self.assertEqual((got["depth"]["value"], got["depth"]["route"]), ("42", "review"))
        self.assertEqual(got["depth"]["before"], "40")

    def test_the_judges_brand_page_value_goes_out_when_no_page_gives_another(self):
        got = self.decide({"weight": claim("accepted", "18", "https://brand.com/x", "brand site")})
        self.assertEqual((got["weight"]["value"], got["weight"]["route"]), ("18", "out"))

    def test_the_judges_page_counts_for_its_value_in_place_of_what_our_reader_took(self):
        # the judge reads 41 on a.com, where our reader took 40: now a.com and b.com both give 41
        got = self.decide({"depth": claim("accepted", "41", "https://a.com/x")})
        self.assertEqual((got["depth"]["value"], got["depth"]["route"]), ("41", "review"))
        self.assertEqual(got["depth"]["sites_for"], "a,b")
        self.assertEqual(got["depth"]["against_values"], "")

    def test_cannot_tell_blanks_the_value_and_keeps_the_candidates_for_the_review_list(self):
        got = self.decide({"depth": claim("cannot tell", "", "")})
        self.assertEqual((got["depth"]["value"], got["depth"]["route"]), ("", "blank"))
        self.assertEqual(got["depth"]["candidates"], "a.com=40,b.com=41")


class Saved(unittest.TestCase):
    def test_an_answer_is_found_again_by_its_request_and_only_by_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "answers.jsonl"
            first = phase7.SavedAnswers(path)
            key = first.key("model", "v1", "system", "user")
            first.put(key, {"fields": []}, {"product_id": "X"})
            again = phase7.SavedAnswers(path)
            self.assertEqual(again.get(key), {"fields": []})
            self.assertIsNone(again.get(again.key("model", "v1", "system", "user, changed")))
            self.assertIsNone(again.get(again.key("other model", "v1", "system", "user")))


class Report(unittest.TestCase):
    def test_products_are_counted_by_how_many_key_values_are_right(self):
        pieces = [{"product_id": p, "now": now} for p, now in
                  [("A", "right"), ("A", "right"), ("B", "right"), ("B", "wrong"), ("C", ""), ("C", "near miss")]]
        self.assertEqual(phase7.product_count(pieces, lambda p: p["now"] == "right"), (1, 1, 1))

    def test_a_port_field_is_graded_one_connector_type_at_a_time(self):
        ports = lambda text: {k: int(v) for k, v in (part.split(":") for part in text.split(";"))}   # noqa: E731
        self.assertEqual(phase7.units("ports", "HDMI:2;USB-C:1", "HDMI:2", ports),
                         [("ports:HDMI", "2", "2"), ("ports:USB-C", "1", "")])
        self.assertEqual(phase7.units("width", "70", "", ports), [("width", "70", "")])


if __name__ == "__main__":
    unittest.main()


class RunSet(unittest.TestCase):
    """The one command: which steps it runs, in which order."""

    def steps(self, **changes):
        import run_set
        options = {"titles": "new", "tag": "E", "category": "monitors", "ids": ["EM1", "EM2"], "copies": False,
                   "judge": "paid", "yes": True, "credits_left": 5, **changes}
        return [" ".join(words[1:]) for words in run_set.steps_for(**options)]

    def test_search_first_then_the_pipeline_then_the_judge_and_the_rule(self):
        steps = self.steps()
        self.assertEqual(len(steps), 3)
        self.assertIn("--search-only", steps[0])
        self.assertIn("--fixes all --read all", steps[1])
        self.assertEqual(steps[2], "validation/phase7.py run monitors E --judge=paid --yes")

    def test_copies_are_off_unless_asked_for_and_then_every_held_copy_is_read(self):
        self.assertFalse(any("third_party_copy" in s or "read_held_copies" in s for s in self.steps()))
        steps = self.steps(copies=True)
        self.assertIn("--fixes all,third_party_copy", steps[1])
        self.assertEqual(steps[2], "validation/read_held_copies.py monitors E")

    def test_no_step_reads_an_answer_key(self):
        self.assertFalse(any("--key" in s or "report" in s for s in self.steps(copies=True)))


class HeldSets(unittest.TestCase):
    def test_a_set_is_found_by_its_product_file_and_the_earlier_products_by_none(self):
        import agreement_replay as replay
        with tempfile.TemporaryDirectory() as folder:
            new = Path(folder) / "products_new.csv"
            new.write_text("product_id,category\nEM1,monitors\nEM2,monitors\n")
            missing = Path(folder) / "not_made_yet.csv"
            self.assertEqual(replay.held_set(["EM1", "EM2"], (missing, new)), new)
            self.assertIsNone(replay.held_set(["EM1", "NF1"], (missing, new)))
