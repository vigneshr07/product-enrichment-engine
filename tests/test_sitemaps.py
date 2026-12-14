"""Sitemap matching for the Phase 4b page finder (enrichment/sitemaps.py). No network."""

import gzip
import unittest

from enrichment.sitemaps import candidates, code_in_url, parse_sitemap, robots_sitemaps, sitemap_order

INDEX = b"""<?xml version="1.0"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<sitemap><loc>https://x.com/blog.xml</loc></sitemap><sitemap><loc>https://x.com/products.xml</loc></sitemap>
</sitemapindex>"""
URLSET = b"""<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://www.acer.com/gb-en/monitors/pdp/UM.QV7EE.A11</loc></url>
<url><loc>https://www.asus.com/displays-desktops/monitors/eye-care/va279hae/</loc></url>
</urlset>"""


class SitemapTest(unittest.TestCase):
    def test_index_and_urlset(self):
        self.assertEqual(parse_sitemap(INDEX), ("index", ["https://x.com/blog.xml", "https://x.com/products.xml"]))
        kind, locs = parse_sitemap(URLSET)
        self.assertEqual((kind, len(locs)), ("urlset", 2))

    def test_gzip_and_broken_xml(self):
        self.assertEqual(parse_sitemap(gzip.compress(INDEX))[0], "index")
        self.assertEqual(parse_sitemap(b"<html>not a sitemap"), ("urlset", []))

    def test_product_sitemaps_first(self):
        self.assertEqual(sitemap_order(["https://x.com/blog.xml", "https://x.com/products.xml"])[0],
                         "https://x.com/products.xml")

    def test_robots_lists_sitemaps(self):
        self.assertEqual(robots_sitemaps("User-agent: *\nSitemap: https://x.com/s.xml\n"), ["https://x.com/s.xml"])

    def test_part_code_with_dots(self):
        self.assertTrue(code_in_url("UM.QV7EE.A11", "https://www.acer.com/gb-en/monitors/pdp/UM.QV7EE.A11"))

    def test_model_name_in_path(self):
        self.assertTrue(code_in_url("VA279HAE", "https://www.asus.com/monitors/eye-care/va279hae/"))

    def test_sibling_suffix_is_not_a_match(self):
        # VA279HAE must not match VA279HAEL, and S2721D must not match S2721DS
        self.assertFalse(code_in_url("VA279HAE", "https://www.asus.com/monitors/va279hael/"))
        self.assertFalse(code_in_url("S2721D", "https://www.dell.com/en-us/shop/s2721ds/apd"))

    def test_candidates_from_title_and_part_code(self):
        row = {"name": "ASUS VA279HAE 27 inch monitor", "model_number": "90LM0790-B01"}
        urls = ["https://www.asus.com/monitors/eye-care/va279hae/", "https://www.asus.com/monitors/va279hael/"]
        self.assertEqual(candidates(row, urls), [(urls[0], "VA279HAE")])

    def test_robots_rule_respected(self):
        row = {"name": "ASUS VA279HAE", "model_number": ""}
        urls = ["https://www.asus.com/monitors/eye-care/va279hae/"]
        self.assertEqual(candidates(row, urls, allowed=lambda u: False), [])
