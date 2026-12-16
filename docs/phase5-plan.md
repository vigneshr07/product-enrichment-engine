# Phase 5 plan: validation

Status: accepted by VR, 2026-12-15 (D79), product list and fields included.

## The two questions
1. **Is the work of Phases 0 to 4b useful beyond the 200 monitors?** Each piece gets a verdict: useful as is, useful after a change, or only useful for monitors.
2. **Can it become a useful tool?** A catalog team hands over a product file in any category and gets fields filled, with little checking.

Nothing permanent is built in this phase. Test code is throwaway.

## The test: 30 real products, 3 categories, two rounds
The web searches are paid for once. Both rounds use the same saved results.

- **Round A, as built.** The pipeline exactly as it is today, with only two things opened up: it accepts products outside the golden set, and it skips the check that needs the answer key. This answers question 1.
- **Round B, smallest general changes.** Same products, with a "same product" rule that does not depend on a code, and page checks that do not assume electronics. VR designs the rule before this round. This answers question 2.

Round A is expected to do badly on t-shirts and bookcases (#43, #44). That is the point: it shows which pieces carry over and which don't.

## What is measured
| Per product | Per value |
|---|---|
| Was a page found? Is it the right product? | Right, wrong or blank, checked by VR against the quote and the link |
| Would a person have to open it? | Would it go out unseen? |

There is no answer key for the 30 new products. **Changed 2026-12-16 (D87): Claude grades them, not VR**, against the saved page, with the value and quote side by side; how far those grades can be trusted is assumption #48. The 10 monitors (D86) are scored by the scorer against the answer key.

## What each earlier piece has to show
| Piece | Built in | Useful if |
|---|---|---|
| Quote check | 1 | The values it removes are mostly wrong ones |
| Local 4B model | 1, 4 | It reads the new fields right from a right page |
| Web search | 4b | The right page is among the results |
| Product match by code | 2, 4b | It accepts right pages and no wrong ones |
| Page checks (5 measurements, review words) | 4b | They don't refuse good pages |
| Category settings file | 3 (D46) | A category works from a field list, with no custom code |
| Confidence levels | 3 | "High" is right more often than "medium", and "medium" more than "low" |
| Review rule | 3 | Wrong values land with a person, and not everything does |

## What decides (set before the run)
| Result of Round B | What we do |
|---|---|
| At least 15 of 30 products get the right page, **and** no wrong product's values would go out unseen | Build the tool: Phase 6 |
| That holds only for some categories | Build it for those, and say so plainly |
| It holds for none | Change how pages are found, or stop and write it up |

Small numbers: 10 products per category shows big differences, not small ones.

## Done when
1. Both rounds are run on the same 30 products, with VR's prediction written down first.
2. Claude has graded the 30 new products (D87) and the 10 monitors are scored against the answer key (D86).
3. Every piece in the table above has a verdict with its numbers.
4. The decision is logged, and `docs/phase5-results.md` is written.
5. VR tells the phase as a 2-minute story (rule 13).

## Cost
- Web searches: about 90 credits (370 of 1,000 used this month).
- Downloads: about 150 pages, one at a time, with the usual pause. Blocked sites are left alone.
- Model: local, free. Money: none.

## Control: 10 monitors (added 2026-12-16, D86)
10 golden test monitors, drawn at random from the 52 that 4b found by web search. Only the runner changes: descriptions, monitor settings and the Icecat copy check stay as in 4b. Compared product by product with the 4b test run. If they do clearly worse than in 4b, the runner is the cause, not the category. Product list in D86.

## Fields
| Headphones | T-shirts | Bookcases |
|---|---|---|
| Wearing style (over-ear, on-ear, in-ear) | Main material | Main material |
| Connection (wired, wireless) | Fit (regular, slim, relaxed, oversized) | Width (cm) |
| Noise cancelling (yes, no) | Sleeve length | Height (cm) |
| Battery life (hours) | Neckline | Depth (cm) |
| Weight (g) | Fabric weight (g/m²) | Number of shelves |

## Products
Written by Claude from memory, so a title or code may be off. A product that turns out not to exist is replaced before scoring. Chosen to be a mix: clear codes, weak codes and no codes. Descriptions are left empty, so this tests the web half, not the seller text.

| # | Title | Brand | Code | What it tests |
|---|---|---|---|---|
| H1 | Sony WH-1000XM5 Wireless Headphones Black | Sony | WH-1000XM5 | Clear code |
| H2 | Sony WH-CH520 Wireless Headphones Blue | Sony | WH-CH520 | Clear code |
| H3 | Audio-Technica ATH-M50x Studio Headphones | Audio-Technica | ATH-M50x | Wireless version has nearly the same name |
| H4 | JBL Tune 510BT On-Ear Headphones | JBL | 510BT | Weak code |
| H5 | Philips TAH4205 On-Ear Wireless Headphones | Philips | TAH4205 | Clear code, less known |
| H6 | Sennheiser HD 600 Open Back Headphones | Sennheiser | | Short code with a space |
| H7 | Beyerdynamic DT 770 PRO 80 Ohm | beyerdynamic | | Versions differ only in ohms |
| H8 | Jabra Evolve2 65 Stereo Headset | Jabra | | Several generations |
| H9 | Bose QuietComfort Ultra Headphones | Bose | | No code; earbuds share the name |
| H10 | Soundcore by Anker Life Q30 | Soundcore | | Very short code |
| T1 | Gildan Heavy Cotton T-Shirt 5000 Navy | Gildan | 5000 | Code is a plain number |
| T2 | Bella+Canvas Unisex Jersey Tee 3001 White | Bella+Canvas | 3001 | Code is a plain number |
| T3 | Carhartt K87 Loose Fit Heavyweight Pocket T-Shirt | Carhartt | K87 | Short code |
| T4 | Hanes Beefy-T Crewneck T-Shirt 5180 | Hanes | 5180 | Code is a plain number |
| T5 | Fruit of the Loom Valueweight T | Fruit of the Loom | | No code |
| T6 | Nike Sportswear Club T-Shirt Men's Black | Nike | | No code, many colors |
| T7 | Levi's Original Housemark Tee White | Levi's | | No code, many colors |
| T8 | Uniqlo U Crew Neck T-Shirt | Uniqlo | | No code, changes each season |
| T9 | Patagonia P-6 Logo Responsibili-Tee | Patagonia | | "P-6" is a logo, not a code |
| T10 | Champion Classic Jersey Tee | Champion | | Generic name |
| B1 | IKEA BILLY Bookcase White 80x28x202 cm | IKEA | | Found by name and size |
| B2 | IKEA KALLAX Shelf Unit White 77x147 cm | IKEA | | Found by name and size |
| B3 | IKEA HEMNES Bookcase White Stain 90x197 cm | IKEA | | Found by name and size |
| B4 | HON Brigade Metal Bookcase 5-Shelf S72ABC | HON | S72ABC | Clear code |
| B5 | Sauder Select 5-Shelf Bookcase | Sauder | | Generic name, many look-alikes |
| B6 | Furinno Luder 5-Tier Open Shelf Bookcase | Furinno | | Sizes in inches |
| B7 | VASAGLE 5-Tier Ladder Shelf Industrial Brown | VASAGLE | | Generic name, sold in shops |
| B8 | South Shore Axess 5-Shelf Bookcase | South Shore | | Generic name |
| B9 | Bush Furniture Cabot 5 Shelf Bookcase | Bush Furniture | | Family of similar pieces |
| B10 | Nathan James Theo 5-Shelf Ladder Bookcase | Nathan James | | Several sizes |

## Order of work
1. VR agrees the product list and the fields.
2. One product through Round A from start to finish, to check cost and time (rule 17). Then VR's prediction, then the other 29.
3. VR designs the "same product" rule, using what Round A showed.
4. Round B on the saved results.
5. Claude grades (D87); monitors scored against the answer key (D86). Verdicts, decision, results doc.
