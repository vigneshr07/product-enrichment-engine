# Requirements: what the engine must produce, and how it is scored

Status: v2, agreed 2026-11-28 (Phase 0), updated as later decisions changed it. Renamed from `spec.md` on 2026-12-08.

**Which doc answers what:** this file says *what* the engine must produce (input, output, fields, value rules) and how results are scored. How the engine *behaves* today, its limits and what a change touches: `docs/functional-spec.md`. The original Phase 1 design of the per-product steps: `docs/phase1-extraction-design.md` (history). Field details below are for the first category, monitors; each category's fields live in its own settings file (`enrichment/categories/<name>/settings.toml`).

## 1. Goal

Fill 8 product fields for a list of computer monitors, for a catalog team.

**A wrong value is worse than a blank one.** The pipeline says "not found" rather than guess.

Success is measured per field on the golden set:
- **Hallucination rate (headline number):** of all fields scored, how many were filled with a wrong value. Lower is better.
- **Accuracy:** of the values filled in, how many are right.
- **Coverage:** of all fields, how many got filled in.

**Long-term goal:** product name and description in, verified fields out, using web sources. We build up to it in phases:

| Phase | Where values come from | Question it answers |
|---|---|---|
| 1 | Only the input text (name, description) | How much can we get from the input alone? (baseline) |
| 2 | Input text plus a saved local library of web pages (RAG) | How much does outside data add, and how often do we match the wrong product? |
| 4b | Input text plus pages found by web search (Tavily), downloaded and checked once, then saved | How many more products get a page, with no wrong-product pages? (built 2026-12-15) |
| 6 and 7 | Live web search, possibly run by an agent | Does live search beat the fixed pipeline, and at what cost? |

Most real input has no barcode, so matching relies on model numbers found in the text. Strict GTIN matching for the rows that have one is planned, not built: the engine does not use the barcode today.

## 2. Input

One CSV file, one row per product:

| Column | Required | Notes |
|---|---|---|
| product_id | yes | Our own ID, unique per row. Stable across runs, so re-runs and resume work. |
| name | yes | Product title |
| description | no | Free text, may be empty |
| model_number | no | e.g. U2720Q |
| gtin | no | UPC/EAN barcode, often missing |
| brand | no | If given, used as a source like any other text |

### Bad rows

Skip and log, never crash. Each skipped row gets a reason in the output.

| Problem | What happens |
|---|---|
| Missing product_id or name | Skipped, error logged |
| Duplicate product_id | Second row skipped, error logged |
| Empty description | Processed with name only |
| Non-English text | Skipped as out of scope, logged |

### How the golden set input is built (avoid leakage)

Input rows are built from Icecat, with **all structured spec fields hidden**. The hidden fields are the answer key.

**Leakage rule:** Icecat text that is generated from the spec fields gives away the answers, so it is never used as input. Excluded: the generated title (e.g. "DELL P2425H computer monitor 61 cm (24") 1920 x 1080 pixels Full HD LCD Black"), generated bullet points, and SEO text.

**Realism rule:** input should look like a typical seller feed, not like a brand's best-case data. So the brand-written spec name (e.g. "60.5cm (23.8''), FHD (1920x1080) IPS, ... Black") is also excluded. A few of those can be used as code test examples instead.

Used as input:
- `name`: brand + series + model, like a plain seller title (e.g. "Acer B7 B247Y bmiprx"). No specs.
- `description`: the marketing description written by the brand (empty for about 1 in 5 products)
- `model_number`, `gtin`: as listed
- `brand`: as listed. Brand will score close to 100%; that's realistic, since sellers always give it.

**Same input for every phase.** Phase 1 scores what we can get from this input alone. Later phases add outside sources on the **same** input, so the difference in scores is the value of each new source. Changing the input between phases would mix two changes and make the scores incomparable.

Later (optional): inject realistic seller errors (wrong size in the name, a sibling model's specs) to test bad feeds (Phase 5).

**Icecat is never a source for the pipeline.** It is the answer key. Using it as a source would score Icecat against itself.

## 3. Output

One CSV file, one row per product, with these columns for **each** of the 8 fields:

| Column | Meaning |
|---|---|
| `<field>_value` | Normalized value, or empty |
| `<field>_raw` | The value exactly as written in the source, before normalization |
| `<field>_status` | See status list below |
| `<field>_evidence` | The exact text snippet the value came from |
| `<field>_source` | Where the snippet came from: `name`, `description`, `brand`, or a page URL (Phase 2+) |
| `<field>_conflict` | The losing value and its source, if sources disagreed |
| `<field>_reason` | Why a check removed or doubted the value, empty if none (D78) |
| `<field>_confidence` | `high`, `medium` or `low`, from rules on things we can check (source, page found, conflict, names vs numbers, added-up port counts). Built in Phase 3 (`enrichment/confidence.py`), checked against measured accuracy by the scorer's calibration table. Replaced `model_confidence`, which was never filled. |

### Field status

| Status | Meaning |
|---|---|
| `found` | Value found, evidence checked |
| `not_found` | The source doesn't state it |
| `conflict` | Sources disagree; higher-trust value kept, other stored |
| `rejected` | The model gave a value, but its evidence quote is not in the source text. Value removed. Counts as a caught invention. |
| `partial` | Some of the value is stated, some isn't (e.g. port type named, count not given) |
| `not_applicable` | The field doesn't apply to this product |

### Per product

| Column | Meaning |
|---|---|
| `product_id` | From input |
| `detected_model_number` | Model number the pipeline found in the text (or the input column) |
| `overall_status` | `done`, `skipped` (bad row), or `error` |
| `needs_review` | `true` if any field is `conflict` or `partial`; any value has confidence `low`; 3 or more fields are `rejected`; a field is `rejected` and the product has a `medium` or `low` value; or the product is in the 20% sample of products with a `medium` value (Phase 3, VR 2026-12-08, to revisit with more data). Plus the random 10% of the rest. |
| `error` | Error message, empty if none |
| `run_id`, `model`, `prompt_version`, `timestamp` | Run info, so runs can be compared |

### Run behavior

- Progress shown in the terminal while it runs (e.g. "120 of 200 done, 3 errors").
- One product failing doesn't stop the run.
- A stopped run resumes with the same run ID (built in Phase 1, D18). Retries and a network pause come in Phase 5.

### The 8 fields

| # | Field | Normalized format | Examples |
|---|---|---|---|
| 1 | brand | Name from a fixed brand list | "DELL", "Dell Inc." -> `Dell`; "LG Electronics" -> `LG` |
| 2 | screen_size | Number in inches, 1 decimal: the inch figure the manufacturer writes (spec sheet). Convert cm only when no inch figure is given (decision 2026-12-07). | "27-inch" -> `27.0`; "68.6 cm" -> `27.0`; "23.8 inch" -> `23.8` |
| 3 | refresh_rate | Highest refresh rate **at native resolution, without overclock**, whole number in Hz | "144Hz, 155Hz OC" -> `144` |
| 4 | resolution | Native resolution as `WIDTHxHEIGHT` | "2560 x 1440" -> `2560x1440` |
| 5 | color | One of: black, white, silver, grey, other | "Midnight Black" -> `black` |
| 6 | panel_type | One of: IPS, VA, TN, OLED, other | "In-Plane Switching", "Rapid IPS" -> `IPS` |
| 7 | ports | Count per type, fixed order, `TYPE:N` joined by `; ` | `HDMI:2; DP:1; USB-C:1; USB-C up:1` |
| 8 | dimensions | Without stand, `W x H x D` in cm, 1 decimal. Convert mm and inches. | `61.1 x 36.6 x 5.3` |

### Field details

**Brand:** sub-brands are kept as their own brand (Alienware stays Alienware). The brand list is a small file in the repo; a name not on the list is kept as written and flagged.

**Refresh rate (decided 2026-12-02):** one number: the highest refresh rate at the native resolution, without overclock. Dual-mode monitors (e.g. 160Hz at 4K, 320Hz at Full HD) give the native-resolution value (160). Overclock values (e.g. 155Hz OC) are not used. Other modes and overclock values stay in the raw text and evidence, not in the value. A range ("48Hz - 120Hz", variable refresh) gives its top value, 120 (VR, 2026-12-07).

**Ports (decided 2026-12-02):** inputs and outputs both count. "1 x DP 1.4, DP Out" is DP: 2, as Icecat counts it.

**Ports split (VR, 2026-12-07):** USB-C and USB-A count **downstream** sockets only (for devices), as Icecat counts them. The upstream socket (the cable to the computer) is its own type, by shape: `USB-C up` or `USB-B up`. Thunderbolt is its own type, not also USB-C or DP. Why: Thunderbolt and plain USB-C differ in speed and video support, and the upstream port is a real spec a customer should see. An "every socket" rule was written earlier the same day and withdrawn (it contradicted the key).

**Resolution:**
- Explicit pixel numbers always beat names. "Ultrawide WQHD 3440 x 1440" -> `3440x1440`.
- Names are used only when no pixel numbers are given, and only these:

| Term | Resolution |
|---|---|
| Full HD, FHD, 1080p | 1920x1080 |
| QHD, WQHD, 1440p (not ultrawide) | 2560x1440 |
| UWQHD, Ultrawide WQHD | 3440x1440 |
| 4K, UHD | 3840x2160 |

**Color:** if the color name contains a base color word (black, white, silver, grey or gray), use that. Otherwise `other`. If several colors are listed ("Black, Silver"), the first base color wins (this is how the answer key is read). The raw name is kept in `color_raw`.

**Color in the pipeline (VR, 2026-12-07):** if the model's color quote names two or more base colors (a page covering black and white versions, or a two-tone product), nothing is filled; status `partial`, flagged for review. Which one this product is can't be told from the text.

**Panel type:**

| Text | Maps to |
|---|---|
| IPS, Rapid IPS, Fast IPS, Nano IPS, AH-IPS, IPS Black, In-Plane Switching, AHVA, PLS | IPS |
| VA, MVA, PVA | VA |
| TN, TN+Film | TN |
| OLED, QD-OLED, WOLED | OLED |
| Any other named panel type (e.g. Acer's WVA) | other (answer key only) |

LED, Mini-LED, LCD and TFT describe the backlight or display, not the panel. On their own they give `not_found`, not a panel type. In the answer key they count as "no answer" (field skipped).

**Panel type in the pipeline (VR, 2026-12-07):** only IPS, VA, TN or OLED is filled. Anything else ("178° wide-view angle", WVA) is left empty (`not_found`, noted, not flagged). QLED is a color layer on an LCD panel, not a panel type.

**Ports:**
- Types, in this order: HDMI, DP (DisplayPort), USB-C, USB-A, USB-C up, USB-B up, Thunderbolt, VGA, DVI, Audio.
- USB-C that carries video still counts as USB-C, not DP. Thunderbolt counts as Thunderbolt only.
- A headphone or audio jack counts as Audio.

**Dimensions:** only the without-stand size. If only the with-stand size is given, status is `not_found`. Never mix the two. When the quote holds both rows ("544.3 x 374.5 x 213.9; Without stand: 544.3 x 322.2 x 53.3"), the value must be the without-stand row, else `rejected` (VR, 2026-12-07).

**Resolution vs aspect ratio (2026-12-07):** if the source text states an aspect ratio ("Aspect Ratio 16:9"), the resolution's shape must fit it within 5%, else `rejected`. Catches pages that copy text from another model (MSI MAG241CR: table 1920 x 1080, 16:9; paragraph "21:9 3840 x 1600").

**Refresh rate vs resolution (VR, 2026-12-08):** if the refresh rate's quote names pixel numbers and none of them is the product's resolution, the refresh rate is `rejected` (it likely belongs to another model on the same page).

## 4. Rules

### Where values come from (trust order, highest first)

Icecat is excluded (answer key).

1. Brand's own product page (Phase 2+)
2. Product name
3. Product description
4. Other web pages, e.g. retailers and spec databases (built in Phase 4b; values capped at medium confidence; reviews, blogs and forums not used)

The order of name vs description is provisional. Titles can be keyword-stuffed; descriptions can be vague. The conflict log in Phase 1 measures which is right more often.

### Rules for every value

1. **Evidence required.** Every value comes with a quote from the source. Code checks the quote actually appears in the source text. If the quote is missing or not found, the value is removed and status is `rejected`.
2. **Not found is explicit.** If the source doesn't state it, status is `not_found` and value is empty.
3. **Not found, not applicable and zero are different.** "No DisplayPort mentioned" is `not_found`. "DisplayPort: No" or "0 x DisplayPort" is a value of 0. A field that can't exist for the product is `not_applicable`. Never treat one as another.
4. **No guessing from memory.** Don't fill a value the model "knows" but the text doesn't say.
5. **No inferring.** Don't derive a field from other clues (price, model family, similar products).
6. **No variant borrowing.** Don't use data from a different variant or model number. Suffixes matter (27GP850-B is not 27GP850-W).
7. **Unit conversion is allowed** (cm to inches, mm or inches to cm). It is not an assumption.
8. **Mappings only from the spec.** e.g. "4K" to 3840x2160 is allowed because it is listed above. Anything not listed is an assumption.
9. **Conflicts:** when sources disagree, pick the higher-trust source, set status to `conflict`, record the losing value and its source, and lower confidence. Provisional: checked in Phase 1 (see decisions).
10. **Partial data:** if the text mentions a port type but not the count, record what is stated and set status to `partial`. Don't assume a count.

## 5. Scoring

### Answer key

Icecat's structured fields, hidden from the pipeline, normalized with the **same code** as the pipeline's output.

- **Screen size** comes from Icecat's inch value (changed 2026-12-07; it was the cm value converted, e.g. 54.5 cm = 21.5 instead of Icecat's 21.4). The cm value is used only when there is no inch value.
- **Corrections file** (`data/golden/corrections.csv`): when the answer key is found to be wrong, the fix goes here (product, field, Icecat value, correct value, source checked), never as a silent edit. The scorer applies it on top of Icecat. First candidate: Dell S2719DGF refresh rate (Icecat says 60 Hz), pending a check on Dell's own page.

### Evidence check

A quote counts as found if it appears in the source text after collapsing spaces and line breaks, ignoring upper or lower case. Nothing else is loosened.

### Outcomes per field

| Outcome | Meaning | Counts toward |
|---|---|---|
| Right | Matches the answer key (after normalization, within tolerance) | Accuracy, coverage |
| Wrong | Filled in, doesn't match | Accuracy (bad), coverage, hallucination rate |
| Not found | Left empty | Lowers coverage. Not a lie. |
| Rejected | Model's value failed the evidence check and was removed | Reported separately as caught inventions |

If the answer key itself has no value for a field, that field is skipped for that product.

### Metrics

- **Hallucination rate** = wrong / all fields scored
- **Accuracy** = right / (right + wrong)
- **Coverage** = (right + wrong) / all fields scored
- **Headline average:** the fields the engine fills itself, without brand (copied from the input, always right). The average with brand is still printed, to compare with Phases 1 to 4b (D78).
- **Rejected rate** = rejected / all fields scored (how often the evidence check caught an invention)

Reported per field and overall.

**Error type for wrong values:** each wrong value is tagged `near_miss` (screen size within 0.5 inch) or `wrong`. Accuracy stays strict; the report shows near misses separately, so rounding doesn't hide real errors.

### What counts as a match

| Field | Match rule |
|---|---|
| brand, color, panel_type, resolution | Exact, after normalization |
| refresh_rate | Exact (highest at native resolution, no overclock) |
| screen_size | Exact to the answer key. Marketing rounding (24 for 23.8) is wrong. |
| dimensions | Each of W, H, D within 1 cm |
| ports | Scored per port type (each type's count right or wrong). An answer key "No" counts as 0. |

### Golden set

- **Size:** about 200 monitors to finish Phase 0. Grow to 500 or more later.
- **Dev set:** we look at it while improving the pipeline.
- **Test set:** scored only at the end of each phase. Never tuned on.

### Human checks (two different jobs)

1. **Checking the answer key:** about 100 products hand-checked against the brand's own page, to measure how often Icecat itself is wrong. Done in Phase 1, before trusting any score.
2. **Reviewing pipeline output:** every product with `needs_review = true`, plus a random 10% of the rest. The random sample is what catches confident mistakes.

### Tests

1. **Code tests:** small automatic checks that run on every change, e.g. "27-inch" normalizes to `27.0`, "Fast IPS" to `IPS`, evidence check rejects a made-up quote.
2. **Golden set run:** the full pipeline on the dev or test set, producing the metrics above per field.

## 6. Out of scope for v1

- UI (parked; see Later)
- Web search and fetching pages (Phase 2+)
- Agents and an LLM judge (later phases)
- More than one category (monitors only)
- English only
- Reading data from images
- Writing marketing copy or descriptions
- Speed, parallel runs, cost tracking
- Retries and a network pause (Phase 5)

## 7. Phase 0 done criteria

1. ~~This spec is reviewed and agreed, including the normalization rules.~~ Done 2026-11-28 (v2).
2. ~~Icecat check~~ Done 2026-11-28: 4 of 5 sample monitors found, all 8 fields present (see decisions).
3. Golden set built: about 200 monitors fetched, input built by the leakage rule, answers hidden, split into dev and test.
4. Scorer code works: takes an output file and the answer key, prints the metrics per field.
5. About 10 code tests written and passing, for normalization and the evidence check.
6. **Dummy baseline runs through the scorer:** a fake pipeline that answers `not_found` for everything scores 0% coverage and 0% hallucination. This proves the scorer works before any real pipeline exists.

## Later (parked ideas)

**Lightweight UI (Phase 6 or 7):**
1. Upload a product file.
2. Preview the uploaded data.
3. Start enrichment, with status and progress.
4. Pause and resume if power or network drops.
5. Show failed or errored products.
6. After completion: sample preview, then export the full file.
