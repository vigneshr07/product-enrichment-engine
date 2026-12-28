"""Phase 7: the release rule. Pure code: no model, no network."""

import unittest
from unittest.mock import patch

from enrichment import agreement, release
from enrichment.release import BLANK, OUT, REVIEW


def agree(sites_for=1, sites_against=0, brand_against=False):
    return {"sites_for": [f"s{i}" for i in range(sites_for)], "sites_against": [f"a{i}" for i in range(sites_against)],
            "brand_against": brand_against, "against_values": [],
            "tier": agreement.tier(sites_for, sites_against, brand_against)}


def claim(status, value="70", kind="other", copy=False, reason="", exact=True):
    return {"status": status, "value": value if status in ("accepted", "unproven") else "", "kind": kind,
            "copy": copy, "reason": reason, "exact": exact}


def never(_):
    raise AssertionError("no recount expected")


class Trusted(unittest.TestCase):
    def test_three_sites_go_out_with_no_judge(self):
        got = release.decide("70", "page", agree(3), None, never)
        self.assertEqual((got["value"], got["route"]), ("70", OUT))

    def test_three_sites_stay_out_when_the_judge_gives_another_value_but_it_is_noted(self):
        got = release.decide("70", "page", agree(3), claim("accepted", "72"), never)
        self.assertEqual((got["value"], got["route"]), ("70", OUT))
        self.assertIn("72", got["note"])

    def test_three_sites_with_the_brand_against_are_not_released(self):
        got = release.decide("70", "page", agree(3, 1, brand_against=True), None, never)
        self.assertEqual(got["route"], REVIEW)

    def test_three_sites_are_held_back_when_the_judge_reads_another_value_on_the_brands_page(self):
        got = release.decide("70", "page", agree(3), claim("accepted", "65.5", kind=agreement.BRAND), never)
        self.assertEqual((got["value"], got["route"]), ("70", REVIEW))
        self.assertIn("65.5", got["note"])

    def test_the_same_value_written_another_way_is_no_dispute(self):
        same = lambda a, b: float(a) == float(b)   # noqa: E731
        got = release.decide("70", "page", agree(3), claim("accepted", "70.0", kind=agreement.BRAND), never, same=same)
        self.assertEqual((got["route"], got["note"]), (OUT, ""))

    def test_a_trusted_field_is_not_open(self):
        self.assertFalse(release.is_open("70", agree(3)))
        self.assertTrue(release.is_open("70", agree(2)))
        self.assertTrue(release.is_open("", None))
        self.assertFalse(release.is_open("2", agree(1), counts=True))


class Judge(unittest.TestCase):
    def test_the_judge_alone_releases_nothing(self):
        got = release.decide("68", "page", agree(1, 2), claim("accepted", "70"), lambda v: agree(1, 2))
        self.assertEqual((got["value"], got["route"]), ("70", REVIEW))

    def test_the_judges_value_goes_out_when_three_sites_give_it(self):
        got = release.decide("68", "page", agree(1, 3), claim("accepted", "70"), lambda v: agree(3, 1))
        self.assertEqual((got["value"], got["route"]), ("70", OUT))

    def test_the_brands_own_page_goes_out_when_no_page_is_against(self):
        got = release.decide("", "", None, claim("accepted", "70", kind=agreement.BRAND), lambda v: agree(1, 0))
        self.assertEqual((got["value"], got["route"]), ("70", OUT))

    def test_a_brand_page_our_own_check_does_not_call_the_exact_product_never_goes_out_alone(self):
        got = release.decide("", "", None, claim("accepted", "70", kind=agreement.BRAND, exact=False), lambda v: agree(1, 0))
        self.assertEqual((got["value"], got["route"]), ("70", REVIEW))

    def test_the_brands_own_page_with_a_page_against_goes_to_a_person(self):
        got = release.decide("", "", None, claim("accepted", "70", kind=agreement.BRAND), lambda v: agree(1, 1))
        self.assertEqual(got["route"], REVIEW)

    def test_a_saved_copy_of_the_brands_page_never_goes_out_alone(self):
        got = release.decide("", "", None, claim("accepted", "70", kind=agreement.BRAND, copy=True), lambda v: agree(1, 0))
        self.assertEqual(got["route"], REVIEW)

    def test_a_value_without_proof_goes_to_a_person_even_on_the_brand_page(self):
        got = release.decide("", "", None, claim("unproven", "70", kind=agreement.BRAND), never)
        self.assertEqual((got["value"], got["route"]), ("70", REVIEW))

    def test_a_value_our_code_could_not_re_read_goes_to_a_person_never_out(self):
        unread = {"status": "unread", "value": "10", "kind": agreement.BRAND, "copy": False, "reason": "value not supported by quote"}
        got = release.decide("9", "page", agree(1, 1), unread, never)
        self.assertEqual((got["value"], got["route"]), ("10", REVIEW))
        self.assertIn("not supported", got["note"])

    def test_cannot_tell_blanks_our_value(self):
        got = release.decide("120", "page", agree(1, 1), claim("cannot tell"), never)
        self.assertEqual((got["value"], got["route"]), ("", BLANK))

    def test_a_claim_that_failed_our_checks_blanks_and_says_why(self):
        got = release.decide("120", "page", agree(2), claim("rejected", reason="quote not on the page"), never)
        self.assertEqual(got["route"], BLANK)
        self.assertIn("quote not on the page", got["note"])

    def test_no_judge_answer_keeps_our_value_for_a_person(self):
        got = release.decide("120", "page", agree(2), None, never)
        self.assertEqual((got["value"], got["route"]), ("120", REVIEW))
        self.assertEqual(release.decide("", "", None, None, never)["route"], BLANK)

    def test_a_value_only_the_sellers_title_states_goes_to_a_person(self):
        got = release.decide("5", "name", agree(0), claim("cannot tell"), never)
        self.assertEqual((got["value"], got["route"]), ("5", REVIEW))
        with patch.object(release, "KEEP_TITLE_VALUE", False):
            self.assertEqual(release.decide("5", "name", agree(0), claim("cannot tell"), never)["route"], BLANK)


class Counts(unittest.TestCase):
    def test_port_counts_always_go_to_a_person(self):
        got = release.decide("HDMI:2", "page", agree(5), claim("accepted", "HDMI:2", kind=agreement.BRAND), never, counts=True)
        self.assertEqual((got["value"], got["route"]), ("HDMI:2", REVIEW))
        self.assertEqual(release.decide("", "", None, None, never, counts=True)["route"], BLANK)


if __name__ == "__main__":
    unittest.main()
