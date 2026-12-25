import http.client
import unittest
from unittest.mock import MagicMock, patch

from enrichment import library_fetch
from enrichment.library_fetch import classify


class Fetch(unittest.TestCase):
    def test_a_download_that_stops_half_way_is_a_failed_page_not_a_crash(self):
        response = MagicMock()
        response.__enter__.return_value.read.side_effect = http.client.IncompleteRead(b"half", 100)
        with patch.object(library_fetch.urllib.request, "urlopen", return_value=response):
            self.assertEqual(library_fetch.fetch("https://a.example", None),
                             ("failed: connection dropped (IncompleteRead)", "https://a.example", b""))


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
