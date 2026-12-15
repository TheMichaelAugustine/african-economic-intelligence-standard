# Changelog

## 0.2.0

The standard is renamed from the Open Economic Reading Standard to the African Economic Intelligence Standard.

- New name, package (`aeis`) and command (`aeis`). The record is now called the intelligence record, and `reading_id` is now `record_id`.
- Country profiles, with a schema and the first complete profile, Nigeria.
- Personal and business economy boundary: optional `economy` and `cross_economy` fields, and audit error E008.
- Conformance levels 1 to 3, with an `aeis conformance` command for levels 1 and 2.
- Audit warning W005 for a country with no profile.
- Four new documents: country profiles, personal and business economies, conformance, and a renumbered roadmap.
- 41 tests, up from 24.

## 0.1.0

First public draft.

- Primitive register with twelve primitives and initial freshness limits.
- Stressor rules: eight stressors, their paths, the trigger rule and the attribution rule.
- Intelligence record schema.
- Plain-language standard.
- Reference engine: freshness, stressor trigger rule, real value.
- Audit checker with six error checks and four warnings.
- Three examples and a test suite.
