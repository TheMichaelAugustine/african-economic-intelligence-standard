# African Economic Intelligence Standard

An open standard, with reference code, for how economic intelligence is made, explained and checked for small operators in Africa. It says what evidence a statement about the economy needs, how it is written so an operator can read it, and how anyone can test that it earned its confidence.

**Status: v0.2, an early draft.** The specifications are written and the reference code runs, but every threshold is an initial value that still has to be tested. Nothing here is final.

## The problem

A trader can sell more than last month and be poorer, because prices, the exchange rate and the cost of borrowing moved while her records stayed flat. The economy reaches small operators as headlines. Software increasingly explains it to them in confident language that nobody can verify. An operator has no way to tell evidence from storytelling.

## The idea

Economic intelligence reads three realities together:

1. **The operator's own activity**, against their own usual.
2. **The operator's position in the economy around them**: the same income, margin and stock, measured against prices, the exchange rate and the cost of money.
3. **The economy itself**, moving for everyone.

Most systems hold only the first. This standard defines how to bring the three together, and the rules an intelligence record must meet before it reaches an operator.

## What is in this repository

| Path | What it is | Licence |
| --- | --- | --- |
| [`docs/`](docs) | The standard, written in plain language | CC BY 4.0 |
| [`spec/primitives.json`](spec/primitives.json) | The register of twelve economic primitives, with freshness limits | CC BY 4.0 |
| [`spec/stressors.json`](spec/stressors.json) | The eight stressors, their paths and the trigger rule | CC BY 4.0 |
| [`spec/rules.json`](spec/rules.json) | The register of audit findings: each code, its severity and the conformance level it blocks | CC BY 4.0 |
| [`spec/intelligence-record.schema.json`](spec/intelligence-record.schema.json) | The JSON Schema for an intelligence record | Apache 2.0 |
| [`spec/countries/`](spec/countries) | One profile per country. Nigeria is the first | CC BY 4.0 |
| [`src/aeis/`](src/aeis) | The reference engine and audit checker, in Python with no dependencies | Apache 2.0 |
| [`conformance/`](conformance) | Test vectors any implementation of the audit can run, in any language | Apache 2.0 |
| [`examples/`](examples) | Sample records, some that pass and one that fails each rule | Apache 2.0 |
| [`tests/`](tests) | Tests for the engine and the checker | Apache 2.0 |

## The rules, in short

- **Deterministic first.** Every record is computed from named conditions and the operator's own records. It can be traced to its evidence.
- **Own history first.** Operators are compared with themselves before anyone else.
- **A cause only when a rule is met.** A stressor is asserted only when at least two links on its path moved beyond their threshold, in the same window and in order. Otherwise the record says two things moved together and names no cause.
- **Stale means paused.** Every outside reading carries its date and a freshness limit. A record that has aged past its limit is paused, not shown as current.
- **Truth across time.** A nominal figure is shown with what it is worth in today's prices.
- **Describe, never advise or predict.** Records say what is happening and what it means. They do not tell the operator what to do, and v0.2 makes no predictions.
- **Plain language.** Three parts, five sentences at most.

## Africa first, one country at a time

The standard has a profile for each country. A [country profile](docs/06-country-profiles.md) says how the twelve primitives apply there: the geography, the publication cadence and the type of source each needs. Nigeria is the first profile. Anyone can add another by pull request.

## Personal and business economies

Operators often run both. A record names its economy, and a record in one economy does not draw on the other unless the operator has authorised it. See [personal and business economies](docs/07-two-economies.md).

## Conformance

A builder can claim Level 1 (Structured), Level 2 (Verified) or Level 3 (Audited). The tool confirms the first two. See [conformance](docs/08-conformance.md).

```bash
aeis conformance examples/activity_ok.json examples/contextual_prices_ok.json --today 2026-12-10 --minimum 2
```

## Try the audit checker

You need Python 3.9 or later. There are no other dependencies.

```bash
git clone <this repository's URL>
cd african-economic-intelligence-standard
pip install -e .

# a record that follows the standard
aeis audit examples/contextual_prices_ok.json --today 2026-12-10

# a record that breaks it
aeis audit examples/fails_stale_and_cause.json --today 2026-12-10
```

The second command reports a stale source that was not paused, a cause named without a triggered stressor, and a missing comparator, plus warnings for advice, prediction and a missing real figure. It exits with a non-zero code, so it can run in a build pipeline.

Run the tests with `python -m unittest discover -s tests`.

## Use it in your own product

You can adopt the standard without using this code. Write each record to the [record schema](spec/intelligence-record.schema.json), apply the [trigger rule](docs/03-stressors.md), and run `aeis audit` on your output in testing. The example figures in this repository are invented. The primitives register lists limits, not data sources: choosing and licensing sources is up to each adopter.

## Disclosure

This repository is maintained by Michael Augustine, who is also the founder of Juliana Systems Limited, a company that applies this approach in a commercial product. The standard is published separately so that it is not owned by one vendor. See [GOVERNANCE.md](GOVERNANCE.md).

## Credits

The African Economic Intelligence Standard is designed by Michael Augustine and fully attributed to him. See [CREDITS.md](CREDITS.md) for authorship, the tools used in its technical execution, and how to cite it.

## Contributing

Reviews, challenges and adoption reports are welcome, especially from people who build for small operators or who work with them. Read [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Code and schemas: Apache License 2.0, see [LICENSE](LICENSE). Documents and specification data: Creative Commons Attribution 4.0, see [LICENSE-DOCS.md](LICENSE-DOCS.md).
