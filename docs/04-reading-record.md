# 4. The reading record

Every reading is written to one record. The schema is [`spec/reading-record.schema.json`](../spec/reading-record.schema.json).

| Field | Required | Meaning |
| --- | --- | --- |
| `reading_id` | Yes | A unique identifier |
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
| `illustrative` | No | True when the figures are invented for documentation |

## Rules

1. A contextual or external reading names at least one primitive.
2. A reading that draws on a stale primitive has `status` of `paused`.
3. A cause appears in the text only when `stressor.triggered` is true.
4. A comparator of `none` is not allowed. A reading with nothing to be set against is not a reading.
5. A nominal figure that depends on prices or the exchange rate is shown with its real figure.
6. The three text parts together run five sentences at most.

The audit checker tests rules 2 to 6. See [examples](../examples).
