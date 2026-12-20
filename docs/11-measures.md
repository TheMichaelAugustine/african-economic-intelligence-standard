# 11. Recomputable measures

## What a measure is

A measure is a figure about an operator's economic life that can be worked out again from named inputs. The register is [`spec/measures.json`](../spec/measures.json). A record that states a measure carries its inputs and its value, so that the audit, or anyone else, can check it.

```json
"measures": [
  {
    "measure": "replacement_cost_change_percent",
    "inputs": {"rate_then": 1500, "rate_now": 1650},
    "value": 10
  }
]
```

A record that states a measure names its `economy`.

## The register

| Id | Name | Formula | Unit | Tolerance | Economies |
| --- | --- | --- | --- | --- | --- |
| `real_amount` | Real amount | `nominal * index_then / index_now` | currency | 1.0 | personal and business |
| `real_wage_change_percent` | Real change in pay | `((pay_now / pay_then) / (index_now / index_then) - 1) * 100` | percent | 0.1 | personal and business |
| `margin_percent` | Margin | `(revenue - cost) / revenue * 100` | percent | 0.1 | business |
| `margin_change_points` | Change in margin | `margin_now - margin_then` | percentage points | 0.1 | business |
| `import_cost_local` | Cost of an imported item in the local currency | `foreign_amount * rate` | currency | 1.0 | personal and business |
| `replacement_cost_change_percent` | Change in replacement cost | `(rate_now / rate_then - 1) * 100` | percent | 0.1 | business |
| `currency_exposure_percent` | Share held or owed in a foreign currency | `foreign_amount / total_amount * 100` | percent | 0.1 | personal and business |
| `runway_days` | Runway | `cash / (monthly_outflow / 30)` | days | 0.5 | personal and business |
| `debt_service_ratio_percent` | Share of income that goes to repayments | `repayments / income * 100` | percent | 0.1 | personal and business |
| `monthly_interest` | Monthly interest | `balance * annual_rate_percent / 100 / 12` | currency | 1.0 | personal and business |
| `real_return_percent` | Real return | `((1 + nominal_return_percent / 100) / (1 + inflation_percent / 100) - 1) * 100` | percent | 0.1 | personal and business |
| `receivable_days` | Days of sales owed | `receivables / revenue * period_days` | days | 0.5 | business |
| `stock_cover_days` | Days of stock held | `stock_value / (cost_of_sales / period_days)` | days | 0.5 | business |
| `payroll_share_percent` | Payroll as a share of revenue | `payroll / revenue * 100` | percent | 0.1 | business |
| `effective_tax_rate_percent` | Effective tax rate | `tax_paid / taxable_base * 100` | percent | 0.1 | personal and business |
| `booking_utilisation_percent` | Share of available slots booked | `booked_slots / available_slots * 100` | percent | 0.1 | business |

## The rules

- **E011.** The stated value follows from the inputs, to within the measure's tolerance. The tolerance is in the unit of the measure, and allows for rounding.
- **E016.** The measure is defined for the record's economy. A margin is a business measure, so a margin in a personal record is an error.
- **E001.** A measure that is not in the register, one with a missing or extra input, or one whose divisor is not above its bound is malformed. The bounds mean no formula in the register ever divides by zero.

## Which measures reach which areas

| Measure | Areas |
| --- | --- |
| real_amount | lifestyle, assets, personal_finance, records, reports, invoicing |
| real_wage_change_percent | personal_finance, team |
| margin_percent | catalogue, services, orders, records |
| margin_change_points | catalogue, services, orders, records |
| import_cost_local | catalogue, online_identity, growth, assets |
| replacement_cost_change_percent | catalogue, orders |
| currency_exposure_percent | assets, investments, personal_finance, banking, invoicing |
| runway_days | personal_finance, banking, records |
| debt_service_ratio_percent | personal_finance, banking |
| monthly_interest | personal_finance, banking |
| real_return_percent | investments, personal_finance |
| receivable_days | customers, collections, invoicing |
| stock_cover_days | catalogue, orders |
| payroll_share_percent | team, records |
| effective_tax_rate_percent | tax |
| booking_utilisation_percent | bookings, services |

## Why the formulas are in the register

The formulas are written in the register as text and implemented in [`measures.py`](../src/aeis/measures.py). A test checks that every measure in the register has a function in the code and that the two read exactly the same inputs. An implementation in another language should implement the formulas and pass the [conformance vectors](../conformance), which include a passing case for every measure and failing cases for each rule.

## What a measure is not

A measure describes what has happened to figures the operator holds. It does not say what the operator should do about it, and it does not forecast.
