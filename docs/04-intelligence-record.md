# 4. The intelligence record

Every piece of economic intelligence is written to one record. The schema is [`spec/intelligence-record.schema.json`](../spec/intelligence-record.schema.json).

| Field | Required | Meaning |
| --- | --- | --- |
| `record_id` | Yes | A unique identifier |
| `standard_version` | No | The version of the standard the record was written to, for example `0.5` |
| `kind` | Yes | `activity`, `contextual` or `external` |
| `primary` | Yes | The reading |
| `context` | Yes | The reading set against the operator's usual or a named outside reading |
| `note` | No | What the reading means for this operator. Omit it when any of its values is missing |
| `primitives` | Yes | The outside readings used, each with `primitive`, an optional `variant`, `as_of` and `stale_after`. Empty for an activity reading |
| `comparator` | Yes | What the reading is set against: `own_usual`, `outside_reading`, `previous_period` or `peer_group` |
| `as_of` | Yes | The date of the reading |
| `confidence` | Yes | `high`, `medium` or `low`: the weakest link in the evidence chain |
| `stressor` | No | The stressor, whether its rule was met, the links that moved, the `observations` the rule was applied to, and `also_triggered` |
| `figures` | No | `nominal` and `real` amounts with the currency and the basis, and the `index_then` and `index_now` readings the real amount was computed from |
| `measures` | No | Recomputable [measures](11-measures.md): each with its `measure` id, its `inputs` and its `value`. Needs `economy` |
| `exposure` | No | How outside conditions touch the operator's own records: each with an `area`, a `primitive`, a `share` from 0 to 1 and a `basis`. Needs `economy`. See [exposure](10-exposure-model.md) |
| `peer_group` | When the comparator is `peer_group` | The `size` of the group, the `attributes` that define it and whether its members gave `consent`. See [peers](13-peers-and-privacy.md) |
| `language` | No | The language of the text. Default `en`. See [languages](14-languages.md) |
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
10. A stated measure follows from the inputs it carries, to within the measure's tolerance.
11. An exposure names an area of the record's economy and a primitive that the area is exposed to in the register, and the record reads that primitive.
12. A peer comparison is made against a group of at least the minimum size, defined by no more than the maximum number of attributes, and drawing only on consenting operators.
13. A measure is stated only in an economy for which the register defines it.
14. Text is checked in its own language. Where a language has no phrase lists, the audit says it did not check.
15. A record about one stressor does not list that stressor among the others that triggered.

The audit checker tests rules 2 to 15. Each rule's finding codes are listed in [`spec/rules.json`](../spec/rules.json) and below. See [examples](../examples).

## The findings

| Code | Severity | Blocks level | Record rule | Rule |
| --- | --- | --- | --- | --- |
| E001 | error | 1 | None | The record is complete and valid: every required field is present and every value is one the schema allows. |
| E002 | error | 2 | 2 | A record that draws on a primitive past its freshness limit has status 'paused'. |
| E003 | error | 2 | 3 | The text names a cause only when a stressor's trigger rule was met. |
| E004 | error | 2 | 4 | Every record has a comparator. A comparator of 'none' is not allowed. |
| E005 | error | 1 | 6 | The three text parts together run five sentences at most. |
| E007 | error | 2 | 3 | A stressor marked as triggered lists at least two links that moved. |
| E008 | error | 2 | 7 | A record that draws on both the personal and the business economy carries the operator's authorisation. |
| E009 | error | 2 | 8 | When a record gives the index readings behind its real figure, the real figure follows from them, to within one unit of the currency. |
| E010 | error | 2 | 3 | When a record gives the observations behind a stressor, rerunning the trigger rule on them gives the same result the record states. |
| W001 | warning | None | None | The text may give advice. Records describe; they do not advise. |
| W002 | warning | None | 5 | A nominal figure shown with a price-linked reading has its real figure beside it. |
| W003 | warning | None | 2 | A paused record has at least one primitive past its freshness limit. |
| W004 | warning | None | None | The text may predict. Predictions are out of scope in this version. |
| W005 | warning | None | None | The record names a country that has no profile in this release. |
| W006 | warning | None | 9 | A real figure or a triggered stressor comes with the inputs needed to recompute it. |
| E011 | error | 2 | 10 | When a record states a measure, the value follows from the inputs it carries, to within the measure's tolerance. |
| E012 | error | 2 | 11 | An exposure names an area of the record's economy and a primitive that the area is exposed to in the register. |
| E013 | error | 2 | 12 | A peer comparison is made against a group of at least the minimum size set in the register. |
| E014 | error | 2 | 12 | A peer group is defined by no more than the maximum number of attributes set in the register. |
| E015 | error | 2 | 12 | A peer comparison draws only on operators who have consented to it. |
| E016 | error | 2 | 13 | A measure is stated only in an economy for which the register defines it. |
| W007 | warning | None | 11 | An exposure names a primitive that the record does not use as a reading. |
| W008 | warning | None | 14 | The record is in a language that has no phrase lists in this release, so its text was not checked for causes, advice or predictions. |
| E017 | error | 2 | 15 | A record about one stressor does not list that same stressor among the others that triggered. Several stressors are reported side by side, never merged into one cause. |

## Recomputing a record

A record should not ask to be believed. Where it states a result, it carries what the result was computed from, so that the audit, or anyone else, can work it out again:

- **The real figure.** `figures.index_then` and `figures.index_now` are the readings of the price index the real figure was computed with. If the real figure does not follow from them, the audit reports E009.
- **The stressor.** `stressor.observations` says, for each link that was tested, whether it moved beyond its threshold and on what date. The audit reruns the [trigger rule](03-stressors.md) on these, along the path for the record's `economy`, and reports E010 when its result differs from what the record states.
- **A measure.** `measures` carries each measure's inputs. The audit works the value out with the register's formula and reports E011 when the stated value is outside the tolerance.

A missing input to a real figure or a triggered stressor is a warning (W006), not an error, so records written to earlier versions keep their conformance level. Whether it should become an error before v1.0 is an open question.

## What a structure check can and cannot catch

The JSON Schema and the audit agree on what is a malformed record. Every vector that expects E001 fails the schema, and every other vector passes it. The schema catches wrong variants for a primitive, unknown measures and areas, measures with missing or extra inputs, inputs a formula would divide by zero on, a share outside 0 to 1, and a peer comparison with no group. What the schema cannot say, such as whether a stated value follows from its inputs, is left to the audit rules above.
