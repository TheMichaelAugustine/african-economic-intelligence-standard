# 4. The intelligence record

Every piece of economic intelligence is written to one record. The schema is [`spec/intelligence-record.schema.json`](../spec/intelligence-record.schema.json).

| Field | Required | Meaning |
| --- | --- | --- |
| `record_id` | Yes | A unique identifier |
| `kind` | Yes | `activity`, `contextual` or `external` |
| `primary` | Yes | The reading |
| `context` | Yes | The reading set against the operator's usual or a named outside reading |
| `note` | No | What the reading means for this operator. Omit it when any of its values is missing |
| `primitives` | Yes | The outside readings used, each with `primitive`, `as_of` and `stale_after`. Empty for an activity reading |
| `comparator` | Yes | What the reading is set against: `own_usual`, `outside_reading` or `previous_period` |
| `as_of` | Yes | The date of the reading |
| `confidence` | Yes | `high`, `medium` or `low`: the weakest link in the evidence chain |
| `stressor` | No | The stressor, whether its rule was met, and the links that moved |
| `figures` | No | `nominal` and `real` amounts with the currency and the basis |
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

The audit checker tests rules 2 to 7. See [examples](../examples).
