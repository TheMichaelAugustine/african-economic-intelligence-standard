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
| `essentials_share_percent` | Share of spending that goes on essentials | `essentials_spend / total_spend * 100` | percent | 0.1 | personal |
| `family_cost_share_percent` | Share of spending that goes on family and care | `family_spend / total_spend * 100` | percent | 0.1 | personal |
| `income_concentration_percent` | Share of income from the largest source | `largest_source / total_income * 100` | percent | 0.1 | personal |
| `asset_life_used_percent` | Share of an asset's expected life used | `age_months / expected_life_months * 100` | percent | 0.1 | personal |
| `power_availability_percent` | Share of the period that power was supplied | `hours_supplied / hours_in_period * 100` | percent | 0.1 | personal and business |
| `connectivity_uptime_percent` | Share of the period that the connection worked | `minutes_up / minutes_in_period * 100` | percent | 0.1 | business |
| `average_fulfilment_days` | Average days from order to delivery | `total_days / orders_delivered` | days | 0.1 | business |
| `on_time_delivery_percent` | Share of deliveries made on time | `delivered_on_time / delivered * 100` | percent | 0.1 | business |
| `repeat_customer_percent` | Share of customers who came back | `repeat_customers / customers_served * 100` | percent | 0.1 | business |
| `conversion_rate_percent` | Share of visits that became orders | `orders_placed / visits * 100` | percent | 0.1 | business |
| `support_response_hours` | Average hours to answer a customer | `total_response_hours / requests_answered` | hours | 0.1 | business |
| `team_utilisation_percent` | Share of available hours worked | `hours_worked / hours_available * 100` | percent | 0.1 | business |
| `staff_turnover_percent` | Share of the team that left | `leavers / average_headcount * 100` | percent | 0.1 | business |
| `supplier_lead_time_days` | Average days from ordering to receiving supplies | `total_lead_days / deliveries` | days | 0.1 | business |
| `stock_out_percent` | Share of days an item was out of stock | `days_out_of_stock / days_in_period * 100` | percent | 0.1 | business |
| `reach_growth_percent` | Change in the number of people reached | `(reach_now / reach_then - 1) * 100` | percent | 0.1 | business |

## The rules

- **E011.** The stated value follows from the inputs, to within the measure's tolerance. The tolerance is in the unit of the measure, and allows for rounding.
- **E016.** The measure is defined for the record's economy. A margin is a business measure, so a margin in a personal record is an error.
- **E001.** A measure that is not in the register, one with a missing or extra input, or one whose divisor is not above its bound is malformed. The bounds mean no formula in the register ever divides by zero.

## Which measures reach which areas

| Measure | Areas |
| --- | --- |
| real_amount | lifestyle, assets, personal_finance, records, reports, invoicing |
| real_wage_change_percent | personal_finance, team, livelihood |
| margin_percent | catalogue, services, orders, records |
| margin_change_points | catalogue, services, orders, records |
| import_cost_local | catalogue, online_identity, growth, assets, suppliers |
| replacement_cost_change_percent | catalogue, orders, suppliers |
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
| essentials_share_percent | lifestyle |
| family_cost_share_percent | family_and_care |
| income_concentration_percent | livelihood |
| asset_life_used_percent | assets |
| power_availability_percent | lifestyle, services, bookings |
| connectivity_uptime_percent | website, support, online_identity |
| average_fulfilment_days | orders, logistics |
| on_time_delivery_percent | orders, logistics |
| repeat_customer_percent | customers, growth |
| conversion_rate_percent | website, growth |
| support_response_hours | support |
| team_utilisation_percent | team |
| staff_turnover_percent | team |
| supplier_lead_time_days | suppliers |
| stock_out_percent | catalogue, suppliers |
| reach_growth_percent | growth, online_identity |

## Why the formulas are in the register

The formulas are written in the register as text and implemented in [`measures.py`](../src/aeis/measures.py). A test checks that every measure in the register has a function in the code and that the two read exactly the same inputs. An implementation in another language should implement the formulas and pass the [conformance vectors](../conformance), which include a passing case for every measure and failing cases for each rule.

## What a measure is not

A measure describes what has happened to figures the operator holds. It does not say what the operator should do about it, and it does not forecast.
