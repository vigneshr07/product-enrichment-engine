# Reference library pilot (Phase 2)

Date: 2026-12-06. 10 dev monitors, one per top-10 brand (fixed seed 42). Goal: learn what building the reference library really takes before designing the full fetch.

**Method:** Claude found each manufacturer page by web search (restricted to the brand's own domain). Then plain code (`enrichment/library_pilot.py`) downloaded each URL once, with an honest client name and no browser, and saved it to `data/library/` (local only). URLs are in `data/library_pilot_urls.csv`.

## Result

| Brand | What we found | Fetch by code | Usable text now |
|---|---|---|---|
| iiyama | product page | OK | **Yes**: part code on page, specs in text |
| Philips | spec sheet PDF | OK | Needs PDF text extraction |
| Dell | spec sheet PDF | OK | Needs PDF text extraction |
| BenQ | user manual PDF only (no spec page found) | OK | Needs PDF text extraction; old manual, may cover a model family |
| Lenovo | PSREF spec page | OK, but empty shell | No: specs are drawn by JavaScript after load. PSREF also has a PDF spec sheet. |
| Samsung | product page (German site) | OK | No: no model code and almost no specs in the HTML; likely JavaScript |
| HP | QuickSpecs PDF | Failed: certificate error in our Python | Fixable (curl reaches it, so it's our certificate setup, not a block) |
| Acer | product page for the exact part code | Timed out | No |
| LG | product page | Blocked (403) | No |
| MSI | spec page | Blocked (403) | No |

**Found:** 10 of 10 by search. **Fetched:** 6 of 10 by plain code. **Usable text without more work:** 1 of 10.

## What we learned
1. **Search is the easy part.** Every product had a manufacturer page or document.
2. **Plain-code fetching is unreliable:** 3 sites block or stall (LG, MSI, Acer), 2 pages are JavaScript shells (Lenovo, Samsung). We will not disguise the client to get past blocks.
3. **PDFs fetch reliably** (3 of 3 from download servers) and are often the best spec source. PDF text extraction is needed (a library such as `pypdf`; not installed yet).
4. **The input's model_number is often a part code, not the model name.** UM.JXXEE.X02 (Acer), 62CFGAT1UK (Lenovo), 9TY83AA (HP), 9H.LCGLB.QPL (BenQ), YVNNX (Dell). Manufacturer pages often show only the model name (U2717D). So the strict tier's "exact model number" must decide which identifier counts: part code, model name from the title, or either.
5. **Regional pages differ** (language, part-code suffix such as LS27R652FDUXEN vs LS27R652FDUXXU, specs that vary by market).

## Open questions for VR
- Strict match identity: does a page count as an exact match if it shows the **model name** (U2717D) but not the input's **part code** (YVNNX)?
- Blocked and JavaScript pages: (a) save them by hand in a browser for the 200 golden products (fine for learning, doesn't scale); (b) add a headless browser tool (more moving parts); (c) prefer PDF spec sheets and accept "not found" for the rest.
