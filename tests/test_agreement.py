"""D138, D139: agreement between sites, in three tiers. No network, no model, no category."""

import unittest

from enrichment import agreement as ag


def same(a, b):
    return a == b


def pages(*triples):
    return [(v, h, k) for v, h, k in triples]


class Family(unittest.TestCase):
    def test_country_sites_of_one_shop_are_one_site(self):
        self.assertEqual(ag.family("www.amazon.co.uk"), "amazon")
        self.assertEqual(ag.family("amazon.nl"), "amazon")
        self.assertEqual(ag.family("www.amazon.com.be"), "amazon")

    def test_prefixes_are_dropped(self):
        self.assertEqual(ag.family("shop.dell.com"), "dell")
        self.assertEqual(ag.family("m.ikea.com"), "ikea")

    def test_different_shops_stay_apart(self):
        self.assertNotEqual(ag.family("www.bestbuy.com"), ag.family("www.walmart.com"))

    def test_a_bare_name_is_kept(self):
        self.assertEqual(ag.family("localhost"), "localhost")


class Tiers(unittest.TestCase):
    def test_three_sites_nobody_against_is_trusted(self):
        got = ag.count("27", pages(("27", "a.com", "shop"), ("27", "b.com", "shop"), ("27", "c.com", "review")), same)
        self.assertEqual((got["tier"], got["sites_for"]), (ag.TRUSTED, ["a", "b", "c"]))

    def test_three_sites_and_a_shop_against_is_still_trusted(self):
        got = ag.count("27", pages(("27", "a.com", "shop"), ("27", "b.com", "shop"), ("27", "c.com", "shop"),
                                   ("24", "d.com", "shop")), same)
        self.assertEqual(got["tier"], ag.TRUSTED)
        self.assertEqual(got["against_values"], ["d.com=24"])

    def test_three_sites_but_the_brand_against_goes_to_a_person(self):
        got = ag.count("27", pages(("27", "a.com", "shop"), ("27", "b.com", "shop"), ("27", "c.com", "shop"),
                                   ("24", "dell.com", ag.BRAND)), same)
        self.assertEqual((got["tier"], got["brand_against"]), (ag.PERSON, True))

    def test_the_brand_for_us_is_no_dispute(self):
        got = ag.count("27", pages(("27", "a.com", "shop"), ("27", "b.com", "shop"), ("27", "dell.com", ag.BRAND)), same)
        self.assertEqual((got["tier"], got["brand_against"]), (ag.TRUSTED, False))

    def test_two_sites_nobody_against_is_sampled(self):
        got = ag.count("27", pages(("27", "a.com", "shop"), ("27", "b.com", "shop")), same)
        self.assertEqual(got["tier"], ag.SAMPLED)

    def test_two_sites_someone_against_goes_to_a_person(self):
        got = ag.count("27", pages(("27", "a.com", "shop"), ("27", "b.com", "shop"), ("24", "c.com", "shop")), same)
        self.assertEqual(got["tier"], ag.PERSON)

    def test_one_site_or_none_goes_to_a_person(self):
        self.assertEqual(ag.count("27", pages(("27", "a.com", "shop")), same)["tier"], ag.PERSON)
        self.assertEqual(ag.count("27", [], same)["tier"], ag.PERSON)

    def test_three_country_sites_of_one_shop_are_one_opinion(self):
        got = ag.count("27", pages(("27", "amazon.com", "shop"), ("27", "amazon.nl", "shop"),
                                   ("27", "www.amazon.co.uk", "shop")), same)
        self.assertEqual((got["tier"], got["sites_for"]), (ag.PERSON, ["amazon"]))

    def test_same_is_the_callers_rule(self):
        near = lambda a, b: abs(float(a) - float(b)) <= 0.5
        got = ag.count("27", pages(("26.8", "a.com", "shop"), ("27.2", "b.com", "shop"), ("27", "c.com", "shop")), near)
        self.assertEqual(got["tier"], ag.TRUSTED)


class ForProduct(unittest.TestCase):
    def setUp(self):
        self.read = [({"url": f"https://{h}/p", "kind": "shop"}, {"width_value": "80", "ports_value": "HDMI:2"})
                     for h in ("a.com", "b.com", "c.com")]
        self.out = {"width_value": "80", "ports_value": "HDMI:2", "height_value": ""}
        self.host = lambda url: url.split("/")[2]
        self.same = lambda field, a, b: a == b

    def test_a_filled_field_gets_its_tier_and_a_blank_one_is_left_out(self):
        got = ag.for_product(self.out, self.read, ["width", "height", "ports"], self.same, self.host)
        self.assertEqual(got["width"]["tier"], ag.TRUSTED)
        self.assertNotIn("height", got)

    def test_counts_fields_always_go_to_a_person(self):
        got = ag.for_product(self.out, self.read, ["width", "ports"], self.same, self.host, counts_fields=["ports"])
        self.assertEqual(got["ports"]["tier"], ag.PERSON)
        self.assertEqual(got["ports"]["sites_for"], ["a", "b", "c"])

    def test_a_value_only_the_seller_gives_has_no_sites(self):
        got = ag.for_product({"width_value": "80"}, [], ["width"], self.same, self.host)
        self.assertEqual((got["width"]["tier"], got["width"]["sites_for"]), (ag.PERSON, []))


if __name__ == "__main__":
    unittest.main()
