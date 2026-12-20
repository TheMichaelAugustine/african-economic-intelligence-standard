# 3. Stressors and the trigger rule

## What a stressor is

A stressor is an outside change that travels through an operator's economic life. Each starts at a primitive and moves along a path. A path is an ordered list of links, for example for a business: prices, then input cost, then margin, then price resistance, then demand. The register is [`spec/stressors.json`](../spec/stressors.json).

## The eight stressors

| Stressor | Signalled by | Default window | Reaches | What it is |
| --- | --- | --- | --- | --- |
| Price shock | prices, fuel, rent | 30 days | 10 areas | Prices a person or business pays rise sharply, so what the same money buys falls. |
| Rate move | rates | 30 days | 6 areas | The price of money changes: borrowing costs more or less and savings earn more or less. Credit squeeze is carried by this stressor. |
| Currency move | fx | 30 days | 13 areas | The local currency moves against a foreign currency that the person or business holds, owes, buys in or earns in. |
| Demand shift | demand, wages, prices | 60 days | 14 areas | Buying activity in the person's or business's sector rises or falls, or the means of those who buy change. |
| Supply constraint | supply, fuel | 30 days | 4 areas | What the person or business buys becomes harder to get, slower to arrive or dearer at the point of purchase. |
| Seasonality | prices, fuel, demand | 90 days | 9 areas | A recurring part of the year changes what people spend, earn or need, and the operator's commitments follow it. |
| Policy change | policy, rates, fuel | 30 days | 15 areas | A tax, levy, subsidy, fee or regulation changes what the operator pays, receives or may do. |
| Infrastructure disruption | infrastructure, fuel | 30 days | 11 areas | Power, connectivity, payment systems or logistics fail or become much dearer. |

Credit squeeze is carried by Rate move. The paths for the personal and business economies are in the register, and the areas each stressor reaches are listed in `touches`. Every area listed is exposed to at least one primitive that signals the stressor, and the tests check that.

## Thresholds

Each stressor has a threshold for every primitive that signals it. In this release the outside test is that the primitive has moved beyond its own range over the last 12 months, and the operator's own figure has moved beyond its normal range for the same window (more than 2 standard deviations from its mean). Both are initial values with an evidence status of proposed.

## The trigger rule

A connection is asserted only when all of these hold:

1. at least two links on the path have each moved beyond their threshold;
2. the moves fall in the same window; and
3. the order of movement fits the path.

The default window is the stressor's own `default_window_days`: 30 days for most stressors, 60 for demand shift and 90 for seasonality, which move more slowly. A record can state a different window in `window_days`. All windows are initial values to be tested.

## The attribution rule

A cause may be named in a reading only when the trigger rule is met. Otherwise the reading states co-movement and names no cause.

| Rule met | What the reading may say |
| --- | --- |
| Yes | "Your spending rose because food prices rose." The intelligence records the stressor and the links that moved |
| No | "Your spending rose while food prices rose. The data does not show how much of one explains the other." |

## More than one stressor at once

Real life rarely sends one shock at a time. When several stressors trigger in the same window:

1. Each is reported with its own observations.
2. Effects are never added together or merged into one cause.
3. A record is about one stressor. It names the others in `stressor.also_triggered`.
4. A record that lists its own stressor among the others breaks the rule (E017).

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
  "also_triggered": ["rate_move"],
  "observations": {
    "prices": {"moved": true, "on": "2026-11-03"},
    "input cost": {"moved": true, "on": "2026-11-12"},
    "margin": {"moved": false}
  }
}
```

The audit reruns the rule on the observations, along the path for the record's `economy`, and reports E010 if the result differs from `triggered` or `links_triggered`. A link that is not on the path is also E010.

The reference engine implements this in [`stressors.py`](../src/aeis/stressors.py).
