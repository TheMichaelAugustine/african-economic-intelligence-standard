# Changelog

## Unreleased

- New `CREDITS.md`: authorship, technical execution, and how to cite the standard.
- The specification is now shipped inside the package. Before this change, `pip install .` (without `-e`) gave a tool that could not find its own register and crashed on every audit. CI now tests an installed copy.
- New `spec/rules.json`: the register of audit findings, with each code's severity and the conformance level it blocks. The engine takes severities and the Level 1 blockers from it, so they are defined in one place.
- The engine reads the allowed values of `kind`, `confidence`, `status`, `economy` and `comparator.type`, and the required fields, from the record schema instead of keeping its own copies. Tests fail if the schema and the registers disagree.
- The record schema requires `variant` for FX and Markets, which have no default variant.
- Records can be recomputed. `figures.index_then` and `figures.index_now` carry the index readings behind a real figure, and `stressor.observations` carries, for each link, whether it moved and when. The audit recomputes the real figure (new error E009) and reruns the trigger rule (new error E010), instead of trusting what the record states. A real figure or a triggered stressor without these inputs gets the new warning W006. Records rules 8 and 9 are added.
- Optional `standard_version` field on the record.
- New example, `contextual_stressor_ok.json`: a triggered price shock with its observations. `contextual_prices_ok.json` now carries its index readings.
- Conformance vectors, in `conformance/vectors/`: 42 language-neutral test cases, each a record, a day and the exact findings expected. Every rule in the register has at least one. An implementation in another language can run them to show it agrees with the reference engine. The test suite checks that the engine passes them all, and that the JSON Schema accepts exactly the records that do not expect E001.
- The phrase lists behind E003, W001 and W004 moved from the code into `spec/rules.json`, so that other implementations look for the same phrases.
- The record schema now enforces record rule 1: a contextual or external record names at least one primitive.
- A malformed record is reported as E001 instead of stopping the audit with an exception. Before this change, an FX reading with no variant, a primitive with no `as_of`, or a field of the wrong type crashed the checker.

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
