# Requirements: what the tool must do, and how it is measured

Short version, rewritten 2026-12-16 after Phase 5. The long Phase 0 version (with every monitor field rule) is in git history at commit `b9291d0`. How the tool behaves today: `docs/functional-spec.md`. Why each choice was made: `docs/decisions.md`.

## 1. Goal
**Vision:** a product content enrichment tool that makes it easy for catalog, content, e-commerce and merchandising teams to build complete, correct product content for their PIM (product information system) and their storefront, for any product category (D46, D80, D98).

**End state, built over the phases:** connected by API to a team's PIM, it pulls products, fills the fields their template asks for from their own content and the web, and shows each suggestion next to the current value. A person accepts or edits; accepted content flows to the storefront automatically. The enrichment step will become agentic: a model decides how to find and fill each product, with the same checks on every value. It is measured against the fixed pipeline on the same test products and answer key; the one that scores better becomes the default.

**Today:** a product file and a field list go in; filled, checked fields come out, each with its quote and source, plus a list of products for a person to review. Monitors were the first category only because they came with an answer key.

**A wrong value is worse than a blank one.** The tool leaves a field empty rather than guess, and sends doubtful products to a person.

**Targets:**
- **Coverage:** at least 95% in every category (D91). Below 95%, whether it is acceptable is a person's call after the run, not a rule in the tool.
- **Wrong values:** none goes out without review.
- **Accuracy:** at least 95% in every category (D97). When coverage and accuracy pull against each other, accuracy wins: a wrong value is worse than a blank one.

## 2. Who it is for (D80)
Non-technical catalog teams; any category, one category per run; at most about 100,000 products in total, in batches.

## 3. Input
- **Product file** (CSV, one row per product): `product_id` (unique, stable), `name` (the seller title), and optional `brand`, `model_number`, `gtin` (barcode), `description`. Bad rows are skipped and logged, never a crash.
- **Field list**, written per category before any page is seen: each field's name, kind (a choice from a list, a number with unit, a count) and a one-line rule. Monitor fields live in `enrichment/categories/monitors/settings.toml`; the Phase 5 categories in `validation/fields.py`.

## 4. Output
One row per product. For each field: the value, the raw text, a status (`found`, `not_found`, `rejected`, `conflict`, `partial`, `not_applicable`), the quote it came from, its source (name, description or page address), a reason when a check removed or doubted it, and a confidence level (high, medium, low). Per product: `needs_review` with the reasons, `overall_status`, and the run details (model, prompt version).

## 5. Rules for every value
1. Every value has a quote that appears word for word in the source; otherwise it is removed (`rejected`).
2. Not stated means `not_found`. Not found, zero and not applicable are different.
3. No guessing from memory, no inferring from other clues, no values from a different model or variant.
4. Unit conversion is allowed; word mappings only when the field list names them.
5. When sources disagree, the more trusted one wins (brand's own page, then the title, then the description, then other web pages) and the conflict is kept.
6. Values from a page that is not the brand's own are never above medium confidence.

## 6. How results are measured
- **Answer key:** kept apart from the tool. Monitors: Icecat's hidden spec fields (200 products, 100 dev, 100 test). Phase 5: VR's keys (30 products checked against brand pages; 75 products made with an LLM, D95).
- **Accuracy** = right / (right + wrong).
- **Coverage** = right / values the answer key knows (Phase 5 onward). Phases 1 to 4b used filled / all fields; the two are not directly comparable.
- **Wrong out unseen** = wrong values on products not sent to review. Target 0.
- Numbers within 0.5 or 1% count as right; choices must match exactly; a key "unknown" is left out of accuracy and coverage.
- **Every scored run reports the same set**, per category and overall, printed by the grader so none is skipped: accuracy; coverage against the target; filled and rejected; **calibration** (how often high, medium and low values are right); **review by reason** (low value, rejected fields, conflict or partial, the 20% medium sample, the random 10%) with how many wrong values each caught; wrong values out unseen; cost (credits, time). Added 2026-12-16 after Phase 5 first left out calibration and review reasons.
- Gaps under about 3 points are a tie at this size (D51). Test sets are scored once; a set used for tuning no longer counts as a test.

## 7. Not in scope now
The PIM and storefront connections and the accept screen (later phases); non-English input (not detected yet); reading images; writing descriptions; more than one product at a time. (Paid models were out of scope until Phase 7; one hosted judge is in use since D142, with a spending stop in code.)
