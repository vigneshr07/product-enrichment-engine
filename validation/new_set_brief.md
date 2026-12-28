# Brief for the helper: products and answer key for the never-seen test (run E)

Decisions: D149, D157, D158. This brief is all you get. **Do not open any other file in this
project**: not the code, not the runs, not the saved pages, not other product lists or keys. Work
from the public web only. The point of the test is that nobody who built the tool has seen these
products, and that you have not seen how the tool works.

You get ONE category per helper. Do both jobs for that category.

## Job 1: pick 8 products

Rule (written before anyone picked, so the test is not made easy by the choice):

1. Real products on sale now in a web shop (US or UK).
2. **None of these brands** (already used in earlier tests):
   - monitors: ASUS, Acer, Alienware, Apple, Corsair, Dell, HP, Lenovo, NZXT, Philips, Planar, ViewSonic
   - headphones: Apple, Audio-Technica, Beats, Bose, Bowers & Wilkins, Cambridge Audio, Fairphone, Grado, Groov-e, Insignia, JBL, Jabra, KEF, Koss, Marshall, Meze Audio, Nothing, Panasonic, Philips, Sennheiser, Shure, Skullcandy, Sony, Soundcore, beyerdynamic, onn.
   - bookcases: Ameriwood Home, Argos Home, Baumhaus, Birlea, Bush Furniture, ClosetMaid, Crate & Barrel, Furinno, HAY, HON, IKEA, John Lewis, Laura Ashley, Linon, Mainstays, Nathan James, Pottery Barn, Room Essentials, Safco, Sauder, South Shore, VASAGLE, Vida Designs, Walker Edison, West Elm, ercol
   - apparel (shirts, T-shirts, jackets, knitwear, trousers): Barbour, Bella+Canvas, Brooks Brothers, Carhartt, Champion, Charles Tyrwhitt, Columbia, Dickies, Fred Perry, Fruit of the Loom, Gildan, Hanes, Helly Hansen, J.Crew, John Smedley, L.L.Bean, Levi's, Napapijri, Nike, Old Navy, Patagonia, Pendleton, Ralph Lauren, Reiss, Sunspel, Under Armour, Uniqlo, prAna
   - furniture (chairs, sofas, tables, desks, beds; not bookcases): Fermob, Herman Miller, IKEA, Knoll, Lafuma, Loaf, Prepac, Signature Design by Ashley, Steelcase, Stokke, The Cotswold Company, West Elm
3. **4 of the 8 from brands that have their own product pages** (a maker's site with a page for the
   product). **4 of the 8 from store brands or small makers** (a shop's own label, or a maker with
   little or no site of its own). Do not pick a product because its page is tidy: take the first
   that fits the rule.
4. 8 different brands. Mixed prices. No two versions of the same product.
5. The name is **the seller's title as a shop writes it**, word for word, with the brand in it,
   and the size, colour or version if the title has one. Put a model number in its own column only
   if the seller's title contains it.

## Job 2: the answer key

For every product, every field of its category (below). One row per field.

- Take the value from **the maker's own page** for this exact product (same model, size, version,
  colour). If the maker has no page, a value is settled only when **two independent sellers** give
  the same one. Otherwise write `unknown`. `unknown` is a good answer: a wrong key value is worse.
- Never fill a value from memory or from what such products usually have.
- If a site refuses you, do not work around it. Use another source or write `unknown`.
- In `notes`, quote the words on the page that state the value. Start the note with `DOUBT:` when
  you are not sure the value is for this exact product, or the page can be read two ways.
- Write values exactly in these forms (the tool's own forms; numbers with a dot, no unit):

| Category | Field | Form |
|---|---|---|
| monitors | screen_size | diagonal in inches, e.g. `27` or `31.5` |
| monitors | refresh_rate | highest rate at the native resolution, in Hz, e.g. `144` |
| monitors | resolution | native pixels, e.g. `2560x1440` |
| monitors | color | colour of the frame and body: `black`, `white`, `silver`, `grey` or `other` |
| monitors | panel_type | `IPS`, `VA`, `TN`, `OLED` or `other` |
| monitors | ports | each connector type with its count, e.g. `HDMI:2; DP:1; USB-C:1; USB-A:2; Audio:1`. Types: HDMI, DP, USB-C, USB-A, USB-C up, USB-B up, Thunderbolt, VGA, DVI, Audio. USB-C and USB-A are ports for devices; the port that goes to the computer is "USB-C up" or "USB-B up" |
| monitors | dimensions | width x height x depth in cm **without the stand**, e.g. `61.14 x 35.30 x 5.43`. Only with the stand given: `unknown` |
| headphones | wearing_style | `over-ear`, `on-ear` or `in-ear` |
| headphones | connection | `wireless` (Bluetooth or radio) or `wired` |
| headphones | noise_cancelling | `yes` for active noise cancelling, `no` if the maker says it has none; microphone-only noise cancelling is `no` |
| headphones | battery_life | longest music playtime on one charge, in hours, e.g. `40`. Wired with no battery: `unknown` |
| headphones | weight | of the headphones, in grams, e.g. `254` |
| bookcases | material | main material of frame and shelves: `particleboard`, `mdf`, `engineered wood`, `solid wood` or `metal` |
| bookcases | width, height, depth | overall, in cm, e.g. `80.00` |
| bookcases | shelves | number of shelves or tiers, e.g. `5` |
| apparel | material | the fabric with the highest share: `cotton`, `polyester`, `wool`, `linen`, `nylon`, `viscose` or `elastane` (a waxed or coated fabric: the base fabric) |
| apparel | material_percent | share of that fabric in percent, e.g. `100` |
| apparel | fit | `regular` (also classic, standard), `slim`, `skinny`, `relaxed` (also loose) or `oversized` |
| apparel | closure | how the front closes: `zip`, `buttons`, `elastic` (or drawstring) or `pullover` (no opening). A zip plus a button counts as `zip` |
| apparel | care | the main instruction: `machine wash`, `hand wash`, `dry clean` or `wipe clean` |
| furniture | frame_material | what holds the product up (frame or base, not cover, cushions, seat or top): `wood`, `metal` or `plastic` |
| furniture | width, height, depth | overall, in cm. Adjustable height: the highest setting. A size given as a range: its top value |
| furniture | weight | of the product itself, in kg (not the package, not the load it carries) |

Convert inches to cm (x 2.54) and lb to kg (x 0.4536) yourself and keep two decimals.

## What you write (and nothing else)

1. Your 8 products in a new file `validation/products_new_<category>.csv` (for example
   `products_new_monitors.csv`), with this header: `product_id,category,name,brand,model_number,description,gtin`.
   Ids: `EM1` to `EM8` for monitors, `EH` headphones, `EB` bookcases, `EA` apparel, `EF` furniture.
   Leave `description` and `gtin` empty.
2. The key rows in a new file `validation/labels/answer_key_new_<category>.csv` (header:
   `product_id,field,value,source,notes`). `source` is the address the value came from.

## What you report back

Only this: the 8 product ids with their titles and which 4 are from brands with their own pages;
how many key values are known, unknown and marked DOUBT; any title you could not find twice.
**Do not report any key value.** The key stays sealed until the tool has run.
