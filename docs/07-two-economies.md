# 7. Personal and business economies

Operators in Africa often run a personal economy and a business economy side by side, sometimes on the same phone and the same bank account. The standard keeps the two apart.

## Two economies

| Economy | What it covers |
| --- | --- |
| `personal` | The operator's own finances: income, spending, obligations, savings and the assets they hold |
| `business` | The operator's business: sales, costs, stock, customers, staff and the cash that moves through the business |

A record names its economy in the `economy` field. A record belongs to one economy.

## The boundary

A record in one economy does not draw on the other's data unless the operator has authorised it. This is the rule:

1. A record with `economy` of `personal` uses only personal records and outside primitives.
2. A record with `economy` of `business` uses only business records and outside primitives.
3. A record that must draw on both carries a `cross_economy` object with `authorised` set to `true`. Without it, the audit checker reports error E008.

Outside primitives, such as prices and the exchange rate, are not owned by either economy and can be used by both.

## Why it matters

A person's household spending is not something a business tool should read or show without their say. A shopkeeper's takings are not something a personal tool should mix into a report about the household. A standard that names the boundary makes it something a builder can be tested against.
