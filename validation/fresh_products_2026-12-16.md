# Fresh products for the D92 rerun (VR, 2026-12-16)

Picked by VR. Not run yet: VR said "don't start". Field lists approved (D94). The 45 are in `validation/products.csv` with ids NM1-10, NH1-10, NB1-10, NA1-10, NF1-5 (brand and only the model codes already in the title; no descriptions). Fresh and old products run separately: word rarity comes from the same set only, so the old 30 and 10 test monitors score as before. Known before the run: 6 brands' own sites are not recognised by the exact-name rule (Crate & Barrel, Argos Home, Beats, Grado, Safco, Alienware on dell.com), so their pages rank as "other" (D82, no brand list). Answer key: VR's, all 75 (D95, `validation/labels/answer_key_75.csv`). Open before running: the run (about 45 to 90 Tavily credits; the old 30 and 10 test monitors rerun on saved searches at 0 credits).

## Monitors (built-in monitor fields)
- Dell UltraSharp 27 4K USB-C Hub Monitor (U2723QE)
- HP Series 7 Pro 34-inch WQHD Conferencing Monitor (734pm)
- Apple Studio Display 27-inch 5K Retina Monitor
- Alienware 32 4K QD-OLED Gaming Monitor (AW3225QF)
- ViewSonic VP2768a 27-inch QHD ColorPro IPS Monitor
- Corsair XENEON 27QHD240 27-inch OLED Gaming Monitor
- HP OMEN Transcend 32 4K UHD 240Hz QD-OLED Gaming Monitor
- Dell Pro 24 Plus Monitor (P2425H)
- Planar PLL2410W 24-inch Full HD Widescreen LED Monitor
- NZXT Canvas 27Q 27-inch QHD 165Hz IPS Gaming Monitor

## Headphones (headphones field list)
- Apple AirPods Max (USB-C), Midnight
- Bowers & Wilkins Px7 S2e Wireless Over-Ear ANC Headphones, Anthracite Black
- Marshall Major IV On-Ear Bluetooth Headphones, Black
- Shure SRH440A Professional Closed-Back Studio Headphones, Wired
- Koss Porta Pro Classic On-Ear Wired Headphones, Black/Silver
- Grado Prestige Series SR80x Open-Back Wired Headphones, Black
- Beats Studio Pro Wireless Noise Cancelling Over-Ear Headphones, Sandstone
- Cambridge Audio Melomania P100 Wireless ANC Over-Ear Headphones, Black
- KEF Mu7 Wireless Noise Cancelling Over-Ear Headphones, Silver Grey
- Skullcandy Crusher Evo Sensory Bass Wireless Over-Ear Headphones, True Black

## Bookshelves (bookcases field list)
- Crate & Barrel Tate Walnut 76" Bookcase
- West Elm Mid-Century Narrow Wood Bookcase, Acorn
- Pottery Barn Livingston 35" Bookcase, Seadrift
- John Lewis Calia Tall Wide Shelving Unit, Oak
- ercol for John Lewis Shalstone Shelving Unit, Oak
- Walker Edison 70" Modern Industrial Metal and Wood Etagere Bookcase, Rustic Oak
- ClosetMaid 12-Inch 5-Shelf Decorative Laminate Organizer Bookcase, White
- Safco Steel 6-Shelf Open Library Bookcase (Model 5212BL), Black
- Laura Ashley Garrat 5-Shelf Solid Birch Bookcase, Dark Brown
- Argos Home Maine 5-Shelf Wide Bookcase, Dove Grey

## Apparel (needs a new field list; only 2 are t-shirts)
- Ralph Lauren Classic Fit Oxford Button-Down Shirt, White
- Sunspel Classic Sea Island Cotton T-Shirt, White
- Dickies 874 Original Fit Work Pants, Dark Navy
- Columbia Steens Mountain Full Zip 2.0 Fleece Jacket, Charcoal Heather
- Fred Perry Twin Tipped Fred Perry Shirt (M3600), Black/Champagne
- Barbour Ashby Waxed Cotton Jacket, Olive
- J.Crew Broken-In Organic Cotton Oxford Shirt, Light Blue
- Brooks Brothers Regent Fit Non-Iron Supima Cotton Dress Shirt, White
- Reiss Bliss Cotton-Blend Crewneck Sweater, Navy
- Under Armour Tech 2.0 Short-Sleeve T-Shirt, Graphite

## Furniture (needs a new field list)
- Herman Miller Aeron Ergonomic Office Chair (Size B), Graphite
- Steelcase Leap V2 Ergonomic Office Chair, Black
- West Elm Harmony 82" Down-Filled Sofa, Distressed Velvet Dune
- Loaf Pudding 3-Seater Sofa, Clever Linen Indigo
- Knoll Saarinen Round Dining Table (42"), White Marble / White Base

## Field lists
Approved by VR 2026-12-16: the revised lists in `validation/fields.py` (D94). The first drafts below are kept for the record.

### Claude's first drafts (replaced by D94)
- **Apparel:** material (cotton, polyester, wool, linen, nylon, viscose, elastane), fit (slim, regular, relaxed, oversized), sleeve_length (sleeveless, short, long; blank for pants), closure (buttons, zip, pullover, elastic or drawstring), fabric_weight (g/m²).
- **Furniture:** main_material (wood, metal, plastic, fabric, leather, marble, glass), width, height, depth (cm), weight (kg).
