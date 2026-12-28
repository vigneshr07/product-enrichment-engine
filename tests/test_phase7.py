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


def claim(status, value, url, kind="other", copy=False, exact=True):
    return {"status": status, "value": value, "url": url, "kind": kind, "copy": copy, "exact": exact, "quote": "q",
            "proof": "p", "why": "w", "reason": ""}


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

    def test_a_page_our_reader_read_differently_counts_both_for_and_against_the_judges_value(self):
        # the judge reads 41 on a.com, where our reader took 40: a.com speaks both ways
        got = self.decide({"depth": claim("accepted", "41", "https://a.com/x")})
        self.assertEqual((got["depth"]["value"], got["depth"]["route"]), ("41", "review"))
        self.assertEqual(got["depth"]["sites_for"], "a,b")
        self.assertEqual(got["depth"]["against_values"], "a.com=40")

    def test_three_shops_do_not_release_a_value_the_brands_page_was_also_read_against(self):
        # three shops and the judge's reading of the brand page say 70; our own reader took 65 from that brand page
        read = self.read[:3] + [(page("https://brand.com/x", "brand site"), {"width_value": "65", "depth_value": ""})]
        out = {**self.out, "width_value": "", "width_source": ""}
        got = by_field(phase7.decide_product({"product_id": "X"}, out, read,
                                             {"width": claim("accepted", "70", "https://brand.com/x", "brand site")},
                                             self.fields, ["ports"], same, host))
        self.assertEqual((got["width"]["value"], got["width"]["route"]), ("70", "review"))
        self.assertIn("brand.com=65", got["width"]["against_values"])

    def test_a_brand_page_that_is_not_surely_our_product_does_not_release(self):
        got = self.decide({"weight": claim("accepted", "18", "https://brand.com/x", "brand site", exact=False)})
        self.assertEqual((got["weight"]["value"], got["weight"]["route"]), ("18", "review"))

    def test_a_rejected_claim_with_a_page_and_no_value_does_not_break_the_evidence_columns(self):
        # found live in run E: the judge named a page, the claim failed our checks, so its value is empty
        strict = lambda field, a, b: float(a) == float(b)   # noqa: E731  (fails on "", as the real comparison does)
        rejected = {**claim("rejected", "", "https://a.com/x"), "reason": "quote not on the page"}
        got = by_field(phase7.decide_product({"product_id": "X"}, self.out, self.read, {"width": rejected, "depth": rejected},
                                             ["width", "depth"], [], strict, host))
        self.assertEqual((got["width"]["value"], got["width"]["route"]), ("70", "out"))
        self.assertEqual(got["depth"]["route"], "blank")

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


class RunSetOptions(unittest.TestCase):
    def test_a_value_is_read_with_an_equals_sign_or_as_the_next_word(self):
        import run_set
        self.assertEqual(run_set.option(["new", "E", "--max-credits=80"], "--max-credits"), "80")
        self.assertEqual(run_set.option(["new", "E", "--max-credits", "80"], "--max-credits"), "80")
        self.assertEqual(run_set.option(["new", "E"], "--max-credits", "0"), "0")
        with self.assertRaises(SystemExit):
            run_set.option(["new", "E", "--judge", "--yes"], "--judge")

    def test_a_wrong_judge_word_or_an_unknown_option_stops_before_anything_runs(self):
        import run_set
        for argv in (["clean", "X", "--judge=payed", "--dry"], ["clean", "X", "--credits=5", "--dry"],
                     ["clean", "X", "--judge=paid", "--dry"]):
            with self.assertRaises(SystemExit):
                run_set.main(argv)

    def test_products_with_a_saved_first_search_are_known(self):
        import run_set
        with tempfile.TemporaryDirectory() as folder:
            held = Path(folder) / "held.jsonl"
            held.write_text('{"product_id": "EM1", "query_type": "first"}\n{"product_id": "EM2", "query_type": "loose"}\n')
            self.assertEqual(run_set.searched(held), {"EM1"})
            self.assertEqual(run_set.searched(Path(folder) / "none.jsonl"), set())


class ReportCounting(unittest.TestCase):
    """The report's arithmetic, with a made-up key (no real answer key is read)."""

    def lines(self, rows):
        return [{"tag": "T", "category": "bookcases", "product_id": pid, "name": pid, "field": field, "before": before,
                 "value": value, "route": route, "candidates": candidates}
                for pid, field, before, value, route, candidates in rows]

    def key_file(self, folder, rows):
        path = Path(folder) / "key.csv"
        path.write_text("product_id,field,value,source,notes\n" + "".join(f"{p},{f},{v},,\n" for p, f, v in rows))
        return str(path)

    def test_right_wrong_blank_and_a_right_candidate_are_told_apart(self):
        with tempfile.TemporaryDirectory() as folder:
            key = self.key_file(folder, [("NX1", "width", "80"), ("NX1", "height", "200"), ("NX1", "depth", "30"),
                                         ("NX1", "shelves", "unknown")])
            lines = self.lines([("NX1", "width", "80", "80", "out", "a.com=80"),
                                ("NX1", "height", "150", "150", "review", "a.com=150"),
                                ("NX1", "depth", "30", "", "blank", "a.com=30"),
                                ("NX1", "shelves", "5", "5", "out", "")])
            pieces, not_gradable = phase7.graded("T", "bookcases", lines, key)
        got = {p["unit"]: (p["before"], p["now"], p["candidate_right"]) for p in pieces}
        self.assertEqual(got, {"width": ("right", "right", True), "height": ("wrong", "wrong", False),
                               "depth": ("right", "", True)})
        self.assertEqual(not_gradable, 1)   # shelves went out and the key has no value for it

    def test_each_confidence_level_and_each_route_is_counted_apart(self):
        pieces = [{"level": level, "before": before, "now": now, "route": route} for level, before, now, route in
                  [("high", "right", "right", "out"), ("high", "wrong", "wrong", "out"),
                   ("low", "right", "right", "review"), ("low", "wrong", "", "blank"),   # blanked: not a final value
                   ("low", "", "wrong", "review"),                                      # the judge's value: no level counted
                   ("", "right", "right", "review")]]
        text = [" ".join(line.split()) for line in phase7.confidence_lines(pieces)]
        self.assertIn("before the judge, level high 1 of 2 50%", text)
        self.assertIn("before the judge, level low 1 of 2 50%", text)
        self.assertIn("before the judge, level no level 1 of 1 100%", text)
        self.assertFalse(any("level medium" in line for line in text))   # a level with no value prints no line
        self.assertIn("final value, out with no person 1 of 2 50%", text)
        self.assertIn("final value, sent to a person 2 of 3 67%", text)
        self.assertIn("final value, sent to a person and low 1 of 2 50%", text)

    def test_the_level_is_read_from_the_runs_own_file_and_missing_files_give_none(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "round_b_T_bookcases.csv").write_text(
                "product_id,width_value,width_confidence,height_confidence\nNX1,80,high,\n")
            data, phase7.DATA = phase7.DATA, Path(folder)
            try:
                self.assertEqual(phase7.levels_of("T", "bookcases"), {("NX1", "width"): "high"})
                self.assertEqual(phase7.levels_of("T", "monitors"), {})
            finally:
                phase7.DATA = data

    def test_a_product_the_key_knows_and_the_run_lacks_stops_the_report(self):
        with tempfile.TemporaryDirectory() as folder:
            key = self.key_file(folder, [("NX1", "width", "80"), ("NX2", "width", "90")])
            with self.assertRaises(SystemExit):
                phase7.graded("T", "bookcases", self.lines([("NX1", "width", "80", "80", "out", "")]), key)


class PagesReadBeforeABlock(unittest.TestCase):
    def test_a_page_the_run_read_is_loaded_again_though_its_site_blocked_us_later(self):
        import agreement_replay as replay
        from enrichment import steps
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / "page1.html").write_bytes(b"<html>the page we read</html>")
            shared = folder / "outcomes.csv"
            shared.write_text("product_id,url,file,http,result\nX,https://brand.com/a,page1.html,200,page\n")
            status = folder / "status.csv"   # later in the same run the site refused another page
            status.write_text("product_id,url,file,http,result\nX,https://brand.com/b,,403,blocked: 403\n")
            pages = steps.Pages(folder, [status], status, True, shared)
            self.assertEqual(pages.get("X", "https://brand.com/a", None), (None, "skipped: site blocked earlier"))
            replay.forget_blocks(pages)
            body, http = pages.get("X", "https://brand.com/a", None)
            self.assertEqual((body, http), (b"<html>the page we read</html>", "200"))
            self.assertEqual(pages.get("X", "https://brand.com/b", None)[0], None)   # a page never saved stays out
