# Changelog

## 0.5.1

A rebalance. 0.5.0 specified the whole of economic life at the top but let money carry most of what could be computed: 14 of its 16 measures were amounts of money or ratios of money. 0.5.1 corrects that. It changes no existing rule, record or vector, so every record valid under 0.5.0 stays valid.

- Sixteen new measures that are not about money: share of spending on essentials, share on family and care, income concentration, share of an asset's life used, power availability, connectivity uptime, days from order to delivery, deliveries on time, repeat customers, conversion rate, hours to answer a customer, team hours used, staff turnover, supplier lead time, days out of stock and growth in reach. There are now 32. Six count as finance.
- Four new areas: Livelihood and Family and care in the Personal Economy, and Suppliers and Logistics in the Business Economy. There are now 24: six personal and eighteen business. Five count as finance. The new areas are reached by the stressors that touch them.
- Every measure and every area now says whether it counts as finance (`counts_as_finance`).
- Four new tests fail if finance is more than a quarter of the measures, the areas, the passing measure vectors or the good examples. The rule is also written into the governance page.
- Six new examples, none of them finance, and 26 new conformance vectors (173 to 198), one for each new measure, one exposure for each new area, and the cases that break the new rules.
- The record schema accepts the new measures and areas, and still rejects measures with missing or extra inputs.
- The documentation tables for the areas and the measures are regenerated from the register.
- Not changed: no outside review and no operator testing has happened. Every threshold is still proposed.

## 0.5.0

The Economic-Life Intelligence Standard. A complete specification of economic life, ready for independent review. The standard keeps its name, repository and package. This edition is called the Economic-Life Intelligence Standard because it specifies the whole of an operator's economic life, not one reading at a time.

**The specification**

- All twelve primitives are specified: definition, unit, family, economies, geography, variants, freshness limits, movement test, publication lag, binding to the operator's records, source types and known limits. Variants were added for prices, rates, rent, fuel, supply, wages, markets, demand, policy and infrastructure. A reading that names no variant uses `default`, so records written to 0.2 stay valid. FX and Markets still need a named variant. Markets gains `fixed_income`.
- The register records the relationships between primitives, and the four families: costs, income and trade, money and environment.
- Twenty areas of economic life, in `spec/economy-areas.json`: four in the Personal Economy and sixteen in the Business Economy, with the primitives each is exposed to, the measures that apply and a depth of full or light.
- The Exposure model: records can state an `exposure`, with the area, the primitive, a share and a basis. New rules E012 and W007.
- Sixteen recomputable measures, in `spec/measures.json`, each with a formula, inputs, bounds and a tolerance. Records can state `measures`. New rules E011 and E016.
- All eight stressors carry a description, a default window (30 days, and 60 for demand shift and 90 for seasonality), thresholds for every signalling primitive and the areas they reach. Records can name other stressors in `stressor.also_triggered`. New rule E017.
- Peer rules: a minimum group size of 20, at most 3 defining attributes and consent. Records with a `peer_group` comparator state the group. New rules E013, E014 and E015.
- Evidence statuses (proposed, sourced, tested) on every limit, test and threshold. All are proposed.
- A language register, `spec/languages.json`, and a `language` field on the record. French phrase lists for E003, W001 and W004 as a draft. New warning W008 for a registered language without phrase lists.
- Country profiles for Ghana and Kenya, and a complete Nigeria profile covering all twelve primitives. A `review` field on every profile. The two new profiles are unreviewed and say so.
- Four record fields were added to the schema: `language`, `measures`, `exposure` and `peer_group`, along with the comparator type `peer_group`. The schema now rejects variants a primitive does not have, measures with missing or extra inputs and inputs a formula would divide by zero on.

**Documentation**

- Rewritten: overview, primitives, stressors, the record, plain language, country profiles, the two economies, conformance and the roadmap.
- New: the Exposure model, measures, sources and evidence, peers and privacy, languages, review and testing (the Level 3 protocol and the operator testing protocol), and a guide to implementing the standard.
- The roadmap now has gates for v1.0.

**Engine and tests**

- New `aeis.measures` module, with the formula for every measure. New commands `aeis measure` and `aeis areas`.
- The audit takes its phrase lists by language and its stressor window from the register.
- 172 conformance vectors, up from 42. Every expected result was written by hand before the engine was run on it.
- New tests for the registers, the areas, the measures, the profiles, the languages and the versions. Among them: the areas and measures agree both ways; every stressor `touches` entry is backed by an exposure; no area is exposed only to money; no language but English is marked specified; no threshold is marked tested.

**What 0.5 does not do**

- It has not been reviewed by an independent reviewer, and operators have not tested it. Every threshold is proposed.
- It does not publish calibrated weights or models of effect.
- Ghana and Kenya have not been checked by anyone in those countries.
- French has not been reviewed by a native speaker.

**Carried over from work since 0.2.0 that was not released before**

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
