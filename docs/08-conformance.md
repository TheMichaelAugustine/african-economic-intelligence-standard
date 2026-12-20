# 8. Conformance

A fintech, cooperative, NGO or researcher can claim that its output follows the standard. This page says what that claim means.

## Three levels

| Level | Name | What it means | Who checks it |
| --- | --- | --- | --- |
| 1 | Structured | Every record is complete and valid, and keeps to the five-sentence limit | The audit tool |
| 2 | Verified | No record breaks a rule of the standard, and every record names a country that has a profile | The audit tool |
| 3 | Audited | Level 2, plus a named outside reviewer who has tested a sample and published the result | A person, not the tool |

The reference tool can confirm Levels 1 and 2. It cannot confirm Level 3. It says so.

## What is tested

- Level 1 passes when no record has error E001 (missing or invalid field) or E005 (more than five sentences).
- Level 2 passes when no record has any error, and every record's `country` has a profile in the specification.
- Warnings do not block a level. They are listed so that a person can look.

Every finding code, its severity and the level it blocks are listed in [`spec/rules.json`](../spec/rules.json) and in [the record page](04-intelligence-record.md). A code is never reused for a different rule.

## Running it

```bash
aeis conformance examples/ --today 2026-12-10
aeis conformance my-records/ --minimum 2
```

The second command exits with a non-zero code when the records fall below Level 2, so it can run in a build.

## Level 3

Level 3 needs an independent reviewer, a sample, a hand recomputation and a published report. The protocol is in [review and testing](15-review-and-testing.md). A Level 3 claim names the version, the adopter, the date and a link to the report, and lasts 12 months or until the standard's minor version changes.

## Testing your own implementation

You can write your own audit, in any language, instead of using the reference tool. The [conformance vectors](../conformance) show whether it agrees with the standard. There are 198. Each is a record, a day and the findings the audit must report. An implementation that reports exactly those findings for every vector audits records the way the reference tool does. See [implementing the standard](16-implementing.md).

## Making a claim

A claim names the version of the standard and the level, for example: "Follows the African Economic Intelligence Standard v0.5, Level 2, tested on 2026-12-10 against the sample published at this link." A claim without a published sample is not a Level 2 claim.

## What conformance does not mean

It does not mean the figures are right. It means the output follows the standard's rules about evidence, comparison, freshness, causes, exposure, peers and language. Whether a data source is accurate is the adopter's responsibility.
