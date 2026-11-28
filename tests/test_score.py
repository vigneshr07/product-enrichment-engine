"""Code tests for the scorer, on tiny made-up answers (no golden set needed)."""

import unittest

from enrichment.normalize import FIELDS
from enrichment.score import score, summarize


def answer(**values):
    row = {f: None for f in FIELDS}
    row.update(values)
    return row


def output(pid, **fields):
    row = {"product_id": pid}
    for f in FIELDS:
        value, status = fields.get(f, ("", "not_found"))
        row[f"{f}_value"], row[f"{f}_status"] = value, status
    return row


class Scorer(unittest.TestCase):
    answers = {"p1": answer(screen_size=23.8, refresh_rate=144, ports={"HDMI": 2, "DVI": 0})}

    def outcomes(self, out):
        return {d["field"]: (d["outcome"], d["error_type"]) for d in score([out], self.answers)}

    def test_all_not_found_scores_zero(self):
        table = summarize(score([output("p1")], self.answers))
        self.assertEqual(table["OVERALL"]["coverage"], 0)
        self.assertEqual(table["OVERALL"]["hallucination"], 0)

    def test_right_wrong_and_near_miss(self):
        got = self.outcomes(output("p1", screen_size=("24.0", "found"), refresh_rate=("144", "found")))
        self.assertEqual(got["screen_size"], ("wrong", "near_miss"))  # marketing rounding
        self.assertEqual(got["refresh_rate"], ("right", ""))

    def test_rejected_is_counted_separately(self):
        got = self.outcomes(output("p1", refresh_rate=("", "rejected")))
        self.assertEqual(got["refresh_rate"][0], "rejected")

    def test_ports_scored_per_type(self):
        got = self.outcomes(output("p1", ports=("HDMI:2", "found")))
        self.assertEqual(got["ports:HDMI"][0], "right")
        self.assertEqual(got["ports:DVI"][0], "not_found")  # DVI:0 not stated

    def test_skipped_when_answer_key_empty(self):
        fields = {d["field"] for d in score([output("p1")], self.answers)}
        self.assertNotIn("color", fields)


if __name__ == "__main__":
    unittest.main()
