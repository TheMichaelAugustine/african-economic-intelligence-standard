# 16. Implementing the standard

You do not need the Python code to follow the standard. This page is for someone writing their own audit, in any language, who wants to show that it agrees with the reference.

## What to read

| File | What it gives you |
| --- | --- |
| [`spec/intelligence-record.schema.json`](../spec/intelligence-record.schema.json) | The shape of a record, including per-primitive variants, per-measure inputs and bounds |
| [`spec/primitives.json`](../spec/primitives.json) | Freshness limits by variant, and the peer rules |
| [`spec/stressors.json`](../spec/stressors.json) | Paths by economy, default windows and the trigger rule |
| [`spec/measures.json`](../spec/measures.json) | Formulas, inputs, bounds and tolerances |
| [`spec/economy-areas.json`](../spec/economy-areas.json) | The allowed bindings of area to primitive |
| [`spec/languages.json`](../spec/languages.json) | The registered languages |
| [`spec/rules.json`](../spec/rules.json) | Every finding code, its severity, the level it blocks and the phrase lists |
| [`conformance/vectors/`](../conformance/vectors) | 198 test cases |

## The order of work

1. **Validate the structure.** Use the JSON Schema. A record that fails it is reported as E001, and nothing else is reported for it. The audit must not stop with an exception.
2. **Check freshness (E002, W003).** Use the limit for the reading's primitive and variant. A null limit never goes stale. A reading is stale when more than the limit has passed since `as_of`, so a reading exactly at its limit is not stale.
3. **Check the text.** Pick the phrase lists for the record's language (default `en`). If the language has none, report W008. Otherwise report E003 for a cause with no triggered stressor, W001 for advice and W004 for prediction.
4. **Check comparator and length (E004, E005).** Count sentences so that decimals and common abbreviations do not end one.
5. **Check the economy boundary (E008) and the country profile (W005).**
6. **Recompute (E009, E010, E011, W006).** Real figure, stressor trigger rule and measures. Use the stressor's own default window when the record gives none.
7. **Check the Exposure bindings (E012, W007), peers (E013, E014, E015), measure economy (E016) and compound stressors (E017).**

## Details that cause disagreement

- **Tolerances.** A measure agrees when it is within its tolerance, and the real figure when it is within one unit of the currency.
- **Phrase matching.** Each phrase is a regular expression, matched case-insensitively and on word boundaries. French phrases use accented letters, so use a Unicode-aware word boundary.
- **Windows.** The trigger rule's window is the record's `window_days`, then the stressor's `default_window_days`, then the trigger rule's `default_window_days`.
- **Order.** Moves must be in path order. Moves on the same day are in order.
- **Set comparison.** An implementation passes a vector when the set of error codes it reports equals the expected set, and the set of warning codes equals the expected set. Messages and counts are not compared.

## Proving agreement

Run every vector and compare. An implementation that reports exactly the expected codes for all 198 agrees with the reference engine. Publish the result with the version of the standard, the date and the implementation's version. A second implementation that passes every vector is one of the conditions in the [roadmap](09-roadmap.md) for v1.0.

## What the vectors cover

The vectors cover every finding code at least once, every measure with a passing case, every area with a passing exposure, every stressor with a passing trigger, freshness at the limit and one day past it for the main primitives and variants, every peer rule at its boundary, and language handling. They do not cover everything. Where you find a case they miss, open an issue with a record and the findings you think it should produce.
