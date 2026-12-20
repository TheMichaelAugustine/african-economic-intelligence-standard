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
| `primitives` | One entry for each of the twelve primitives: its geography, publication cadence, source types and the variants that apply |
| `not_yet_specified` | The primitives this profile does not yet cover. In v0.5 every profile specifies all twelve, so it is empty |
| `status` | `draft`, `reviewed` or `stable` |
| `review` | Whether someone in the country, independent of the maintainer, has reviewed the profile: `pending`, `in_progress` or `complete` |

A primitive's freshness limit comes from the [primitive register](02-primitives.md) and applies in every country. A profile can say which variants apply, such as the official and parallel exchange rate, but it cannot loosen a limit. Changing a limit is a change to the standard.

## The three profiles

| Country | Code | Currency | Languages specified | Languages planned | In-country review |
| --- | --- | --- | --- | --- | --- |
| Nigeria | `NG` | NGN | English | Nigerian Pidgin, Yoruba, Hausa, Igbo | Pending |
| Ghana | `GH` | GHS | English | Twi, Ga | Pending |
| Kenya | `KE` | KES | English | Swahili | Pending |

Nigeria is the reference country: the standard was first written against its sources. Ghana and Kenya were added in 0.5 to test that the standard is not tied to one country. They were written from the structure of the Nigeria profile and general knowledge of each country's institutions. Nobody in Ghana or Kenya has checked them, and they say so in their `review` field. A profile does not move to `reviewed` until a person who works in that country, and who does not work for the maintainer's company, has reviewed it.

## Adding a country

1. Copy `NG.json` to a new file named with the country's code.
2. Fill in the currency and the languages.
3. For each of the twelve primitives, state the geography, the cadence, the source types and the variants that apply.
4. Run the tests. They check that the profile matches the schema, that every primitive is specified once, and that every variant exists in the register.
5. Open a pull request. A profile enters as `draft` with `in_country_review` of `pending`.

A record names its country in the `country` field. The audit checker warns when a record names a country that has no profile.
