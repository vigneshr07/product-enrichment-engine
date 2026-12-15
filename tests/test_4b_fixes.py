"""Phase 4b extraction fixes: D60 ("up to" resolution) and D61 (dimension order).

Run: uv run python -m unittest discover tests -v
"""

import unittest

from enrichment import normalize as n
from enrichment.category import CATEGORY


class DimensionOrder(unittest.TestCase):   # D61
    def test_philips_width_depth_height_is_reordered(self):
        self.assertEqual(n.normalize("dimensions", "806.1 x 114.7 x 356.5 mm"), (80.6, 35.6, 11.5))

    def test_already_in_order_is_unchanged(self):
        self.assertEqual(n.normalize("dimensions", "540 x 323 x 65 mm"), (54.0, 32.3, 6.5))

    def test_depth_first(self):
        self.assertEqual(n.normalize("dimensions", "5.3 x 61.1 x 36.6"), (61.1, 36.6, 5.3))

    def test_still_needs_three(self):
        self.assertIsNone(n.normalize("dimensions", "540 mm x 323 mm"))


class UpToResolution(unittest.TestCase):   # D60
    def check(self, quote):
        return CATEGORY.rules.quote_check("resolution", "3840x2160", quote)

    def test_up_to_is_rejected(self):
        self.assertEqual(self.check("up to 4K UHD resolution")[0], "rejected")
        self.assertEqual(self.check("Supports resolutions Up To 3840 x 2160")[0], "rejected")

    def test_plain_resolution_passes(self):
        self.assertIsNone(self.check("Native resolution 3840 x 2160"))

    def test_other_fields_untouched(self):   # "up to 165Hz" is a real refresh rate
        self.assertIsNone(CATEGORY.rules.quote_check("refresh_rate", "165", "up to 165Hz"))



class ScreenSizeFixes(unittest.TestCase):   # 4b, VR 2026-12-15
    def test_dash_in(self):
        self.assertEqual(n.normalize("screen_size", "23.8-in"), 23.8)
        self.assertEqual(n.normalize("screen_size", "23.8 in"), 23.8)

    def test_chinese_inch_units(self):
        self.assertEqual(n.normalize("screen_size", "19 吋 / 48.1 公分"), 19.0)
        self.assertEqual(n.normalize("screen_size", "25 英寸 （63.4 厘米）"), 25.0)

    def test_plausible_range(self):
        check = CATEGORY.rules.value_check
        self.assertEqual(check("screen_size", "102", "102 inch", 102.0, "")[0], "rejected")
        self.assertEqual(check("screen_size", "8", "8 inch", 8.0, "")[0], "rejected")
        self.assertIsNone(check("screen_size", "65", "65 inch", 65.0, ""))

    def test_inside_a_word_is_not_inches(self):   # "in" must stand alone
        self.assertIsNone(n.normalize("screen_size", "27 index"))


class ColorDepth(unittest.TestCase):   # fix 5: already rejected, kept that way
    def test_color_depth_is_not_a_color(self):
        self.assertEqual(CATEGORY.rules.quote_check("color", "16.7M", "Colors: 16.7M")[0], "rejected")
        self.assertEqual(CATEGORY.rules.quote_check("color", "1.07 billion", "1.07 billion colors")[0], "rejected")


class QuoteMatch(unittest.TestCase):   # 4b, VR 2026-12-15: changes A and B
    def test_colon_counts_as_a_separator(self):
        from enrichment.evidence import evidence_found
        self.assertTrue(evidence_found("Case Color: Raven black", "Case Color\nRaven black\nDimensions"))
        self.assertTrue(evidence_found("• 面板尺寸 : 19 吋", "面板尺寸 19 吋 / 48.1 公分"))

    def test_words_and_numbers_still_must_match(self):
        from enrichment.evidence import evidence_found
        self.assertFalse(evidence_found("Case Color: Storm grey", "Case Color\nRaven black"))
        self.assertFalse(evidence_found("Diagonal 24", "Diagonal 21.5\""))

    def test_inch_mark_is_not_ignored(self):
        from enrichment.evidence import evidence_found
        self.assertFalse(evidence_found('27"', "27 inch class"))

    def test_quote_runs_on_to_its_unit(self):
        from enrichment.evidence import extended_quote
        page = 'Design 3-side borderless Diagonal 21.5", 54.6cm Panel IPS'
        self.assertEqual(extended_quote("Diagonal 21.5", page), 'Diagonal 21.5"')

    def test_run_on_stops_at_line_break_and_length(self):
        from enrichment.evidence import extended_quote
        self.assertEqual(extended_quote("Diagonal 21.5", "Diagonal 21.5\n54.6 cm"), "Diagonal 21.5")
        self.assertEqual(len(extended_quote("Size 27", "Size 27 " + "x" * 40)), len("Size 27") + 12)

    def test_iiyama_value_now_supported(self):
        from enrichment.checks import value_from_quote
        from enrichment.evidence import extended_quote
        page = 'Diagonal 21.5", 54.6cm Panel IPS'
        self.assertIsNone(value_from_quote("screen_size", '21.5"', "Diagonal 21.5"))
        self.assertEqual(value_from_quote("screen_size", '21.5"', extended_quote("Diagonal 21.5", page)), 21.5)


if __name__ == "__main__":
    unittest.main()


class ShortCodes(unittest.TestCase):
    """Short family codes need our part code on the page; a resolution is never a model code."""

    def test_resolution_is_not_a_model_code(self):
        from enrichment.library import model_names
        self.assertEqual(model_names("Philips 17IN 26MM 1280X1024"), [])
        self.assertEqual(model_names("LG 27UQ85R-W"), ["27UQ85R-W"])

    def test_short_code_without_part_code_is_weak(self):
        from enrichment.library import strong_match
        row = {"model_number": "LF27T350FHRXXU"}
        self.assertFalse(strong_match(row, ["T35F"], "22 inch T35F LF22T350FHNXZA"))

    def test_short_code_with_part_code_is_strong(self):
        from enrichment.library import strong_match
        row = {"model_number": "LF27T350FHRXXU"}
        self.assertTrue(strong_match(row, ["T35F"], "27 inch T35F LF27T350FHRXXU"))

    def test_part_code_hash_suffix_ignored(self):
        from enrichment.library import strong_match
        self.assertTrue(strong_match({"model_number": "V5J61AA#ABB"}, ["V197"], "HP V197 V5J61AA"))

    def test_long_code_is_strong_on_its_own(self):
        from enrichment.library import strong_match
        self.assertTrue(strong_match({"model_number": "469-3134"}, ["P1913S"], "Dell P1913S"))


class OtherModels(unittest.TestCase):
    """A page head naming another code of our family is several models."""

    def test_family_manual(self):
        from enrichment.library import other_models
        row = {"name": "NEC AccuSync LCD52VM", "model_number": "60001310"}
        head = "AccuSync LCD52VM AccuSync LCD72VM AccuSync LCD92VM User's Manual"
        self.assertEqual(other_models(row, ["LCD52VM"], head), ["lcd72vm", "lcd92vm"])

    def test_our_longer_code_is_not_another_model(self):
        from enrichment.library import other_models
        row = {"name": "LG 27GR83Q-B", "model_number": "27GR83Q-B.AEU"}
        head = "LG UltraGear 27GR83Q-B Gamer Monitor - 27GR83Q-B.AEU"
        self.assertEqual(other_models(row, ["27GR83Q-B"], head), [])

    def test_unrelated_code_is_ignored(self):
        from enrichment.library import other_models
        row = {"name": "HP M27fq", "model_number": "2H4B5AA"}
        self.assertEqual(other_models(row, ["M27fq"], "HP M27fq QHD 2560x1440 USB3"), [])


class LooseQueryTest(unittest.TestCase):
    # second, looser search (VR, 2026-12-15): brand + model code only
    def test_model_code_only(self):
        from enrichment.page_search import loose_query
        row = {"brand": "Acer", "name": "Acer V7 V247YABIV", "model_number": "UM.QV7EE.A11"}
        self.assertEqual(loose_query(row), "Acer V247YABIV monitor")

    def test_part_code_when_title_has_no_model_code(self):
        from enrichment.page_search import loose_query
        row = {"brand": "EIZO", "name": "EIZO FlexScan® 19 inch LCD", "model_number": "S1921SH-BK"}
        self.assertEqual(loose_query(row), "EIZO S1921SH-BK monitor")

    def test_type_word_in_every_query(self):
        # VR, 2026-12-15: a bare code can mean something else (L17-7 is a Liverpool postcode)
        from enrichment.page_search import first_query, loose_query
        row = {"brand": "Fujitsu", "name": "Fujitsu SCALEOVIEW Series SCALEOVIEW L17-7",
               "model_number": "S26361-K1206-V202"}
        self.assertEqual(loose_query(row), "Fujitsu L17-7 monitor")
        self.assertEqual(first_query(row),
                         "Fujitsu SCALEOVIEW Series SCALEOVIEW L17-7 S26361-K1206-V202 monitor specifications")

    def test_type_word_not_added_twice(self):
        from enrichment.page_search import first_query
        row = {"brand": "Samsung", "name": "Samsung Smart Monitor M70F", "model_number": "LS43FM702UUXEN"}
        self.assertEqual(first_query(row), "Samsung Smart Monitor M70F LS43FM702UUXEN specifications")


class Pages4bTest(unittest.TestCase):
    # D70: the run uses a 4b page when the library has none; other sources capped at medium
    def test_best_page_manufacturer_first_then_specs(self):
        import tempfile
        from pathlib import Path
        from enrichment import page_tier
        rows = ("product_id,split,brand,source,url,file,http,specs,copy_score,identity,result\n"
                "p1,dev,X,search-other,u1,a.html,200,40,0.0,match A1,usable\n"
                "p1,dev,X,search-manufacturer,u2,b.html,200,20,0.0,match A1,usable\n"
                "p1,dev,X,search-manufacturer,u3,c.html,200,60,0.0,match A1,held: possible sibling\n"
                "p2,dev,X,search-other,u4,d.html,200,10,0.0,match B1,usable\n"
                "p2,dev,X,search-other,u5,e.html,200,30,0.0,match B1,usable\n")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.csv"
            f.write_text(rows)
            old, page_tier.STATUS_4B = page_tier.STATUS_4B, f
            try:
                best = page_tier.pages_4b()
            finally:
                page_tier.STATUS_4B = old
        self.assertEqual(best["p1"]["file"], "b.html")   # manufacturer beats more specs; held never used
        self.assertEqual(best["p2"]["file"], "e.html")   # same source: most specs

    def test_other_source_capped_at_medium(self):
        from enrichment.page_tier import cap_other_source
        out = {"screen_size_value": "27", "screen_size_confidence": "high",
               "color_value": "black", "color_confidence": "high"}
        page_out = {"screen_size_status": "found", "screen_size_value": "27", "color_status": "not_found"}
        cap_other_source(out, page_out)
        self.assertEqual(out["screen_size_confidence"], "medium")
        self.assertEqual(out["color_confidence"], "high")   # not from the page: untouched

    def test_ports_with_one_rejected_type_are_still_capped(self):
        # D78: the good counts stay under status "rejected" or "partial"; they used to stay "high"
        from enrichment.page_tier import cap_low, cap_other_source
        for status in ("rejected", "partial"):
            page_out = {"ports_status": status, "ports_value": "HDMI:1"}
            out = {"ports_value": "HDMI:1", "ports_confidence": "high"}
            self.assertEqual(cap_other_source(dict(out), page_out)["ports_confidence"], "medium")
            self.assertEqual(cap_low(dict(out), page_out)["ports_confidence"], "low")

    def test_brand_is_never_capped(self):
        from enrichment.page_tier import cap_low, cap_other_source   # brand comes from the input (D78)
        page_out = {"brand_status": "found", "brand_value": "Dell"}
        out = {"brand_value": "Dell", "brand_confidence": "high"}
        self.assertEqual(cap_other_source(dict(out), page_out)["brand_confidence"], "high")
        self.assertEqual(cap_low(dict(out), page_out)["brand_confidence"], "high")


class OffLimitsTest(unittest.TestCase):
    """Icecat is the answer key: none of its sites may feed a page (VR, 2026-12-15)."""

    def test_icecat_country_sites_are_off_limits(self):
        from enrichment.page_search import off_limits
        for url in ["https://icecat.us/p/acer/um.qg6ee.006/x.html",
                    "https://icecat.es/en-in/p/acer/x.html",
                    "https://www.icecat.lu/en/p/aoc/x.html",
                    "https://icecat.biz/p/x.html",
                    "https://www.acer.com/us-en/monitors"]:
            self.assertTrue(off_limits(url), url)

    def test_other_sites_are_not(self):
        from enrichment.page_search import off_limits
        for url in ["https://www.prad.de/icecat-review", "https://notacer.com/x",
                    "https://www.samsung.com/ie/monitors/x"]:
            self.assertFalse(off_limits(url), url)


class BotCheckTest(unittest.TestCase):
    """A 'Verify you are human' page is a block, not a wrong product (D30, VR 2026-12-15)."""

    def test_short_bot_page_is_a_block(self):
        from enrichment.page_checks import is_bot_check
        self.assertTrue(is_bot_check("Just a moment...", "Verify you are human by completing the action below."))

    def test_long_page_with_captcha_word_is_not(self):
        from enrichment.page_checks import is_bot_check
        self.assertFalse(is_bot_check("Dell S2721D specifications", "spec " * 2000 + " protected by reCAPTCHA"))

    def test_page_without_signs_is_not(self):
        from enrichment.page_checks import is_bot_check
        self.assertFalse(is_bot_check("BenQ GW2470HL", "23.8 inch 60 Hz 1920 x 1080"))

    def test_bot_check_counts_as_refusal(self):
        from enrichment.page_verify import refused
        self.assertTrue(refused({"http": "200", "result": "blocked: bot check"}))
        self.assertFalse(refused({"http": "200", "result": "rejected: not our product"}))


class HeldLastResortTest(unittest.TestCase):
    """VR, 2026-12-15: a held page only as a last resort, if it names our brand and the type word."""

    def _held(self, rows, pages, brands):
        import tempfile
        from pathlib import Path
        from enrichment import page_tier
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.csv"
            f.write_text("product_id,split,brand,source,url,file,http,specs,copy_score,identity,result\n" + rows)
            for name, html in pages.items():
                (Path(d) / name).write_text(html)
            old = page_tier.STATUS_4B, page_tier.DIR_4B
            page_tier.STATUS_4B, page_tier.DIR_4B = f, Path(d)
            try:
                return page_tier.held_4b(brands)
            finally:
                page_tier.STATUS_4B, page_tier.DIR_4B = old

    def test_brand_and_type_word_needed(self):
        pages = {"ok.html": "<title>HP 24uh Specs</title><body>24 inch monitor, 60 Hz</body>",
                 "postcode.html": "<title>EPC Ratings in L17 7, Liverpool</title><body>1,467 properties</body>",
                 "both.html": "<title>HP 27er vs HP 27xw</title><body>monitor</body>"}
        rows = ("p1,test,HP,search-other,u1,ok.html,200,9,0.0,match 24uh,held: short code\n"
                "p2,test,Fujitsu,search-other,u2,postcode.html,200,9,0.0,match L17-7,held: short code\n"
                "p3,test,HP,search-other,u3,both.html,200,9,0.0,match 27xw,held: several models\n")
        held = self._held(rows, pages, {"p1": "HP", "p2": "Fujitsu", "p3": "HP"})
        self.assertEqual(set(held), {"p1"})   # postcode page fails; several models never a last resort

    def test_held_values_are_low(self):
        from enrichment.page_tier import cap_low
        out = {"screen_size_value": "24", "screen_size_confidence": "high",
               "color_value": "black", "color_confidence": "medium"}
        page_out = {"screen_size_status": "found", "screen_size_value": "24", "color_status": "not_found"}
        cap_low(out, page_out)
        self.assertEqual(out["screen_size_confidence"], "low")
        self.assertEqual(out["color_confidence"], "medium")   # from the text, untouched


class SearchResultsTest(unittest.TestCase):
    def test_search_results_head(self):
        from enrichment.page_checks import is_search_results
        self.assertTrue(is_search_results('Amazon.in : Acer Predator X32X 1-16 of 34 results for "Acer Predator X32X"'))
        self.assertTrue(is_search_results("Software and Drivers Search results | EIZO CORPORATION"))
        self.assertFalse(is_search_results("Acer Predator X32X Review - Trusted Reviews"))


class RootDomainTest(unittest.TestCase):
    def test_country_second_level(self):
        from enrichment.page_search import root
        self.assertEqual(root("www.philips.co.uk"), "philips.co.uk")   # was "co.uk": every UK site matched
        self.assertEqual(root("www.dell.com.au"), "dell.com.au")
        self.assertEqual(root("rog.asus.com"), "asus.com")
        self.assertEqual(root("www.acer.com"), "acer.com")


class ReviewPageTest(unittest.TestCase):
    """VR, 2026-12-15: reviews, blogs, forums and comparisons are not used."""

    def test_reviews_and_comparisons(self):
        from enrichment.page_checks import is_review_page
        self.assertTrue(is_review_page("Acer Vero B247Y 24-inch FHD IPS 120 Hz gaming monitor review",
                                       "https://www.tomshardware.com/monitors/x"))
        self.assertTrue(is_review_page("HP 27er vs HP 27xw. Which is the Best?", "https://bestadvisor.com/x"))
        self.assertTrue(is_review_page("Second Monitor (HP v185ws)", "https://discourse.ubuntubudgie.org/t/x"))
        self.assertTrue(is_review_page("Scenicview B19-5", "https://www.testberichte.de/p/fujitsu-siemens-tests/x"))

    def test_shops_and_spec_pages_kept(self):
        from enrichment.page_checks import is_review_page
        self.assertFalse(is_review_page("HP 24uh - 24-inch Monitor Specifications | DeviceBeast.com",
                                        "https://devicebeast.com/display/hp-24uh-24"))
        self.assertFalse(is_review_page("Philips Brilliance 190S1SB - LCD monitor", "https://business.currys.co.uk/catalogue/x"))
        self.assertFalse(is_review_page("Contest shop monitors", "https://www.contest-shop.com/latest"))


class SamePageReplayTest(unittest.TestCase):
    def test_replay_only_for_the_same_4b_file(self):
        from enrichment.page_tier import same_page

        class Saved:
            stored = {"p1": {"review_reason": "page: 4b search-other match A1: p1__abc.html (library: none)"}}
        self.assertTrue(same_page(Saved, "p1", "p1"))
        self.assertTrue(same_page(Saved, "p1", "p1__abc.html"))
        self.assertFalse(same_page(Saved, "p1", "p1__xyz.html"))   # another page: ask the model
        self.assertFalse(same_page(Saved, "p2", "p2__abc.html"))


class FieldFixesTest(unittest.TestCase):
    """Four small field fixes (Claude's rules, handed over by VR 2026-12-15)."""

    def test_ultrawide_4k(self):
        from enrichment.normalize import normalize
        self.assertEqual(normalize("resolution", "Ultrawide 4K"), "5120x2160")
        self.assertEqual(normalize("resolution", "4K UHD"), "3840x2160")

    def test_two_colors_joined(self):
        from enrichment.categories.monitors.rules import two_colors
        self.assertTrue(two_colors("Black/Blue"))
        self.assertTrue(two_colors("Cabinet colour (backside) Black, Red"))
        self.assertFalse(two_colors("dark blue gray"))   # one shade
        self.assertFalse(two_colors("Raven black"))

    def test_page_names_other_refresh_rates(self):
        from enrichment.categories.monitors.rules import page_doubt
        self.assertTrue(page_doubt("refresh_rate", 144, "144Hz on DP, 60 Hz over HDMI"))
        self.assertIsNone(page_doubt("refresh_rate", 144, "Refresh 144Hz. Power 100-240V 50/60Hz"))
        self.assertIsNone(page_doubt("refresh_rate", 75, "Vertical 48 bis 75 Hz; 75Hz"))   # a range

    def test_unitless_diagonal(self):
        from enrichment.categories.monitors.rules import unitless_value
        self.assertEqual(unitless_value("screen_size", "21.5", "Diagonal 21.5", 'Screen 21.5" ... Diagonal 21.5'), 21.5)
        self.assertIsNone(unitless_value("screen_size", "54.6", "Diagonal 54.6", "Diagonal 54.6 cm, 21.5 inch"))
        self.assertIsNone(unitless_value("screen_size", "21.5", "Diagonal 21.5", "no unit anywhere"))
