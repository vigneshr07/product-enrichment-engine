import unittest
from unittest import mock

from enrichment import llm


class TestContextGuard(unittest.TestCase):
    def reply(self, prompt_tokens, answer_tokens):
        return {"message": {"content": "{}"},
                "prompt_eval_count": prompt_tokens, "eval_count": answer_tokens}

    def test_cut_text_is_an_error_not_a_quiet_answer(self):
        # VR's break-it test: 475 + 310 tokens with a 300 limit
        with mock.patch.object(llm, "CONTEXT_TOKENS", 300), \
             mock.patch.object(llm, "_post", return_value=self.reply(475, 310)):
            with self.assertRaises(llm.LLMError):
                llm.ask("prompt")

    def test_normal_size_passes(self):
        with mock.patch.object(llm, "_post", return_value=self.reply(475, 310)):
            self.assertEqual(llm.ask("prompt")["answer"], {})


if __name__ == "__main__":
    unittest.main()
