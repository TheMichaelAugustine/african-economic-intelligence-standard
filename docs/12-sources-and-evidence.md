# 12. Sources and evidence

## Two questions

The standard asks two different questions about every number in it.

1. **Where does the data come from, and may it be used?** That is the source question, and it is the adopter's to answer.
2. **How much do we know that this value is right?** That is the evidence question, and it is the standard's to answer about its own thresholds.

## Evidence status

Every limit, movement test and threshold in the registers carries an evidence status.

| Status | What it means |
| --- | --- |
| `proposed` | A value chosen from reasoning and the cadence of the source. Not yet checked against data |
| `sourced` | A value that follows from a named, published source or method |
| `tested` | A value checked against real readings or operator use, with the result published |

In v0.5 every value is `proposed`, and a test in the repository fails if any value is marked `tested` before a result exists. That test is changed only together with the published result it depends on.

### How a value moves up

- **From proposed to sourced.** Name the publication or method that sets the value, link it, and say which part of the value it explains. A freshness limit is sourced when it follows from a published release cadence plus a stated margin.
- **From sourced to tested.** Run the value against real readings, or with operators, using the [testing protocol](15-review-and-testing.md). Publish the result in the repository, including where the value failed. A value that passes is `tested`. A value that fails is revised and goes back to `proposed`.

## The source register

The standard names source types, not products. An adopter who ingests data keeps a source register of its own. The standard does not require a format, but a useful register has, for each source:

| Field | What it says |
| --- | --- |
| Code | A short identifier |
| Primitive and variant | What it feeds |
| Role | Primary, or secondary (a cross-check or fallback) |
| Institution | Who publishes it |
| Method | How the adopter reads it: a file, a page, an API |
| Cadence and stale-after | How often it changes, and the limit from the primitive register |
| Licence status | `unknown`, `requested`, `confirmed`, `refused` or `not needed` |
| Reuse confirmation | The date of the written confirmation, if one was needed |
| Before ingestion | What must be true before any data is used |

An adopter should not ingest a source for commercial use while its licence status is `unknown`, `requested` or `refused`.

## Primary and secondary sources

- **A primary source** is the institution that publishes the figure: the central bank for its policy rate, the statistics office for its price index.
- **A secondary source** is a cross-check or a fallback. It never produces an official figure. A reading that relies on a secondary source says so.
- **A cross-check that disagrees** with its primary source pauses the readings that depend on them, until someone has looked.

## When sources disagree

Some conditions have more than one honest reading. The official and the parallel exchange rate are the main case. The rule is:

1. Show both, each with its own date.
2. Never replace one with the other.
3. Name the method of each. A parallel rate is a private observation, not a rate anyone is guaranteed.

## Freshness and failure

A reading past its limit is stale, and a record that draws on it is paused. When a source fails, keep the last good reading with its own date. Do not show it as today's.

## Sources the standard cannot check

The audit checks dates, rules and recomputation. It does not check that a figure is right. Whether a data source is accurate is the adopter's responsibility, and a Level 3 review is where a person looks at it. See [review and testing](15-review-and-testing.md).
