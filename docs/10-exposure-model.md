# 10. The Exposure model

## What it is

An outside condition does not matter in general. It matters through what an operator holds, owes, buys, sells or pays. The Exposure model is how a record says that, and how an auditor checks it.

A reading that says "the dollar rose 10%" is an external reading. A reading that says "40% of your stock is imported, so replacing it costs 10% more" is an exposure: it ties the condition to this operator's own records, with a share and a basis.

## How an exposure is stated

An exposure is an entry in a record's `exposure` list:

```json
"exposure": [
  {
    "area": "catalogue",
    "primitive": "fx",
    "share": 0.4,
    "basis": "Imported stock is 40% of units sold in the last three months"
  }
]
```

| Field | Meaning |
| --- | --- |
| `area` | One of the [twenty-four areas](07-two-economies.md) |
| `primitive` | The outside condition that reaches the area |
| `share` | A number from 0 to 1: how much of the area depends on the primitive |
| `basis` | How the share was worked out, in words. It must not be empty |

A record that states an exposure also names its `economy`, because an area belongs to one economy.

## The rules

- **E012.** An exposure names an area of the record's economy, and a primitive that the area is exposed to in the register. The website area is not exposed to fuel, so a website exposure to fuel is an error. A personal record cannot name a business area, unless it carries an authorised `cross_economy`.
- **W007.** An exposure names a primitive that the record does not read. A warning, because the exposure may be real but the reading is missing.
- **E001.** An exposure with a share outside 0 to 1, no basis, an unknown area or an unknown primitive is malformed.

The register says which bindings are allowed. It does not say how large any share is. The share comes from the operator's own records, and the basis says where.

## What an exposure is for

An exposure lets the rest of the standard connect. A stressor's `touches` says which areas it reaches, and an exposure says how much of an area the stressor's primitive actually touches for this operator. A [measure](11-measures.md) says what it comes to in figures. Together:

1. A condition moves (the dollar rises, which the register records as a primitive reading).
2. The operator's exposure says how much of their stock, cost or debt depends on it.
3. A measure works out what it comes to (replacement cost up 10%, margin down 5 points).
4. The stressor's trigger rule decides whether a cause may be named.

## What the standard publishes, and what it does not

The standard publishes how an exposure is stated and audited: the fields, the allowed bindings, the rules and the vectors. It does not publish:

- calibrated weights for how strongly one condition moves one outcome;
- learned effects from observing many operators;
- any model that turns exposures into estimates of effect.

An adopter brings its own. This keeps the standard open and checkable without handing any one company's calibration to everyone. The maintainer's company keeps its own calibrations private. That is stated here, in the README and in the governance page so that reviewers can weigh it.

## Honest limits

- A share is only as good as its basis. The audit checks that a basis exists, not that it is right.
- The register's allowed bindings are a judgement about where conditions land. They are proposals, open to challenge by a rule-challenge issue.
- An exposure is a description. It is not a forecast of what will happen.
