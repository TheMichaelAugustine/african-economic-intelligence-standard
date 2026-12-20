# Conformance vectors

These files test an implementation of the audit, in any language. Each one holds a record, the day to test it on, and the findings the audit must report. An implementation that reports exactly the expected findings for every vector agrees with the reference engine.

You do not need the Python code to use them. Read each file, run your own audit, and compare.

## The format

```json
{
  "id": "e002-stale-not-paused",
  "rules": ["E002"],
  "description": "Prices read 51 days before today (limit 50) and the record is still current.",
  "today": "2026-12-10",
  "record": { "...": "an intelligence record" },
  "expect": { "errors": ["E002"], "warnings": [] }
}
```

| Field | Meaning |
| --- | --- |
| `id` | A short name for the vector. The file name adds a number for ordering |
| `rules` | The rules the vector is about. A vector that expects no findings can still be about a rule: it shows a case the rule allows |
| `description` | What the vector tests, in one sentence |
| `today` | The day the audit runs on. Freshness is measured from it |
| `record` | The record to audit. Most are intelligence records. Some are malformed on purpose |
| `expect.errors` | The error codes the audit must report, sorted, each once |
| `expect.warnings` | The warning codes the audit must report, sorted, each once |

## Passing a vector

An implementation passes a vector when the set of error codes it reports equals `expect.errors`, and the set of warning codes equals `expect.warnings`. Messages are not compared, and neither is the number of times a code is reported. Every code is listed in [`spec/rules.json`](../spec/rules.json).

When a record is malformed, the audit reports E001 and nothing else. It must not stop with an exception.

The vectors also agree with the JSON Schema: a record passes [`spec/intelligence-record.schema.json`](../spec/intelligence-record.schema.json), with date formats checked, exactly when its vector does not expect E001.

## What the text checks look for

E003, W001 and W004 look for phrases in the text. The phrases are listed under `patterns` in [`spec/rules.json`](../spec/rules.json). Each is a regular expression, matched case-insensitively and on word boundaries, against the `primary`, `context` and `note` joined by spaces. They are given by language: English, and French as a draft. The audit picks the lists for the record's `language`, and reports W008 for a registered language that has none. They are a first screen, not a reading of meaning.

## Running them with the reference engine

```bash
python -m unittest discover -s tests
```

The `VectorTests` in [`tests/test_standard.py`](../tests/test_standard.py) run every vector.

## Adding a vector

Write the expected findings from the rules, not from what the engine reports, then check that the engine agrees. If it does not, one of them is wrong, and the pull request should say which. Use invented figures and mark the record `"illustrative": true` where it is a well-formed record.

Licence: Apache 2.0, like the rest of the code and schemas.

## What the vectors cover in 0.5

There are 198 vectors. Numbers 001 to 042 are those of 0.2. Numbers 043 to 172 are those of 0.5.0, and 173 to 198 were added in 0.5.1. Together they cover:

- every one of the thirty-two measures, each with a passing case, and the cases that break the measure rules (E011, E016, and E001 for unknown, missing, extra and zero-divisor inputs);
- every one of the twenty-four areas, each with a passing exposure, and the cases that break the exposure rules (E012, W007, E001);
- the peer rules at their boundaries (E013, E014, E015);
- English, French and unregistered or planned languages (E003, W001, W004, W008, E001);
- all eight stressors triggering, the per-stressor default windows, and compound stressors (E010, E017);
- freshness at the limit and one day past it for the main primitives and variants, and the readings that never go stale;
- two records that exercise several of the new rules together.

Every expected result was written by hand and then checked against the reference engine, not generated from it.
