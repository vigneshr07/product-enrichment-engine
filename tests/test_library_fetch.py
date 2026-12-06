import unittest

from enrichment.library_fetch import classify


class ClassifyTest(unittest.TestCase):
    def test_blocked_codes(self):
        self.assertEqual(classify(403, b"", 0)[0], "blocked")
        self.assertEqual(classify(429, b"", 0)[0], "blocked")

    def test_timeout_is_blocked(self):
        self.assertEqual(classify("failed: timed out", b"", 0)[0], "blocked")

    def test_gone_is_not_found(self):
        self.assertEqual(classify(404, b"", 0)[0], "not-found")

    def test_page_without_specs_is_not_found(self):
        status, reason = classify(200, b"<html>shell</html>", 1)
        self.assertEqual(status, "not-found")
        self.assertIn("JavaScript", reason)

    def test_page_with_specs_is_found(self):
        self.assertEqual(classify(200, b"%PDF-...", 5)[0], "found")


if __name__ == "__main__":
    unittest.main()
