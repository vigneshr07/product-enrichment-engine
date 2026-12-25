# Answer-key hand-check (Phase 1)

Date: 2026-12-02. Done by Claude (web search of manufacturer pages and spec sheets), at VR's request. Not a human check: treat the findings as "checked against public sources", and re-verify the uncertain ones by hand before Phase 7.

**Purpose:** measure how often Icecat, our answer key, is itself wrong, before trusting any score (spec v2, human check 1).

**Sample:** 30 of the 100 dev products: 4 disputed in the p1 error analysis, 1 with suspicious dimensions (AOC 27B36H3), and 25 picked at random (fixed seed 42). Dell S2240T counted in the random part; Dell S2719DGF was checked earlier by VR. Test products were not looked at.

**Method:** for each product, search for the manufacturer's page or spec sheet (retailer listings only as a fallback), and compare the scored fields. Fields with no source found are marked unverified, not correct.

## Result

| Outcome | Products | Share |
|---|---|---|
| Icecat error confirmed by a manufacturer source, corrected | 6 | 20% |
| Icecat value doubtful, not corrected (weak or retailer-only source) | 3 | 10% |
| No error found in the fields that could be checked | 19 | 63% |
| Could not verify (no usable source found) | 2 | 7% |

Plus VR's earlier check: Dell S2719DGF refresh rate (Icecat 60 Hz, correct 144 Hz). **So about 1 in 5 products has at least one wrong answer-key value.** Most errors are in ports and dimensions, the same fields with the lowest pipeline coverage.

### Corrected (in `data/golden/corrections.csv`)

| Product | Field | Icecat | Correct | Source |
|---|---|---|---|---|
| LG 32U850SA-W | ports | USB-C: 2 | USB-C: 3 | lg.com product page |
| Lenovo ThinkVision T2224z | panel type | WVA | IPS | Lenovo PSREF spec |
| AOC 27B36H3 | dimensions | 358.8 x 358.8 x 36.2 mm | 616.0 x 358.8 x 36.2 mm | aoc.com product page |
| HP P19b G4 | dimensions | 441.4 x 27.8 x 5.07 mm (mixed units) | 441.4 x 277.8 x 50.7 mm | HP support / QuickSpecs |
| Acer V193HQb | dimensions | 444 x 335 x 176.5 mm | dropped from key | Icecat value is the size with stand |
| Philips 241B7QPJEB | ports | HDMI: 1.4, DP: 1.2 (version numbers as counts) | HDMI: 1, DP: 1 | Philips spec sheet |
| Philips 229C4QHSW/69 (test set) | color | black | white | Philips spec page, checked 2026-12-25 after the agent's answer disagreed with the key; the Phase 4b test runs had answered white too and were marked wrong (their published numbers are not restated) |

### Doubtful, not corrected

| Product | Field | Note |
|---|---|---|
| ViewSonic VG2757V-2K | ports | Retailer and distributor sheets list 2 USB-C (90 W and 15 W) and 2 DP (one is daisy-chain out); Icecat says USB-C 1, DP 1. No manufacturer page found. |
| iiyama G2445HSU-B2 | ports | Icecat lists USB-A: 2; sources only confirm a USB hub on the GB2445HSU-B2 sibling. |
| Philips 221S3UCB | ports | Icecat lists USB-A: 1; Philips says the USB 2.0 port is the video and power input, not a downstream USB-A port. |

### Confirmed for the disputed text cases (Icecat right, product text wrong)

- **Acer V7 V247YABIV:** Full HD and WVA, as Icecat says. The description's "up to 4K" is written for the V7 family.
- **Acer Nitro XZ2 (UM.JX2EE.P04):** sibling listings are 2560 x 1440 at 165 Hz, as Icecat says; the "FHD VA display" text likely belongs to another XZ2 size. Medium confidence (no page for this exact part number).

### Could not verify
Fujitsu B24T-7, Acer 273PHLbmdh.

## Other answer-key problems found along the way
- **Version numbers in port counts:** Icecat sometimes puts the HDMI or DP version (1.4, 1.2) in the quantity field. 2 dev products, 0 test. The scorer already ignores non-whole counts, so these ports were simply not scored; one is now corrected.
- **Ports missing from the key:** some products have ports Icecat doesn't list (e.g. MSI MAG241C has 2 HDMI, Dell S2240T has DVI). Missing key values are skipped, not scored, so this lowers what is measured but doesn't make scores wrong.

## Effect on the dev score (p2 answers, rescored with corrections)
Hallucination 1.1% to **0.9%**, accuracy 93.8% to **95.8%**. Two values that counted as model mistakes were right all along (Lenovo IPS, LG 3 USB-C).
