"""Agreement between sites: how many independent sites give a value (D138, D139).

For one field of one product: every page that passed gives its own value. Sites that give the
same value as the one we filled in are "for"; sites that give another value are "against".
A site family counts once (amazon.com and amazon.nl are one site, assumption #62).

Three tiers (D138):
  trusted   3 or more sites for, and the brand's own site is not against  -> out with no person
  sampled   2 sites for, nobody against                                   -> 1 in 5 checked
  person    everything else                                               -> to a person

Port counts (and any "counts" field) always go to a person for now: their agreement has never
been measured (D139). Pure functions: no model, no network, no category import.
"""

TRUSTED, SAMPLED, PERSON = "trusted", "sampled", "person"
BRAND = "brand site"
_PREFIXES = ("www", "m", "shop", "store", "us", "uk", "eu")
_SECOND_LEVEL = {"co", "com", "org", "net"}   # shop.co.uk, shop.com.au


def family(host):
    """The site's own name: www.amazon.co.uk and amazon.nl are both "amazon"."""
    parts = host.lower().split(".")
    if parts[0] in _PREFIXES:
        parts = parts[1:]
    core = parts[:-2] if len(parts) >= 3 and parts[-2] in _SECOND_LEVEL else parts[:-1]
    return core[-1] if core else host


def tier(sites_for, sites_against, brand_against):
    if sites_for >= 3 and not brand_against:
        return TRUSTED
    if sites_for == 2 and not sites_against:
        return SAMPLED
    return PERSON


def count(value, page_values, same):
    """value: what we filled in. page_values: [(a page's value, its host, its kind)].
    same(a, b): are two values the same for this field. Returns the sites and the tier."""
    sites_for = {family(host) for v, host, _ in page_values if same(v, value)}
    against = [(v, host, kind) for v, host, kind in page_values if not same(v, value)]
    sites_against = {family(host) for _, host, _ in against}
    brand_against = any(kind == BRAND for _, _, kind in against)
    return {"sites_for": sorted(sites_for), "sites_against": sorted(sites_against),
            "brand_against": brand_against,
            "against_values": sorted({f"{host}={v}" for v, host, _ in against}),
            "tier": tier(len(sites_for), len(sites_against), brand_against)}


def for_product(out, read, fields, same_value, host, counts_fields=()):
    """{field: count(...)} for every filled field of one product.

    out: the product's finished row. read: [(page, what was read from it)], as round_b builds it.
    fields: the field names. same_value(field, a, b) and host(url) come from the caller, so this
    module needs no category. counts_fields: fields such as ports, always sent to a person.
    """
    result = {}
    for field in fields:
        value = out.get(f"{field}_value")
        if not value:
            continue
        page_values = [(page_out[f"{field}_value"], host(page["url"]), page.get("kind", ""))
                       for page, page_out in read if page_out.get(f"{field}_value")]
        found = count(value, page_values, lambda a, b, f=field: same_value(f, a, b))
        if field in counts_fields:
            found["tier"] = PERSON
        result[field] = found
    return result
