# 4. The intelligence record

Every piece of economic intelligence is written to one record. The schema is [`spec/intelligence-record.schema.json`](../spec/intelligence-record.schema.json).

| Field | Required | Meaning |
| --- | --- | --- |
| `record_id` | Yes | A unique identifier |
| `standard_version` | No | The version of the standard the record was written to, for example `0.3` |
| `kind` | Yes | `activity`, `contextual` or `external` |
| `primary` | Yes | The reading |
| `context` | Yes | The reading set against the operator's usual or a named outside reading |
| `note` | No | What the reading means for this operator. Omit it when any of its values is missing |
| `primitives` | Yes | The outside readings used, each with `primitive`, `as_of` and `stale_after`. Empty for an activity reading |
| `comparator` | Yes | What the reading is set against: `own_usual`, `outside_reading` or `previous_period` |
| `as_of` | Yes | The date of the reading |
| `confidence` | Yes | `high`, `medium` or `low`: the weakest link in the evidence chain |
| `stressor` | No | The stressor, whether its rule was met, the links that moved, and the `observations` the rule was applied to |
| `figures` | No | `nominal` and `real` amounts with the currency and the basis, and the `index_then` and `index_now` readings the real amount was computed from |
| `status` | Yes | `current` or `paused` |
| `country` | No | The two-letter code of the country whose [profile](06-country-profiles.md) applies. Required for Level 2 |
| `economy` | No | `personal` or `business`. See [personal and business economies](07-two-economies.md) |
| `cross_economy` | No | Present only when the record draws on both economies. `authorised` must be `true` |
| `illustrative` | No | True when the figures are invented for documentation |

## Rules

1. A contextual or external reading names at least one primitive.
2. A reading that draws on a stale primitive has `status` of `paused`.
3. A cause appears in the text only when `stressor.triggered` is true.
4. A comparator of `none` is not allowed. A reading with nothing to be set against is not a reading.
5. A nominal figure that depends on prices or the exchange rate is shown with its real figure.
6. The three text parts together run five sentences at most.

7. A record that draws on both economies carries `cross_economy` with `authorised` set to `true`.
8. When the record gives `index_then` and `index_now`, the real figure follows from them: `real = nominal × index_then ÷ index_now`, to within one unit of the currency.
9. A real figure, and a stressor marked as triggered, come with the inputs needed to recompute them.

The audit checker tests rules 2 to 9. Each rule's finding codes are listed in [`spec/rules.json`](../spec/rules.json). See [examples](../examples).

## Recomputing a record

A record should not ask to be believed. Where it states a result, it carries what the result was computed from, so that the audit, or anyone else, can work it out again:

- **The real figure.** `figures.index_then` and `figures.index_now` are the readings of the price index the real figure was computed with. If the real figure does not follow from them, the audit reports E009.
- **The stressor.** `stressor.observations` says, for each link that was tested, whether it moved beyond its threshold and on what date. The audit reruns the [trigger rule](03-stressors.md) on these, along the path for the record's `economy`, and reports E010 when its result differs from what the record states.

In this draft, a missing input is a warning (W006), not an error, so records written to v0.2 keep their conformance level. Whether it should become an error before v1.0 is an open question.
