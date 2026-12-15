# 2. Economic primitives

## What a primitive is

An economic primitive is a named outside condition, with a geography, a window, a lag and a freshness limit. The standard defines twelve. The machine-readable register is [`spec/primitives.json`](../spec/primitives.json).

A primitive is deliberately specific. Inflation is not a primitive. The movement in what this operator buys, in their own city, over their own window, is. A national average cannot tell a trader what changed for her this month. A specific reading can.

## The register

| Primitive | What it measures | Stale after |
| --- | --- | --- |
| Prices | Price level and change by category, applied to the operator's own basket | 50 days |
| FX | The local currency against the currencies that holdings, inputs or remittances touch, official and parallel | 5 days (official), 3 days (parallel) |
| Rates | Policy, lending and deposit rates | 3 days from the last check |
| Rent | Housing and commercial rent | 6 months |
| Fuel | Fuel and transport fares | 3 weeks |
| Supply | Availability, lead times and input prices for goods the operator buys | 4 weeks |
| Wages | Pay benchmarks by occupation and sector | 6 months |
| Markets | Investment index level, volatility, yields and asset values | 3 days (trading), 6 months (property) |
| Demand | Trading conditions in the operator's sector: buying activity, seasons, competitors | 4 weeks |
| Peers | Anonymised comparison groups of similar households, earners or businesses | 90 days |
| Policy | Taxes, levies, subsidies, fees and regulation that apply to the operator | Until the next notice |
| Infrastructure | Power, connectivity, payment rails and logistics: cost, reliability, fees | 6 weeks |

The limits are initial values. They are proposals to be tested against real sources, not settled constants.

## What v0.1 specifies

Prices, FX and Rates are specified in detail in v0.1 and are the basis of the starter readings in the reference engine. The other nine are defined, with their limits, and each will be specified in full, with its source types, window and lag, before it is used in a reading.

## Freshness

Every outside reading is stored with its `as_of` date. A reading is stale when more than its limit has passed since `as_of`. A reading that depends on a stale source must be paused: it is not shown as current, and the operator's own figures may still be shown without the outside comparison.

When a source fails, keep the last good reading and stamp it with its own date. Do not present it as today's.

## Sources

The standard names source types, not products. An adopter chooses and licenses its sources, and records in each reading which reading it used and when it was taken. The reference engine does not fetch data.
