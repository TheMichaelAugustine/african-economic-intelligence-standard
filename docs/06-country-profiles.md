# 6. Country profiles

The standard is African because each country has a profile. A profile says how the twelve primitives apply in that country: the geography they are measured at, how often they are published, what type of source each one needs, and which languages the plain-language rules have been tested in.

The profile does not hold data. It lists source types, not named providers. Choosing and licensing sources stays with each adopter.

The schema is [`spec/country-profile.schema.json`](../spec/country-profile.schema.json). Profiles live in [`spec/countries/`](../spec/countries), one file per country, named by its two-letter ISO 3166-1 code.

## What a profile holds

| Field | Meaning |
| --- | --- |
| `country`, `name` | The ISO code and the country's name |
| `currency` | The currency code and symbol |
| `languages` | The languages specified in this release and the languages planned |
| `primitives` | One entry for each primitive the profile specifies: its geography, publication cadence, source types and any variants |
| `not_yet_specified` | The primitives this profile does not yet cover. Every primitive is either specified or listed here |
| `status` | `draft`, `reviewed` or `stable` |

A primitive's freshness limit comes from the [primitive register](02-primitives.md) and applies in every country. A profile can describe a variant, such as the official and parallel exchange rate, but it cannot loosen a limit. Changing a limit is a change to the standard.

## Nigeria

Nigeria (`NG`) is the first complete profile. It specifies Prices, FX and Rates, which are the three primitives live in the reference engine. The other nine are listed as not yet specified. See [`spec/countries/NG.json`](../spec/countries/NG.json).

## Adding a country

1. Copy `NG.json` to a new file named with the country's code.
2. Fill in the currency and the languages.
3. For each primitive you can specify, state the geography, the cadence and the source types. List the rest in `not_yet_specified`.
4. Run the tests. They check that the profile matches the schema and that no primitive is missing or listed twice.
5. Open a pull request. A profile enters as `draft`, and a person who works in that country should review it before it moves to `reviewed`.

A record names its country in the `country` field. The audit checker warns when a record names a country that has no profile.
