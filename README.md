# African Economic Intelligence Standard

**Edition 0.5: the Economic-Life Intelligence Standard.**

An open standard, with reference code, for how economic intelligence is made, explained and checked for people and businesses in Africa. It says what evidence a statement about economic life needs, how an outside condition is tied to one operator's own records, how the statement is written so the operator can read it, and how anyone can test that it earned its confidence.

**Status: v0.5.1, a complete draft ready for independent review.** The whole of economic life is now specified: twelve primitives, twenty-four areas across the Personal Economy and the Business Economy, eight stressors, thirty-two recomputable measures and three country profiles. It has not yet been reviewed by outside reviewers or tested with operators, and every threshold is still marked as proposed. Nothing here is final. See the [roadmap](docs/09-roadmap.md) for what has to happen before v1.0.

## The problem

A trader can sell more than last month and be poorer, because prices, the exchange rate, fuel and the cost of borrowing moved while her records stayed flat. A family can earn the same and live worse because rent and food moved. The economy reaches people as headlines. Software increasingly explains it to them in confident language that nobody can verify. An operator has no way to tell evidence from storytelling.

## The idea

Economic intelligence reads three realities together:

1. **The operator's own activity**, against their own usual.
2. **The operator's position in the economy around them**: the same income, margin and stock, measured against prices, wages, fuel, rent, supply, demand, policy, the exchange rate and the cost of money.
3. **The economy itself**, moving for everyone.

Most systems hold only the first. This standard defines how to bring the three together, and the rules a record must meet before it reaches an operator.

## What 0.5 adds: the whole of economic life

Version 0.2 checked whether one reading was valid. Version 0.5 specifies how an operator's whole economy is understood.

- **Twelve primitives, all specified.** Prices, Rent, Fuel and Supply (costs); Wages, Markets, Demand and Peers (income and trade); FX and Rates (money); Policy and Infrastructure (the rules and services an operator depends on). Money is two of the twelve. See [primitives](docs/02-primitives.md).
- **Twenty-four areas of economic life.** Six in the Personal Economy (Lifestyle, Assets, Investments, Finance, Livelihood, Family and care) and eighteen in the Business Economy, in three groups: Commerce, Organisation and Money. Finance is five of the twenty-four, and a test fails if it ever passes a quarter. See [the two economies](docs/07-two-economies.md).
- **The Exposure model.** How an outside condition is tied to the operator's own records, stated and audited. See [exposure](docs/10-exposure-model.md).
- **Thirty-two recomputable measures.** Real income, margin, power availability, delivery times, repeat customers, team hours, supplier lead times, runway and more. Six count as finance. Each has a formula and a tolerance, each recomputed by the audit. See [measures](docs/11-measures.md).
- **All eight stressors at full detail**, with their own windows, thresholds and the areas they reach, and a rule for several stressors at once. See [stressors](docs/03-stressors.md).
- **Sources and evidence.** Every threshold says whether it is proposed, sourced or tested. See [sources and evidence](docs/12-sources-and-evidence.md).
- **Peers and privacy.** A minimum group size, a limit on the attributes that define a group, and a consent rule, all checked by the audit. See [peers](docs/13-peers-and-privacy.md).
- **Three countries and a language register.** Nigeria, Ghana and Kenya, and phrase lists in English and, as a draft, French. See [country profiles](docs/06-country-profiles.md) and [languages](docs/14-languages.md).
- **Review and testing protocols**, so that Level 3 and operator testing mean the same thing everywhere. See [review and testing](docs/15-review-and-testing.md).
- **198 conformance vectors**, up from 42, and a guide to [implementing the standard](docs/16-implementing.md) in another language.

## What is in this repository

| Path | What it is | Licence |
| --- | --- | --- |
| [`docs/`](docs) | The standard, written in plain language | CC BY 4.0 |
| [`spec/primitives.json`](spec/primitives.json) | The register of twelve economic primitives, with variants, freshness limits, movement tests and peer rules | CC BY 4.0 |
| [`spec/economy-areas.json`](spec/economy-areas.json) | The twenty-four areas of economic life and what each is exposed to | CC BY 4.0 |
| [`spec/measures.json`](spec/measures.json) | The thirty-two recomputable measures | CC BY 4.0 |
| [`spec/stressors.json`](spec/stressors.json) | The eight stressors, their paths, windows, thresholds and the trigger rule | CC BY 4.0 |
| [`spec/rules.json`](spec/rules.json) | The register of audit findings: each code, its severity and the conformance level it blocks | CC BY 4.0 |
| [`spec/languages.json`](spec/languages.json) | The languages the standard knows and how far each is specified | CC BY 4.0 |
| [`spec/intelligence-record.schema.json`](spec/intelligence-record.schema.json) | The JSON Schema for an intelligence record | Apache 2.0 |
| [`spec/countries/`](spec/countries) | One profile per country: Nigeria, Ghana and Kenya | CC BY 4.0 |
| [`src/aeis/`](src/aeis) | The reference engine and audit checker, in Python with no dependencies | Apache 2.0 |
| [`conformance/`](conformance) | Test vectors any implementation of the audit can run, in any language | Apache 2.0 |
| [`examples/`](examples) | Sample records, some that pass and one that fails each rule | Apache 2.0 |
| [`tests/`](tests) | Tests for the engine, the registers and the checker | Apache 2.0 |

## The rules, in short

- **Deterministic first.** Every record is computed from named conditions and the operator's own records. It can be traced to its evidence.
- **Recompute, never trust.** A record that states a real figure, a measure or a triggered stressor carries the inputs, and the audit works the result out again.
- **Own history first.** Operators are compared with themselves before anyone else. Peer comparison opens only for a group that cannot identify anyone, and only with consent.
- **A cause only when a rule is met.** A stressor is asserted only when at least two links on its path moved beyond their threshold, in the same window and in order. Otherwise the record says two things moved together and names no cause.
- **Stale means paused.** Every outside reading carries its date and a freshness limit. A record that has aged past its limit is paused, not shown as current.
- **Truth across time.** A nominal figure is shown with what it is worth in today's prices.
- **Bound to the operator's own record.** An exposure names the area of economic life, the primitive and the basis for its share. The register says which bindings are allowed.
- **Describe, never advise or predict.** Records say what is happening and what it means. They do not tell the operator what to do, and the standard makes no predictions.
- **Plain language.** Three parts, five sentences at most.

## Africa first, one country at a time

Each country has a [profile](docs/06-country-profiles.md) that says how the twelve primitives apply there: the geography, the publication cadence and the type of source each needs. Nigeria is the reference profile. Ghana and Kenya were added in 0.5 to test that the standard is not tied to one country. Anyone can add another by pull request.

## Personal and business economies

Operators often run both. A record names its economy, and a record in one economy does not draw on the other unless the operator has authorised it. The standard names twenty-four areas across the two economies. See [personal and business economies](docs/07-two-economies.md).

## Conformance

A builder can claim Level 1 (Structured), Level 2 (Verified) or Level 3 (Audited). The tool confirms the first two. See [conformance](docs/08-conformance.md).

```bash
aeis conformance examples/activity_ok.json examples/contextual_prices_ok.json --today 2026-12-10 --minimum 2
```

## Try the tools

You need Python 3.9 or later. There are no other dependencies.

```bash
git clone <this repository's URL>
cd african-economic-intelligence-standard
pip install -e .

# a record that follows the standard
aeis audit examples/contextual_prices_ok.json --today 2026-12-10

# a record that breaks it
aeis audit examples/fails_stale_and_cause.json --today 2026-12-10

# work out a measure from its inputs
aeis measure margin_percent --input revenue=500000 --input cost=380000

# list the twenty-four areas of economic life, or the measures
aeis areas
aeis areas --economy business
aeis areas --measures
```

The audit of the failing example reports a stale source that was not paused, a cause named without a triggered stressor, and a missing comparator, plus warnings for advice, prediction and a missing real figure. It exits with a non-zero code, so it can run in a build pipeline.

Run the tests with `python -m unittest discover -s tests`.

## Use it in your own product

You can adopt the standard without using this code. Write each record to the [record schema](spec/intelligence-record.schema.json), apply the [trigger rule](docs/03-stressors.md), and run `aeis audit` on your output in testing. Or write your own audit in any language and prove it agrees with the reference by passing the [conformance vectors](conformance). See [implementing the standard](docs/16-implementing.md). The example figures in this repository are invented. The primitives register lists limits, not data sources: choosing and licensing sources is up to each adopter.

## What the standard does not publish

The standard defines how an exposure is stated and audited. It does not publish any calibrated weights, learned effects or models of how conditions change outcomes. An adopter brings its own. The maintainer's company keeps its own calibrations private, and says so here so that reviewers can weigh it. See [exposure](docs/10-exposure-model.md).

## Disclosure

This repository is maintained by Michael Augustine, who is also the founder of Juliana Systems Limited, a company that applies this approach in a commercial product. The standard is published separately so that it is not owned by one vendor. See [GOVERNANCE.md](GOVERNANCE.md).

## Credits

The African Economic Intelligence Standard is designed by Michael Augustine and fully attributed to him. See [CREDITS.md](CREDITS.md) for authorship, the tools used in its technical execution, and how to cite it.

## Contributing

Reviews, challenges and adoption reports are welcome, especially from people who build for operators or who work with them. Read [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Code and schemas: Apache License 2.0, see [LICENSE](LICENSE). Documents and specification data: Creative Commons Attribution 4.0, see [LICENSE-DOCS.md](LICENSE-DOCS.md).
