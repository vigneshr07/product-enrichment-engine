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


class TestModelChoice(unittest.TestCase):
    def sent(self):
        reply = {"message": {"content": "{}"}, "prompt_eval_count": 1, "eval_count": 1}
        with mock.patch.object(llm, "_post", return_value=reply) as post:
            llm.ask("prompt")
        return post.call_args[0][1]   # the payload sent to Ollama

    def test_default_model_and_thinking_off(self):
        payload = self.sent()
        self.assertEqual(payload["model"], "qwen3:4b-instruct-2507-q4_K_M")
        self.assertIs(payload["think"], False)

    def test_use_model_changes_the_model_for_the_run(self):
        with mock.patch.object(llm, "MODEL", llm.MODEL):   # restored after the test
            llm.use_model("qwen3:8b-q4_K_M")
            self.assertEqual(self.sent()["model"], "qwen3:8b-q4_K_M")
            llm.use_model(None)                              # no --model: unchanged
            self.assertEqual(self.sent()["model"], "qwen3:8b-q4_K_M")

    def test_think_only_when_asked(self):
        with mock.patch.object(llm, "THINK", False), \
             mock.patch.object(llm, "TIMEOUT_SECONDS", llm.TIMEOUT_SECONDS), \
             mock.patch.object(llm, "CONTEXT_TOKENS", llm.CONTEXT_TOKENS):
            llm.use_model(None, think=True)
            self.assertIs(self.sent()["think"], True)
            self.assertEqual(self.sent()["options"]["num_ctx"], llm.THINK_CONTEXT_TOKENS)
            self.assertEqual(llm.TIMEOUT_SECONDS, llm.THINK_TIMEOUT_SECONDS)
            llm.use_model(None)
            self.assertIs(self.sent()["think"], False)


if __name__ == "__main__":
    unittest.main()
