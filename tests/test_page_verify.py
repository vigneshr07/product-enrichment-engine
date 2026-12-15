"""Page checks on a downloaded candidate (enrichment/page_verify.py). No network."""

import unittest

from enrichment.page_verify import check

ROW = {"name": "ASUS VA279HAE 27 inch monitor", "model_number": "90LM0790-B01"}
ICECAT = {"data": {"FeaturesGroups": [{"Features": [
    {"Feature": {"Name": {"Value": "Display diagonal"}}, "PresentationValue": '68.6 cm (27")'},
    {"Feature": {"Name": {"Value": "Refresh rate"}}, "PresentationValue": "60 Hz"},
]}]}}
SPECS = "Size 27 inch, 60 Hz, 5 ms, 300 cd/m², 1920 x 1080, 4.1 kg, 18 W"


def page(title, body):
    return f"<html><head><title>{title}</title></head><body>{body}</body></html>".encode()


class VerifyTest(unittest.TestCase):
    def test_usable(self):
        self.assertEqual(check(ROW, page("VA279HAE | ASUS", SPECS), ICECAT)[3], "usable")

    def test_sibling_page_rejected(self):
        self.assertEqual(check(ROW, page("VA279HAEL | ASUS", SPECS), ICECAT)[3], "rejected: not our product")

    def test_javascript_shell_needs_browser(self):
        self.assertEqual(check(ROW, page("VA279HAE | ASUS", "Loading..."), ICECAT)[3], "needs browser")

    def test_full_page_without_specs_is_too_few_specs(self):
        # a support or download page: lots of text, no spec table (2026-12-15)
        text = "Download the driver and the user manual for your monitor. " * 80
        self.assertEqual(check(ROW, page("VA279HAE | ASUS", text), ICECAT)[3], "too few specs")

    def test_icecat_copy_rejected(self):
        body = SPECS + ' Display diagonal: 68.6 cm (27") Refresh rate: 60 Hz'
        self.assertEqual(check(ROW, page("VA279HAE | shop", body), ICECAT)[3], "rejected: Icecat copy")

    def test_several_models_rejected(self):
        result = check(ROW, page("VA279HAE, VA279HAEL and VA249HE", SPECS), ICECAT)[3]
        self.assertEqual(result, "rejected: several models")
