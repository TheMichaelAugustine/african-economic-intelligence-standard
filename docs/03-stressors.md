# 3. Stressors and the trigger rule

## What a stressor is

A stressor is an outside change that travels through an operator's economic life. Each starts at a primitive and moves along a path. A path is an ordered list of links, for example for a business: prices, then input cost, then margin, then price resistance, then demand. The register is [`spec/stressors.json`](../spec/stressors.json).

## The eight stressors

| Stressor | Signalled by |
| --- | --- |
| Price shock | Prices, Fuel, Rent |
| Rate move | Rates |
| Currency move | FX |
| Demand shift | Demand, Wages, Prices |
| Supply constraint | Supply, Fuel |
| Seasonality | Prices, Fuel, Demand |
| Policy change | Policy, Rates, Fuel |
| Infrastructure disruption | Infrastructure, Fuel |

Credit squeeze is carried by Rate move.

The paths for personal and business contexts are in the register.

## The trigger rule

A connection is asserted only when all of these hold:

1. at least two links on the path have each moved beyond their threshold;
2. the moves fall in the same window; and
3. the order of movement fits the path.

The initial threshold is that the outside primitive has moved beyond its own 12-month range, and the operator's own figure has moved beyond its normal range for the same window. The default window is 30 days. Both are initial values to be tested.

## The attribution rule

A cause may be named in a reading only when the trigger rule is met. Otherwise the reading states co-movement and names no cause.

| Rule met | What the reading may say |
| --- | --- |
| Yes | "Your spending rose because food prices rose." The intelligence records the stressor and the links that moved |
| No | "Your spending rose while food prices rose. The data does not show how much of one explains the other." |

## Worked example

A business sees these moves in November, with the links in path order:

| Link | Moved beyond threshold | Date |
| --- | --- | --- |
| Prices | Yes | 3 November |
| Input cost | Yes | 12 November |
| Margin | No | |

Two links moved, 9 days apart, in path order. The rule is met, and a Price shock may be asserted. Had only prices moved, or had input cost moved before prices, the rule would not be met and the reading would state co-movement only.

In an intelligence record, the moves are written as `stressor.observations`, so that the rule can be applied again by anyone:

```json
"stressor": {
  "id": "price_shock",
  "triggered": true,
  "links_triggered": ["prices", "input cost"],
  "window_days": 30,
  "observations": {
    "prices": {"moved": true, "on": "2026-11-03"},
    "input cost": {"moved": true, "on": "2026-11-12"},
    "margin": {"moved": false}
  }
}
```

The audit reruns the rule on the observations, along the path for the record's `economy`, and reports E010 if the result differs from `triggered` or `links_triggered`. A link that is not on the path is also E010.

The reference engine implements this in [`stressors.py`](../src/aeis/stressors.py).
