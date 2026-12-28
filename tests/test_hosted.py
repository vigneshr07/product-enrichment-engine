"""Phase 7: the paid-model client and the hosted judge. A fake model: no network, no money."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from enrichment import hosted
from enrichment import hosted_judge as hj
from enrichment.extract import TEXT_FIELDS


def reply(answer, stop_reason="end_turn", tokens_in=1000, tokens_out=200):
    text = answer if isinstance(answer, str) else json.dumps(answer)
    return SimpleNamespace(stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=text)],
                           usage=SimpleNamespace(input_tokens=tokens_in, output_tokens=tokens_out,
                                                 cache_creation_input_tokens=0, cache_read_input_tokens=0),
                           _request_id="req_test")


class FakeClient:
    """Stands in for anthropic.Anthropic: counts tokens and answers with what the test gives it."""

    def __init__(self, response=None, prompt_tokens=1000):
        self.response, self.prompt_tokens, self.created, self.counted = response, prompt_tokens, [], 0
        self.messages = self

    def count_tokens(self, **kwargs):
        self.counted += 1
        return SimpleNamespace(input_tokens=self.prompt_tokens)

    def create(self, **kwargs):
        self.created.append(kwargs)
        return self.response


class WithLedger(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.ledger = hosted.Ledger(Path(self.folder.name) / "spend.jsonl", limit=18.0)
        self.said = []

    def client(self, response=None, prompt_tokens=1000):
        fake = FakeClient(response, prompt_tokens)
        return fake, hosted.Hosted(fake, self.ledger, say=self.said.append)


class Cost(unittest.TestCase):
    def test_price_per_million_tokens(self):
        self.assertAlmostEqual(hosted.cost(hosted.OPUS, 1_000_000, 1_000_000), 24.00)
        self.assertAlmostEqual(hosted.cost(hosted.SONNET, 1_000_000, 1_000_000), 12.00)
        self.assertAlmostEqual(hosted.cost(hosted.HAIKU, 50_000, 1_000), 0.0055)

    def test_the_small_model_costs_more_on_a_long_prompt(self):
        self.assertAlmostEqual(hosted.cost(hosted.HAIKU, 200_000, 0), 0.10)   # 0.50 per million, not 0.10

    def test_worst_case_counts_every_allowed_output_token(self):
        self.assertAlmostEqual(hosted.worst_case(hosted.OPUS, 50_000, 16_000), 0.20 + 0.32)

    def test_a_model_with_no_known_price_is_refused(self):
        with self.assertRaises(hosted.HostedError):
            hosted.cost("some-new-model", 1, 1)


class SpendGuard(WithLedger):
    def test_a_call_that_could_pass_the_limit_is_not_made(self):
        self.ledger.record({"cost": 17.90})
        fake, model = self.client(reply({"fields": []}), prompt_tokens=50_000)
        with self.assertRaises(hosted.SpendStop):
            model.ask(hosted.OPUS, "s", "u", {})
        self.assertEqual(fake.created, [])                 # the model was never called
        self.assertAlmostEqual(self.ledger.spent(), 17.90)  # and nothing was added

    def test_the_stop_uses_the_worst_case_not_the_likely_cost(self):
        self.ledger.record({"cost": 17.60})   # 0.40 left; worst case of this call is 0.52
        fake, model = self.client(reply({"fields": []}), prompt_tokens=50_000)
        with self.assertRaises(hosted.SpendStop):
            model.ask(hosted.OPUS, "s", "u", {})

    def test_a_call_is_recorded_with_its_real_cost(self):
        fake, model = self.client(reply({"ok": 1}, tokens_in=10_000, tokens_out=1_000))
        got = model.ask(hosted.OPUS, "s", "u", {"type": "object"}, purpose="test")
        self.assertEqual(got["answer"], {"ok": 1})
        self.assertAlmostEqual(got["cost"], 0.04 + 0.02)
        self.assertAlmostEqual(self.ledger.spent(), 0.06)
        self.assertEqual(self.ledger.lines()[0]["purpose"], "test")
        self.assertIn("spent so far $0.0600 of $18.00", self.said[0])

    def test_the_request_asks_for_the_shape_and_sets_no_temperature(self):
        fake, model = self.client(reply({"ok": 1}))
        model.ask(hosted.SONNET, "sys", "user", {"type": "object"})
        sent = fake.created[0]
        self.assertEqual(sent["output_config"]["format"], {"type": "json_schema", "schema": {"type": "object"}})
        self.assertEqual(sent["model"], hosted.SONNET)
        self.assertNotIn("temperature", sent)
        self.assertNotIn("thinking", sent)

    def test_dry_mode_counts_and_spends_nothing(self):
        fake, model = self.client(prompt_tokens=50_000)
        got = model.estimate(hosted.OPUS, "s", "u")
        self.assertEqual((got["prompt_tokens"], fake.created), (50_000, []))
        self.assertAlmostEqual(got["worst_case"], 0.52)
        self.assertEqual(self.ledger.lines(), [])


class NoAnswer(WithLedger):
    def test_a_declined_request_is_no_answer_and_is_still_paid_for(self):
        fake, model = self.client(reply("", stop_reason="refusal", tokens_in=1000, tokens_out=0))
        got = model.ask(hosted.OPUS, "s", "u", {})
        self.assertIsNone(got["answer"])
        self.assertIn("refusal", got["problem"])
        self.assertEqual(len(self.ledger.lines()), 1)

    def test_an_answer_that_missed_the_shape_is_no_answer(self):
        fake, model = self.client(reply("{}", stop_reason="schema_enforcement_failed"))
        self.assertIsNone(model.ask(hosted.OPUS, "s", "u", {})["answer"])

    def test_broken_json_is_no_answer(self):
        fake, model = self.client(reply("{not json"))
        got = model.ask(hosted.OPUS, "s", "u", {})
        self.assertEqual((got["answer"], got["problem"]), (None, "the answer is not valid JSON"))


class Key(unittest.TestCase):
    def test_the_key_comes_from_the_environment_first(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "from-env"}):
            self.assertEqual(hosted.api_key(), "from-env")


# ---------- the judge ----------

ROW = {"product_id": "T1", "name": "Dell UltraSharp U2717D 27 inch monitor", "brand": "Dell", "model_number": "U2717D"}
TEXT = "Dell UltraSharp U2717D. Diagonal: 27 inch. Also sold as U2417D with a diagonal of 24 inch."
PAGES = [{"id": "P1", "url": "https://www.dell.com/u2717d", "site": "www.dell.com", "kind": "brand site",
          "copy": False, "text": TEXT, "read": {"screen_size_value": "24.0", "screen_size_evidence": "24 inch"}}]


def claim(**changes):
    base = {"field": "screen_size", "verdict": "value", "page": "P1", "quote": "Diagonal: 27 inch",
            "value": "27 inch", "proof": "Dell UltraSharp U2717D", "why": "the page names our model"}
    return {"fields": [{**base, **changes}]}


class JudgeChecks(unittest.TestCase):
    def check(self, answer):
        return hj.check_claims(answer, ROW, PAGES)["screen_size"]

    def test_a_claim_that_passes_every_check_is_accepted_in_our_own_words(self):
        got = self.check(claim())
        self.assertEqual((got["status"], got["value"], got["kind"]), (hj.ACCEPTED, "27.0", "brand site"))

    def test_a_quote_that_is_not_on_the_page_is_rejected(self):
        got = self.check(claim(quote="Diagonal: 32 inch", value="32 inch"))
        self.assertEqual((got["status"], got["reason"], got["value"]), (hj.REJECTED, "quote not on the page", ""))

    def test_a_value_that_does_not_follow_from_its_quote_is_rejected(self):
        got = self.check(claim(quote="Diagonal: 27 inch", value="24 inch"))
        self.assertEqual((got["status"], got["value"]), (hj.REJECTED, ""))

    def test_a_number_written_in_words_is_kept_for_a_person(self):
        pages = [{**PAGES[0], "text": "Dell UltraSharp U2717D. The screen is twenty-seven inches across."}]
        answer = claim(quote="The screen is twenty-seven inches across", value="27 inch")
        got = hj.check_claims(answer, ROW, pages)["screen_size"]
        self.assertEqual((got["status"], got["value"]), (hj.UNREAD, "27.0"))
        self.assertTrue(got["reason"])

    def test_a_quote_that_states_another_value_still_rejects_the_claim(self):
        got = self.check(claim(quote="a diagonal of 24 inch", value="27 inch"))
        self.assertEqual((got["status"], got["value"]), (hj.REJECTED, ""))

    def test_a_value_we_cannot_store_is_rejected_even_when_its_quote_is_on_the_page(self):
        got = self.check(claim(quote="Dell UltraSharp U2717D", value="quite large"))
        self.assertEqual((got["status"], got["value"]), (hj.REJECTED, ""))

    def test_a_number_the_quote_does_not_state_is_not_kept_for_a_person(self):
        got = self.check(claim(quote="Dell UltraSharp U2717D", value="27 inch"))
        self.assertEqual((got["status"], got["value"]), (hj.REJECTED, ""))

    def test_a_measure_without_a_unit_is_not_kept_for_a_person(self):
        pages = [{**PAGES[0], "text": "Dell UltraSharp U2717D. The screen is twenty-seven across."}]
        got = hj.check_claims(claim(quote="The screen is twenty-seven across", value="27"), ROW, pages)["screen_size"]
        self.assertEqual(got["status"], hj.REJECTED)

    def test_our_converter_taking_another_number_than_the_judge_named_rejects_the_claim(self):
        # the reader's check can pull a different number out of a size string than the one the judge meant
        with patch.object(hj, "_checked_value", return_value=("32.0", "")):
            got = self.check(claim())
        self.assertEqual((got["status"], got["value"]), (hj.REJECTED, ""))
        self.assertIn("32.0", got["reason"])

    def test_a_quote_cut_out_of_a_longer_number_is_rejected(self):
        pages = [{**PAGES[0], "text": "Dell UltraSharp U2717D. The wall is 127 inch wide."}]
        got = hj.check_claims(claim(quote="27 inch", value="27 inch"), ROW, pages)["screen_size"]
        self.assertEqual((got["status"], got["reason"]), (hj.REJECTED, "the quote is cut out of a longer number on the page"))

    def test_a_quote_that_also_stands_alone_on_the_page_is_not_cut_out_of_a_number(self):
        pages = [{**PAGES[0], "text": "Dell UltraSharp U2717D. The wall is 127 inch wide. Diagonal: 27 inch."}]
        got = hj.check_claims(claim(quote="27 inch", value="27 inch"), ROW, pages)["screen_size"]
        self.assertEqual(got["status"], hj.ACCEPTED)

    def test_proof_that_says_nothing_about_our_product_keeps_the_value_for_a_person(self):
        for proof in (".", "Also sold as"):
            got = self.check(claim(proof=proof))
            self.assertEqual((got["status"], got["value"]), (hj.UNPROVEN, "27.0"), proof)

    def test_a_field_answered_twice_is_cannot_tell(self):
        answer = {"fields": claim()["fields"] + claim(quote="a diagonal of 24 inch", value="24 inch")["fields"]}
        got = hj.check_claims(answer, ROW, PAGES)["screen_size"]
        self.assertEqual((got["status"], got["reason"]), (hj.CANNOT_TELL, "the judge answered this field twice"))

    def test_the_claim_carries_our_own_exact_product_check_of_its_page(self):
        self.assertFalse(self.check(claim())["exact"])
        pages = [{**PAGES[0], "exact": True}]
        self.assertTrue(hj.check_claims(claim(), ROW, pages)["screen_size"]["exact"])

    def test_a_page_we_do_not_hold_is_rejected(self):
        got = self.check(claim(page="P9"))
        self.assertEqual((got["status"], got["reason"]), (hj.REJECTED, "names a page we do not hold"))

    def test_proof_that_is_not_on_the_page_keeps_the_value_for_a_person(self):
        got = self.check(claim(proof="This is surely the U2717D"))
        self.assertEqual((got["status"], got["value"]), (hj.UNPROVEN, "27.0"))

    def test_no_proof_at_all_is_unproven_too(self):
        self.assertEqual(self.check(claim(proof=""))["status"], hj.UNPROVEN)

    def test_cannot_tell_stays_blank(self):
        got = self.check(claim(verdict="cannot_tell", page="", quote="", value="", proof="", why="sizes mixed"))
        self.assertEqual((got["status"], got["value"], got["why"]), (hj.CANNOT_TELL, "", "sizes mixed"))

    def test_no_answer_leaves_every_field_cannot_tell(self):
        got = hj.check_claims(None, ROW, PAGES)
        self.assertEqual(set(got), set(TEXT_FIELDS))
        self.assertTrue(all(c["status"] == hj.CANNOT_TELL for c in got.values()))

    def test_a_field_the_model_skipped_is_cannot_tell(self):
        got = hj.check_claims(claim(), ROW, PAGES)
        self.assertEqual(got["color"]["reason"], "no answer for this field")

    def test_a_field_we_did_not_ask_for_is_ignored(self):
        got = hj.check_claims({"fields": [{"field": "price", "verdict": "value"}]}, ROW, PAGES)
        self.assertNotIn("price", got)


class JudgeRequest(unittest.TestCase):
    def test_the_request_carries_the_product_the_fields_the_candidates_and_the_page_text(self):
        system, user = hj.build_request(ROW, {"screen_size_value": "24.0"}, PAGES)
        self.assertIn("Never answer from memory", system)
        for part in ("Dell UltraSharp U2717D 27 inch monitor", "- screen_size:", "P1 (www.dell.com): screen_size = 24.0",
                     "WHAT OUR RULE PICKED: screen_size = 24.0", TEXT, "the brand's own site"):
            self.assertIn(part, user)

    def test_the_answer_shape_names_every_text_field_and_nothing_else(self):
        item = hj.schema()["properties"]["fields"]["items"]
        self.assertEqual(item["properties"]["field"]["enum"], list(TEXT_FIELDS))
        self.assertEqual(item["additionalProperties"], False)
        self.assertEqual(set(item["required"]), set(item["properties"]))

    def test_pages_get_ids_in_order_and_a_copy_is_marked(self):
        read = [({"url": "https://a.com/x", "kind": "other", "text": "t1"}, {}),
                ({"url": "https://b.com/y", "kind": "other", "text": "t2", "copy": True}, {})]
        pages = hj.pages_for(read, lambda url: url.split("/")[2])
        self.assertEqual([(p["id"], p["site"], p["copy"]) for p in pages], [("P1", "a.com", False), ("P2", "b.com", True)])

    def test_one_call_judges_and_checks(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        fake = FakeClient(reply(claim()))
        model = hosted.Hosted(fake, hosted.Ledger(Path(folder.name) / "s.jsonl"), say=lambda _: None)
        checked, facts = hj.judge(model, hosted.OPUS, ROW, {}, PAGES)
        self.assertEqual(checked["screen_size"]["status"], hj.ACCEPTED)
        self.assertEqual(len(fake.created), 1)
        self.assertGreater(facts["cost"], 0)


if __name__ == "__main__":
    unittest.main()
