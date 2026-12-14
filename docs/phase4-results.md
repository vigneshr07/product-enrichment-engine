# Phase 4 results: model benchmark, eval tool, LLM-as-judge (2026-12-13 to 2026-12-14)

Phase 4 asked one question: **does a different local model make the pipeline better?** Better means more right values, fewer invented ones, more fields filled, or less work for the reviewer, at a speed the Mac can live with. Two side questions: what does a real eval tool add over our own scorer, and can a second model grade the first one's answers?

**Signed off by VR 2026-12-14.**

Decisions: `docs/decisions.md` D50 to D62. Assumptions checked here: `docs/assumptions.md` #26 to #30, and the #10 note.

**In one line:** four models tie on accuracy, hallucination and coverage; the 4B Instruct stays (D58). Coverage is held down by missing manufacturer pages, not by the model, so the next step is page coverage (Phase 4b), not a bigger model.

## How the comparison was kept fair
- **One change at a time (D52):** every model ran on prompt p4 unchanged, thinking off except in the run that tests thinking. Caveat: p4 was tuned on the 4B's mistakes (#26), so it leans slightly toward the 4B.
- **Tie rule (D51):** with 100 products and an answer key that is wrong now and then, a gap under about 3 points is a tie. The values where models disagreed with the answer key were hand-checked.
- **Same scorer for every model;** test scored once per model, at the end.
- **A prediction written down before each meaningful run,** compared with the result afterwards (criterion 5).

## Models tried
| Model | What it tests | Size |
|---|---|---|
| Qwen3 4B Instruct 2507 (Q4) | the current pipeline model | 2.5 GB |
| Qwen3 8B (Q4, thinking off) | model size | 5.2 GB |
| Qwen3 4B Thinking | reasoning before answering | 2.5 GB |
| Gemma 3 12B (Google) | another model family, larger than the 8B | 8.2 GB |

8-bit (Q8) and a hosted free-tier model were parked (D50), then closed and moved to Phase 6 (D59). No paid models.

## Results on 20 dev products (all four models)
`--only-present` scoring, same 20 products.

| | 4B Instruct | 8B | 4B Thinking | Gemma 3 12B |
|---|---|---|---|---|
| Accuracy | 97.4% | 94.9% | 97.0% | 97.3% |
| Hallucination | 1.2% | 1.9% | 1.2% | 1.2% |
| Coverage | 54.9% | 55.0% | 54.0% | 53.8% |
| Rejected by code checks | 9.9% | 24.0% | 6.8% | 17.8% |
| To review (of 20) | 12 | 14 | 12 | 14 |
| Seconds per product, text tier | about 8.5 | about 10 | about 173 | about 22.5 |

**Read it like this:** every quality gap is under 3 points, so all four tie. The differences that remain are speed and review work. Thinking takes about 20 times as long for nothing measurable.

## The 8B on all 100 dev and 100 test
| | 4B dev | 8B dev | **4B test** | **8B test** |
|---|---|---|---|---|
| Accuracy | 97.9% | 96.3% | **93.0%** | **91.0%** |
| Hallucination | 1.0% | 1.0% | **1.2%** | **1.9%** |
| Coverage | 47.2% | 46.7% | **41.3%** | **43.5%** |
| Rejected | 9.6% | 25.8% | **10.1%** | **23.9%** |
| To review (of 100) | 63 | 74 | **63** | **83** |
| Wrong-product page matches | 0 | 0 | **0 of 34** | **0 of 34** |

Confidence levels hold for the 8B on test about as well as for the 4B (criterion 3):

| Level | 4B test | 8B test |
|---|---|---|
| high | 98.7% | 98.2% (220 of 224) |
| medium | 92.2% | 91.6% (76 of 83) |
| low | 84.6% | 78.6% (22 of 28) |

One 8B timeout on dev and one on test.

## Finding 1: bigger models fill empty fields with the wrong kind of value
When the seller text has no screen size, the 4B leaves it empty. The 8B puts a resolution, aspect ratio or curvature there ("QHD", "1500R"); Gemma works the size out from the model name (GS27FA = 27) and once invented a quote. The code checks caught every case, so nothing wrong was published. The cost is review work: on fields with no page, the 8B gets 30.8% rejected, the 4B 4.4%.

## Finding 2: the bottleneck is the page library, not the model
| | With a usable manufacturer page | Without |
|---|---|---|
| Dev products | 38 of 100 | 62 |
| 4B coverage | 74.7% | about 27% |
| 8B coverage | 72.6% | about 28% |
| All four models, 20-product runs | 78.7% to 80.5% | 27% to 29% |

With a page, about 3 in 4 fields get filled; without one, about 1 in 4, whatever the model. More pages lift every model about equally (#30 does not hold). So the benchmark could not have found a coverage winner, and waiting for more pages would not change the model decision (D58). Assumption #28 (coverage is limited by the model) broke; nobody had written it down.

## Rejected fields: are the code checks too strict?
On the 38 dev page products the code checks blocked 69 values. Letting them all through: 27 right, 33 wrong, 9 unreadable. Coverage would rise to 92.8% but accuracy would fall to 85.7% and hallucination rise to 11.8%. More blocked values were wrong than right, so the checks earn their keep. Two fields stand out: dimensions (17 of 19 blocked were wrong, mostly page order, D61) and resolution (3 of 3 blocked were right). Both go into Phase 4b.

## Hand-check (D51)
**7 values on 3 dev products** where the models disagreed with each other, model names hidden. Right, of the values each filled:

| 4B Instruct | 4B Thinking | 8B | Answer key (Icecat) |
|---|---|---|---|
| 4 of 6 | 3 of 5 | 1 of 6 | 5 of 6 |

**32 values where the 4B or 8B disagreed with the answer key** (dev 13, test 19), hand-checked by VR for the judge:

| Answer key right | Model right | Neither | Can't tell |
|---|---|---|---|
| 22 | 6 | 2 | 2 |

**Read it like this:** when a model and Icecat disagree, Icecat is right about 2 times in 3. So our accuracy numbers are a little pessimistic, but most "wrong" values really are wrong. The model-right cases were mostly ports, where the page and Icecat count differently.

Field rules that came out of the hand-check: D57 (video ports count inputs only; DP out and HDMI out are their own types), D60 (reject a resolution quoted from "up to"), D61 (sort dimensions into width x height x depth), D62 (screen size stays strict: 44.5 is not 45). All four are built in Phase 4b.

## Eval tool: Promptfoo as a toy (D54)
10 dev products, 4B and 8B, run inside Promptfoo with Ollama.

| Check | 4B | 8B |
|---|---|---|
| Built-in "contains": resolution | 1 of 10 | 1 of 10 |
| Built-in "contains": color | 0 of 9 | 0 of 9 |
| Built-in "contains": screen size | 4 of 10 | 4 of 10 |
| All built-in checks pass | 0 of 10 | 0 of 10 |
| Our scorer as a Python check: no wrong value | 7 of 10 | 7 of 10 |

The built-in checks only test whether the answer contains the answer key's text. They fail an empty field (most of these products have thin seller text) and any value written differently from Icecat, and they can't map a name like "Full HD" to pixels. Our scorer counts an empty field as empty, not wrong, and reads values through the normalizer. So the built-in checks were far stricter than our scorer, and could not tell the models apart. The wrong values our scorer did find were the familiar ones: "Full HD" on a 2560 x 1440 monitor, a color written as "metal", and one product where the 4B read every port as 0. **Lesson:** a tool runs models side by side and reports; deciding what counts as right (Full HD = 1920 x 1080, port counts) is domain work we keep. Our scorer stays the source of truth.

## LLM-as-judge: Gemma 3 12B (D55)
The judge saw the field definition, the seller text, the saved page and two values labelled A and B in a fixed shuffled order. It answered A, B, same or can't tell, reasoning first. Gemma judged only Qwen answers, never its own.

**Result: it agreed with VR on 12 of 32 (38%).** No position bias (A 14 times, B 17). Assumption #27 broke; the judge is not used.

Why it missed, from its own reasoning on 4 rows:
- **Sources:** the Acer page was blocked and the seller text claimed "up to 4K", so 4K was defensible from what it was given.
- **Definitions:** nothing told it that "45-inch" marketing rounding loses to 44.5.
- **Instructions:** "no outside knowledge" stopped it from seeing that 11.5 cm can't be a monitor's height.
- **A real miss:** it counted a DisplayPort Out despite the inputs-only rule it was given.

**Lesson:** a judge reading the same text as the model it grades makes the same mistakes. Grading needs a check that differs in kind (a person, or rules in code). Retuning the judge on these same 32 values would only inflate its score.

## Predictions vs results (criterion 5)
| Run | Prediction | Result |
|---|---|---|
| 8B on dev | accuracy 96 to 97%, hallucination 2 to 3%, coverage above 55%, 2 times slower | accuracy right (96.3%); the rest wrong (1.0%, 46.7%, about 1.2 times slower) |
| Thinking | little difference | right |
| Gemma on 20 dev | accuracy about 97%, hallucination under 1%, coverage 60 to 65%, rejected under 8% | accuracy and time right; the rest wrong |
| Page split | the 4B does better with a page | direction right, but a tie |
| 8B on test | accuracy within 3 points of 93%; high about 96 to 97% | right; high 98.2% |
| Rejected fields | few blocked values would be right | 27 of 69 right: more than few, still fewer than wrong |
| Promptfoo | built-in checks more lenient than our scorer | wrong: far stricter |
| Judge | not asked (missed) | |

The pattern: predictions on accuracy were good; predictions that a bigger or smarter model would fill more fields were wrong every time, for the same reason (Finding 2).

## Done criteria (D53, agreed at the start of Phase 4; all met, signed off by VR 2026-12-14)
1. Each model run and scored like the 4B, dev first, then test once: **met for the 8B.** Thinking and Gemma stopped at 20 dev products, as agreed (D56: all 100 only if promising); neither was.
2. Side-by-side table: **met** (above).
3. Confidence levels hold for a new model: **met** (8B on test: high 98.2%).
4. Disagreements hand-checked (D51): **met** (7 values between models, 32 against the answer key).
5. Predictions compared with results: **met** (one run missed a prediction).
6. A model decision: **met**, D58: keep the Qwen3 4B Instruct.
7. Parked runs run or closed: **met**, D59: 8-bit closed, hosted moved to Phase 6.

Added during the phase: Promptfoo toy (D54, done), LLM-as-judge (D55, done, not used), Gemma as a third model (D56, done).

## What I'd change
- **Measure the bottleneck before benchmarking.** A simple split (coverage with and without a page) on saved runs would have shown on day one that no model could move coverage. The phase-start checklist now asks for it (CLAUDE.md rule 10).
- **Don't expect a second model to grade the first.** A judge needs a different kind of check, not a bigger version of the same one.

## Carried into Phase 4b
- Build D57, D60, D61; small code fixes (screen size "23.8-in", Chinese units, a size range check; color depth read as a color).
- Field definitions for VR to decide (ultrawide names, two-tone colors, mini DisplayPort, non-English quotes).
- Raise page coverage: name matching, Acer retry probe (network, ask first), URL search, multi-model pages.
- One 4B dev rerun; test scored once at the end of 4b. Plan: `docs/phase4b-plan.md`.
