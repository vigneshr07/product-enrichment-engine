# Spec: Monitor enrichment pipeline

Status: draft v1 (Phase 0)

## 1. Goal

Fill 8 product fields for a list of computer monitors, for a catalog team.

**A wrong value is worse than a blank one.** The pipeline says "not found" rather than guess.

Success is measured per field on the golden set:
- **Accuracy:** of the values filled in, how many are right.
- **Coverage:** of all fields, how many got filled in.

**Long-term goal:** product name and description in, verified fields out, using web sources. We build up to it in phases:

| Phase | Where values come from | Question it answers |
|---|---|---|
| 1 | Only the input text (name, description) | How much can we get from the input alone? (baseline) |
| 2 | Input text plus a saved local library of web pages (RAG) | How much does outside data add, and how often do we match the wrong product? |
| 6 and 7 | Live web search, possibly run by an agent | Does live search beat the fixed pipeline, and at what cost? |

## 2. Input

One CSV file, one row per product:

| Column | Required | Notes |
|---|---|---|
| product_id | yes | Our own ID, unique per row |
| name | yes | Product title |
| description | no | Free text, may be empty |
| model_number | no | e.g. U2720Q |
| gtin | no | UPC/EAN barcode, often missing |

For testing, input rows are built from Icecat: we keep the title, description, model number and GTIN, and **hide all structured spec fields**. The hidden fields are the answer key.

**Icecat is never a source for the pipeline.** It is the answer key. Using it as a source would score Icecat against itself.

## 3. Output

One CSV file, one row per product, with these columns for **each** of the 8 fields:

| Column | Meaning |
|---|---|
| `<field>_value` | Normalized value, or empty |
| `<field>_status` | `found`, `not_found`, or `conflict` |
| `<field>_evidence` | The exact text snippet the value came from |
| `<field>_source` | Where the snippet came from: `name`, `description`, or a page URL (Phase 2+) |
| `<field>_conflict` | The losing value and its source, if sources disagreed |
| `<field>_model_confidence` | The model's own confidence (0 to 1). Recorded, not trusted. Real confidence is built and calibrated in Phase 3. |

Plus, per product: `product_id`, `run_id`, `model`, `timestamp`, `error` (empty if none).

### The 8 fields

| # | Field | Normalized format | Examples |
|---|---|---|---|
| 1 | brand | Standard brand name | "DELL", "Dell Inc." -> `Dell` |
| 2 | screen_size | Number in inches, 1 decimal. Convert cm. | "27-inch" -> `27.0`; "68.6 cm" -> `27.0` |
| 3 | refresh_rate | **Maximum** refresh rate, whole number in Hz (not the "native" 60 Hz) | "144Hz" -> `144` |
| 4 | resolution | `WIDTHxHEIGHT` | "2560 x 1440" -> `2560x1440` |
| 5 | color | One of: black, white, silver, grey, other | "Midnight Black" -> `black` |
| 6 | panel_type | One of: IPS, VA, TN, OLED | "In-Plane Switching", "Rapid IPS" -> `IPS` |
| 7 | ports | Count per type, fixed order, `TYPE:N` joined by `; ` | `HDMI:2; DP:1; USB-C:1` |
| 8 | dimensions | Without stand, `W x H x D` in cm, 1 decimal. Convert mm. | `61.1 x 36.6 x 5.3` |

Allowed name-to-resolution mappings (only these):

| Term | Resolution |
|---|---|
| Full HD, FHD, 1080p | 1920x1080 |
| QHD, WQHD, 1440p | 2560x1440 |
| 4K, UHD | 3840x2160 |

Port type names: HDMI, DP (DisplayPort), USB-C, USB-A, VGA, DVI, Audio.

## 4. Rules

### Where values come from (trust order, highest first)

Icecat is excluded (answer key).

1. Brand's own product page (Phase 2+)
2. Product name
3. Product description
4. Other web pages, e.g. retailers (Phase 2+)

### Rules for every value

1. **Evidence required.** Every value comes with a quote from the source. Code checks the quote actually appears in the source text. No quote, or quote not found, means the value is rejected and set to `not_found`.
2. **Not found is explicit.** If the source doesn't state it, status is `not_found` and value is empty.
3. **No guessing from memory.** Don't fill a value the model "knows" but the text doesn't say.
4. **No inferring.** Don't derive a field from other clues (price, model family, similar products).
5. **No variant borrowing.** Don't use data from a different variant or model number.
6. **Unit conversion is allowed** (cm to inches, mm to cm). It is not an assumption.
7. **Mappings only from the spec.** e.g. "4K" to 3840x2160 is allowed because it is listed above.
8. **Conflicts:** when sources disagree, pick the higher-trust source, set status to `conflict`, record the losing value and its source, and lower confidence. Provisional: checked in Phase 1 (see decisions).
9. **Partial data:** if the text mentions a port type but not the count, record what is stated and mark it partial in the evidence. Don't assume a count.

## 5. Scoring

### Answer key

Icecat's structured fields, hidden from the pipeline. About 100 products are also hand-checked to measure how often Icecat itself is wrong.

### Three outcomes per field

| Outcome | Meaning | Counts toward |
|---|---|---|
| Right | Matches the answer key (after normalization, within tolerance) | Accuracy, coverage |
| Wrong | Filled in, doesn't match | Accuracy (bad), coverage |
| Not found | Left empty | Lowers coverage. Not a lie. |

If the answer key itself has no value for a field, that field is skipped for that product.

**Error type for wrong values:** each wrong value is tagged `near_miss` (screen size within 0.5 inch) or `wrong`. Accuracy stays strict; the report shows near misses separately, so rounding doesn't hide real errors.

### What counts as a match

| Field | Match rule |
|---|---|
| brand, color, panel_type, resolution | Exact, after normalization |
| refresh_rate | Exact (maximum refresh rate) |
| screen_size | Exact to the answer key. Marketing rounding (24 for 23.8) is wrong. |
| dimensions | Each of W, H, D within 1 cm |
| ports | Scored per port type (each type's count right or wrong) |

### Golden set split

- **Dev set:** we look at it while improving the pipeline.
- **Test set:** scored only at the end of each phase. Never tuned on.

### Tests

1. **Code tests:** small automatic checks that run on every change, e.g. "27-inch" normalizes to `27.0`, evidence check rejects a made-up quote.
2. **Golden set run:** the full pipeline on the dev or test set, producing accuracy and coverage per field.

## 6. Out of scope for v1

- UI (parked; see Later)
- Web search and fetching pages (Phase 2+)
- Agents and an LLM judge (later phases)
- More than one category
- Speed, parallel runs, cost tracking
- Pause and resume, retries (Phase 5)

## 7. Phase 0 done criteria

1. This spec is reviewed and agreed.
2. ~~Icecat check~~ Done 2026-11-28: 4 of 5 sample monitors found, all 8 fields present (see decisions).
3. Golden set built: about 500 monitors fetched, input text separated from hidden answers, split into dev and test.
4. Scoring rules written (section 5).
5. About 10 code tests written for normalization and the evidence check.

## Later (parked ideas)

**Lightweight UI (Phase 6 or 7):**
1. Upload a product file.
2. Preview the uploaded data.
3. Start enrichment, with status and progress.
4. Pause and resume if power or network drops.
5. Show failed or errored products.
6. After completion: sample preview, then export the full file.
