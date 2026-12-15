"""Code tests for the scorer, on tiny made-up answers (no golden set needed)."""

import unittest

from enrichment.normalize import FIELDS
import csv
import tempfile
from pathlib import Path

from enrichment.score import calibration, page_matches, score, summarize, wilson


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

    def test_headline_leaves_brand_out(self):   # D78
        answers = {"p1": answer(brand="Dell", screen_size=23.8)}
        table = summarize(score([output("p1", brand=("Dell", "found"))], answers))
        self.assertEqual(table["EXTRACTED"]["coverage"], 0)     # nothing extracted
        self.assertEqual(table["OVERALL"]["coverage"], 0.5)     # brand alone lifts the old average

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
        self.assertNotIn("ports:DVI", got)  # DVI:0 = has none: not scored (VR, 2026-12-15)

    def test_skipped_when_answer_key_empty(self):
        fields = {d["field"] for d in score([output("p1")], self.answers)}
        self.assertNotIn("color", fields)


if __name__ == "__main__":
    unittest.main()


class PageMatches(unittest.TestCase):
    """Wrong-product check: a product filled from another product's library page."""

    def setUp(self):
        folder = tempfile.mkdtemp()
        self.urls = Path(folder) / "urls.csv"
        with self.urls.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["product_id", "url"])
            writer.writerows([["p1", "https://a/p1.pdf"], ["p2", "https://a/p2.pdf"],
                              ["p3", "https://a/same.pdf"], ["p4", "https://a/same.pdf"],
                              ["sib-x", "https://a/x.pdf"]])

    def check(self, rows):
        return page_matches(rows, self.urls)

    def test_own_page(self):
        rows = [{"product_id": "p1", "review_reason": "page: library match on ABC1: p1"}]
        self.assertEqual(self.check(rows), ([("p1", "p1")], []))

    def test_sibling_page_is_wrong(self):
        rows = [{"product_id": "p1", "review_reason": "ports: rejected; page: library match on ABC1: sib-x; random 10%"}]
        self.assertEqual(self.check(rows), ([], [("p1", "sib-x")]))

    def test_other_golden_product_is_wrong(self):
        rows = [{"product_id": "p1", "review_reason": "library match on ABC1: p2"}]
        self.assertEqual(self.check(rows), ([], [("p1", "p2")]))

    def test_same_document_counts_as_own(self):
        rows = [{"product_id": "p4", "review_reason": "library match on T34: p3"}]
        self.assertEqual(self.check(rows), ([("p4", "p3")], []))

    def test_semicolon_not_part_of_id(self):
        rows = [{"product_id": "p1", "review_reason": "library match on ABC1: p1; possible match: p2 (0.71)"}]
        self.assertEqual(self.check(rows), ([("p1", "p1")], []))

    def test_no_page_used(self):
        rows = [{"product_id": "p1", "review_reason": "page: model name ABC1 not in any page head"}]
        self.assertEqual(self.check(rows), ([], []))


class Calibration(unittest.TestCase):
    def test_accuracy_per_level(self):
        details = [{"product_id": "p1", "field": "screen_size", "outcome": "right"},
                   {"product_id": "p1", "field": "ports:HDMI", "outcome": "wrong"},
                   {"product_id": "p1", "field": "ports:DP", "outcome": "right"},
                   {"product_id": "p1", "field": "color", "outcome": "not_found"}]
        rows = [{"product_id": "p1", "screen_size_confidence": "high", "ports_confidence": "medium"}]
        table = calibration(details, rows)
        self.assertEqual((table["high"]["filled"], table["high"]["right"]), (1, 1))
        self.assertEqual((table["medium"]["filled"], table["medium"]["wrong"]), (2, 1))
        self.assertNotIn("none", table)

    def test_wilson_is_wide_for_few_values(self):
        low, high = wilson(9, 9)
        self.assertLess(low, 0.75)
        self.assertEqual(high, 1.0)
