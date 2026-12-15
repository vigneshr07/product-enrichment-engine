"""Pipeline logic tested with a FAKE model: canned answers, no Ollama, runs in a second."""

import csv
import tempfile
import unittest
from pathlib import Path

from enrichment import run as runner
from enrichment.checks import find_source, value_from_quote
from enrichment.categories.monitors.rules import port_from_quote
from enrichment.extract import process_row
from enrichment.llm import LLMError, LLMUnavailable
from enrichment.prompt import TEXT_FIELDS

IIYAMA = {"product_id": "p1", "name": "iiyama G-MASTER G2445HSU-B2", "brand": "iiyama",
          "model_number": "G2445HSU-B2",
          "description": 'The 24" G2445HSU monitor has an IPS panel, a 100Hz refresh rate '
                         "and 2x HDMI plus one DisplayPort input."}
DELL = {"product_id": "p2", "name": "DELL S2719DGF", "brand": "DELL",
        "model_number": "RY3VY", "description": ""}
RUN_INFO = {"run_id": "t", "model": "fake", "prompt_version": "p1"}


def answer(**fields):
    base = {f: {"quote": "", "value": ""} for f in TEXT_FIELDS}
    base["ports"] = fields.pop("ports", [])
    for f, (quote, value) in fields.items():
        base[f] = {"quote": quote, "value": value}
    return base


def fake(ans):
    return lambda prompt: {"answer": ans, "seconds": 0.1}


class TestChecks(unittest.TestCase):
    def test_source_is_the_column_holding_the_quote(self):
        self.assertEqual(find_source("100Hz refresh rate", IIYAMA), "description")
        self.assertEqual(find_source("G-MASTER", IIYAMA), "name")
        self.assertIsNone(find_source("144Hz", IIYAMA))

    def test_value_must_be_readable_from_quote(self):
        self.assertEqual(value_from_quote("refresh_rate", "165Hz", "144Hz, 165Hz OC"), 165)
        self.assertEqual(value_from_quote("resolution", "2560 x 1440", "2560x1440 QHD"), "2560x1440")
        self.assertEqual(value_from_quote("screen_size", "27", "a 27-inch screen"), 27.0)
        self.assertIsNone(value_from_quote("screen_size", '27"', 'the 24" G2445HSU'))  # real quote, wrong value

    def test_port_counts(self):
        self.assertTrue(port_from_quote("HDMI", 2, "2x HDMI"))
        self.assertTrue(port_from_quote("DP", 1, "one DisplayPort input"))
        self.assertFalse(port_from_quote("DP", 1, "DisplayPort input"))   # no count stated
        self.assertFalse(port_from_quote("HDMI", 2, "HDMI 2.0 input"))   # version, not a count
        self.assertFalse(port_from_quote("VGA", 1, "2x HDMI"))           # wrong type


class TestProcessRow(unittest.TestCase):
    def test_good_answer(self):
        out = process_row(IIYAMA, fake(answer(
            screen_size=('24" G2445HSU monitor', '24"'),
            refresh_rate=("a 100Hz refresh rate", "100Hz"),
            panel_type=("an IPS panel", "IPS"),
            ports=[{"quote": "2x HDMI", "type": "HDMI", "count": 2},
                   {"quote": "one DisplayPort input", "type": "DP", "count": 1},
                   {"quote": "", "type": "VGA", "count": None}])), RUN_INFO)
        self.assertEqual(out["overall_status"], "done")
        self.assertEqual(out["screen_size_value"], "24.0")
        self.assertEqual(out["refresh_rate_value"], "100")
        self.assertEqual(out["ports_value"], "HDMI:2; DP:1")
        self.assertEqual(out["ports_status"], "found")
        self.assertEqual(out["color_status"], "not_found")
        self.assertEqual(out["brand_value"], "iiyama")
        self.assertEqual(out["needs_review"], "false")   # not_found alone never flags

    def test_invented_quote_is_rejected(self):
        out = process_row(IIYAMA, fake(answer(refresh_rate=("144Hz refresh", "144Hz"))), RUN_INFO)
        self.assertEqual(out["refresh_rate_status"], "rejected")
        self.assertEqual(out["refresh_rate_reason"], "refresh_rate: quote not in text")   # D78
        self.assertEqual(out["refresh_rate_value"], "")
        self.assertEqual(out["needs_review"], "false")   # one rejected field alone: not flagged (VR, 2026-12-08)
        self.assertIn("refresh_rate: quote not in text", out["review_reason"])   # but still recorded

    def test_led_is_not_a_panel_type(self):
        row = dict(IIYAMA, description="A bright LED screen.")
        out = process_row(row, fake(answer(panel_type=("LED screen", "LED"))), RUN_INFO)
        self.assertEqual(out["panel_type_status"], "not_found")

    def test_non_color_words_are_rejected_as_color(self):
        row = dict(IIYAMA, description="Slim Metal Design in a black finish.")
        out = process_row(row, fake(answer(color=("Slim Metal Design", "Metal"))), RUN_INFO)
        self.assertEqual(out["color_status"], "rejected")
        out = process_row(row, fake(answer(color=("a black finish", "black"))), RUN_INFO)
        self.assertEqual(out["color_value"], "black")

    def test_zero_count_with_no_quote_is_ignored_and_noted(self):
        # was "rejected" until 2026-12-07; a 0 with no quote is now "not mentioned", never stored as 0
        out = process_row(IIYAMA, fake(answer(
            ports=[{"quote": "", "type": "DVI", "count": 0}])), RUN_INFO)
        self.assertEqual((out["ports_value"], out["ports_status"]), ("", "not_found"))
        self.assertIn("zero counts without quote ignored", out["review_reason"])
        self.assertEqual(out["needs_review"], "false")

    def test_type_without_count_is_partial(self):
        out = process_row(IIYAMA, fake(answer(
            ports=[{"quote": "one DisplayPort input", "type": "DP", "count": None}])), RUN_INFO)
        self.assertEqual(out["ports_status"], "partial")
        self.assertEqual(out["needs_review"], "true")

    def test_dell_code_is_not_decoded(self):
        # Decoding was dropped (decisions 2026-12-02): silent text stays not_found
        out = process_row(DELL, fake(answer()), RUN_INFO)
        self.assertEqual(out["screen_size_status"], "not_found")
        self.assertEqual(out["brand_value"], "Dell")

    def test_model_failure_is_an_error_row(self):
        def broken(prompt):
            raise LLMError("timed out after 120 s")
        out = process_row(IIYAMA, broken, RUN_INFO)
        self.assertEqual(out["overall_status"], "error")
        self.assertIn("timed out", out["error"])

    def test_wrong_shape_is_an_error_row(self):
        out = process_row(IIYAMA, fake({"screen_size": "24"}), RUN_INFO)
        self.assertEqual(out["overall_status"], "error")


class TestRun(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.input = self.dir / "in.csv"
        rows = [dict(IIYAMA, product_id=f"p{i}", gtin="") for i in range(1, 6)]
        rows.append(dict(IIYAMA, product_id="p3", gtin=""))        # duplicate
        rows.append(dict(IIYAMA, product_id="p6", name="", gtin=""))  # no name
        with open(self.input, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        self.calls = 0

    def ask(self, prompt):
        self.calls += 1
        return {"answer": answer(), "seconds": 0.1}

    def go(self, run_id="r", **kw):
        return runner.run(self.input, run_id, self.ask, "fake", out_dir=self.dir, quiet=True, **kw)

    def rows(self, path):
        with open(path, newline="") as f:
            return list(csv.DictReader(f))

    def test_full_run_skips_bad_rows(self):
        out = self.rows(self.go())
        self.assertEqual(len(out), 6)                     # 5 good + 1 no-name; duplicate not written
        self.assertEqual(self.calls, 5)                   # no-name row never reaches the model
        self.assertIn("duplicate", (self.dir / "r-report.txt").read_text())

    def test_resume_does_not_redo_or_duplicate(self):
        self.go(limit=2)                                  # "stopped" after 2
        self.calls = 0
        out = self.rows(self.go())
        self.assertEqual(self.calls, 3)                   # only the rest
        self.assertEqual(len(out), len({r["product_id"] for r in out}))

    def test_rerun_of_finished_run_does_nothing(self):
        self.go()
        self.calls = 0
        self.go()
        self.assertEqual(self.calls, 0)

    def test_broken_last_line_is_redone(self):
        path = self.go(limit=2)
        text = path.read_text()
        path.write_text(text[: len(text) - 40])           # cut mid-row, like a crash mid-write
        self.calls = 0
        out = self.rows(self.go())
        self.assertEqual(self.calls, 4)
        self.assertEqual(len(out), 6)

    def test_resume_refuses_a_file_with_other_columns(self):   # D78: a column was added
        path = self.go(limit=2)
        lines = path.read_text().replace("brand_reason,", "", 1)
        path.write_text(lines)
        with self.assertRaises(runner.ResumeError):
            self.go()

    def test_resume_refuses_a_different_prompt_version(self):
        self.go(limit=2)
        original = runner.PROMPT_VERSION
        runner.PROMPT_VERSION = original + "-changed"
        try:
            with self.assertRaises(runner.ResumeError):
                self.go()
        finally:
            runner.PROMPT_VERSION = original

    def test_replay_saved_answers_without_the_model(self):
        self.go("first")
        self.calls = 0
        saved = runner.SavedAnswers("first", out_dir=self.dir)
        out = self.rows(runner.run(self.input, "replay", saved, saved.model,
                                   out_dir=self.dir, quiet=True))
        self.assertEqual(self.calls, 0)                   # model never asked
        self.assertEqual(len(out), 6)

    def test_ollama_outage_stops_the_run_and_resume_finishes_it(self):
        # VR's break-it: Ollama stopped (Ctrl+C) in the middle of a run
        def down_after_two(prompt):
            self.calls += 1
            if self.calls > 2:
                raise LLMUnavailable("Ollama not reachable: connection refused")
            return {"answer": answer(), "seconds": 0.1}
        with self.assertRaises(LLMUnavailable):
            runner.run(self.input, "r", down_after_two, "fake", out_dir=self.dir, quiet=True)
        self.assertEqual(len(self.rows(self.dir / "r.csv")), 2)   # no error rows written
        self.calls = 0
        out = self.rows(self.go())                                 # Ollama back: resume
        self.assertEqual(self.calls, 3)
        self.assertEqual(sum(r["overall_status"] == "error" for r in out), 0)

    def test_old_outage_error_rows_are_retried_on_resume(self):
        def outage(prompt):
            raise LLMError("Ollama not reachable: connection refused")   # old behaviour
        runner.run(self.input, "r", outage, "fake", out_dir=self.dir, quiet=True)
        self.calls = 0
        out = self.rows(self.go())
        self.assertEqual(self.calls, 5)
        self.assertEqual(sum(r["overall_status"] == "error" for r in out), 0)

    def test_random_review_is_repeatable(self):
        picks = [runner.random_review(f"ic-{i}") for i in range(1000)]
        self.assertEqual(picks, [runner.random_review(f"ic-{i}") for i in range(1000)])
        self.assertTrue(70 < sum(picks) < 130)            # about 10%


if __name__ == "__main__":
    unittest.main()
