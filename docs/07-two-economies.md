# 7. Personal and business economies

Operators in Africa often run a personal economy and a business economy side by side, sometimes on the same phone and the same bank account. The standard keeps the two apart, and names the twenty-four areas of economic life that make them up. The register is [`spec/economy-areas.json`](../spec/economy-areas.json).

## Two economies

| Economy | What it covers |
| --- | --- |
| `personal` | The operator's own life: how they live, what they own, what they have invested and how money moves through their days |
| `business` | The operator's business: what it sells, how it serves, who it employs, how it is known and how it is paid and keeps its books |

A record names its economy in the `economy` field. A record belongs to one economy.

## The boundary

A record in one economy does not draw on the other's data unless the operator has authorised it. This is the rule:

1. A record with `economy` of `personal` uses only personal records and outside primitives.
2. A record with `economy` of `business` uses only business records and outside primitives.
3. A record that must draw on both carries a `cross_economy` object with `authorised` set to `true`. Without it, the audit checker reports error E008.

Outside primitives, such as prices and the exchange rate, are not owned by either economy and can be used by both.

## Why it matters

A person's household spending is not something a business tool should read or show without their say. A business's takings are not something a personal tool should mix into a report about the household. A standard that names the boundary makes it something a builder can be tested against.

## The twenty-four areas

Each area is a place where an outside condition lands. Six make up the Personal Economy. Eighteen make up the Business Economy, in three groups.

**The Personal Economy**

**How a person lives, earns and provides**

| Area | Depth | What it is | Exposed to | Measures |
| --- | --- | --- | --- | --- |
| Lifestyle | full | How the person lives and what that costs: the basket, the home, the commute and the bills. | prices, rent, fuel, supply, fx, infrastructure, policy | real_amount, essentials_share_percent, power_availability_percent |
| Assets | full | What the person owns and what it is worth. | markets, rent, prices, fx, policy | real_amount, import_cost_local, currency_exposure_percent, asset_life_used_percent |
| Investments | full | What the person has put to work and what it has done, described and never advised. | markets, rates, fx, prices, policy | currency_exposure_percent, real_return_percent |
| Finance | full | How money moves through the person's life: what comes in, what is owed and what is kept. | prices, wages, rates, fx, policy, infrastructure, peers, demand | real_amount, real_wage_change_percent, currency_exposure_percent, runway_days, debt_service_ratio_percent, monthly_interest, real_return_percent |
| Livelihood | full | How the person earns: the work they do, who pays them and how steady it is. | wages, demand, fuel, infrastructure, policy, prices, peers | real_wage_change_percent, income_concentration_percent |
| Family and care | full | What the household owes to the people it looks after: school fees, health care and support for relatives. | prices, fx, policy, supply, fuel, infrastructure | family_cost_share_percent |

**The Business Economy**

**Commerce: how a business sells and serves**

| Area | Depth | What it is | Exposed to | Measures |
| --- | --- | --- | --- | --- |
| Products and catalogue | full | What the business sells and what it costs to have it to sell. | prices, supply, fx, fuel, demand, policy | margin_percent, margin_change_points, import_cost_local, replacement_cost_change_percent, stock_cover_days, stock_out_percent |
| Services | full | What the business does for customers and what it costs to do it. | wages, fuel, demand, prices, infrastructure, policy | margin_percent, margin_change_points, booking_utilisation_percent, power_availability_percent |
| Orders | full | What customers have asked for and how it is filled. | demand, supply, fuel, infrastructure, prices, fx | margin_percent, margin_change_points, replacement_cost_change_percent, stock_cover_days, average_fulfilment_days, on_time_delivery_percent |
| Bookings | full | What has been reserved and how much capacity is left. | demand, fuel, infrastructure, wages, prices, policy | booking_utilisation_percent, power_availability_percent |
| Website | light | The business's online presence as a source of orders and a cost to run. | infrastructure, demand, policy | connectivity_uptime_percent, conversion_rate_percent |
| Customers | full | Who the business sells to and how they are doing. | demand, wages, prices, rates, peers | receivable_days, repeat_customer_percent |
| Customer support | light | How the business answers its customers. | infrastructure, demand, wages | connectivity_uptime_percent, support_response_hours |
| Suppliers | full | Who the business buys from, what it pays and how reliably the goods arrive. | supply, prices, fx, fuel, policy, infrastructure | import_cost_local, replacement_cost_change_percent, supplier_lead_time_days, stock_out_percent |
| Logistics | full | How goods and services reach the customer: who carries them, what it costs and how long it takes. | fuel, infrastructure, supply, prices, policy | average_fulfilment_days, on_time_delivery_percent |

**Organisation: how a business is staffed, known and run**

| Area | Depth | What it is | Exposed to | Measures |
| --- | --- | --- | --- | --- |
| Team | full | The people who work in the business and what they cost. | wages, prices, policy, fuel, peers | real_wage_change_percent, payroll_share_percent, team_utilisation_percent, staff_turnover_percent |
| Domain and email | light | The business's professional identity online and what it costs to keep. | fx, infrastructure, policy | import_cost_local, connectivity_uptime_percent, reach_growth_percent |
| Reports | light | How the business reads its own numbers. | prices, demand, peers | real_amount |
| Growth and visibility | full | How the business gets known and what that costs. | demand, fx, infrastructure, prices, peers | import_cost_local, repeat_customer_percent, conversion_rate_percent, reach_growth_percent |

**Money: how a business is paid, pays and keeps its books**

| Area | Depth | What it is | Exposed to | Measures |
| --- | --- | --- | --- | --- |
| Business banking | full | Where the business's money sits and what it costs to hold or borrow. | rates, fx, infrastructure, policy, prices | currency_exposure_percent, runway_days, debt_service_ratio_percent, monthly_interest |
| Finance and records | full | The business's books. | prices, fx, rates, policy, wages | real_amount, margin_percent, margin_change_points, runway_days, payroll_share_percent |
| Payments and collections | full | How the business gets paid. | infrastructure, fx, demand, policy | receivable_days |
| Invoices | full | What the business has billed and is waiting to be paid. | fx, prices, rates, demand, policy | real_amount, currency_exposure_percent, receivable_days |
| Tax | full | What the business owes the state and when. | policy, prices, wages, fx, rates | effective_tax_rate_percent |

## Finance is one part of the whole

Five of the twenty-four areas count as finance: Finance, Investments, Business banking, Finance and records, and Payments and collections. That is a fifth of the register. Tax and Invoices sit in the Money group because that is where a business keeps them, but they are about what the state is owed and what customers owe, so they are not counted as finance. Each area in the register says whether it counts, and a test fails if more than a quarter do.

## Full and light depth

Fourteen of the eighteen business areas and all six personal areas touch outside conditions broadly and are specified in full. Four business areas, Website, Customer support, Domain and email, and Reports, touch the economy more lightly. They use the same template but are shorter on purpose, and they are marked `light` in the register. The standard does not pad a thin area to look as deep as the others.

## The template

Every area is specified the same way:

1. **What it holds.** The kinds of record the operator keeps in it.
2. **What it is exposed to.** Which primitives reach it, and how.
3. **Which measures apply.** The recomputable figures that can be stated about it.
4. **Which stressors reach it.** Taken from the stressors' `touches`.
5. **Which rules apply.** The exposure rule (E012, W007) and the measure rules (E011, E016) apply to every area.

## Neutral names

The standard names the areas plainly. A product's own names for them are not part of the standard. One implementation's mapping is shown here, so that reviewers can see how the standard relates to the maintainer's company's product, and a different implementation would publish its own mapping.

| Area id | Standard name | Juliana Systems Limited's name for the same area |
| --- | --- | --- |
| lifestyle | Lifestyle | Lifestyle |
| assets | Assets | Assets |
| investments | Investments | Investments |
| personal_finance | Finance | Finance |
| catalogue | Products and catalogue | Product |
| services | Services | Service |
| orders | Orders | Order Management |
| bookings | Bookings | Bookings Management |
| website | Website | Website |
| customers | Customers | Client or Customer Manager |
| support | Customer support | Customer Support |
| team | Team | Team Manager |
| online_identity | Domain and email | Professional Domain and Email |
| reports | Reports | Business Reports |
| growth | Growth and visibility | Growth and Visibility |
| banking | Business banking | Business Banking |
| records | Finance and records | Finance and Records |
| collections | Payments and collections | Payment and Collection |
| invoicing | Invoices | Invoice |
| tax | Tax | Tax Management |

## The areas in full

### The Personal Economy

### Lifestyle

How the person lives and what that costs: the basket, the home, the commute and the bills. Depth: full. Area id: `lifestyle`.

Holds: Spending by category; Recurring commitments and bills; Household size and composition; Housing and transport costs; Where and how the person lives.

| Primitive | How the area is exposed to it |
| --- | --- |
| prices | Weights come from the person's own spending by category. |
| rent | Rent or the cost of housing. |
| fuel | Transport, generator fuel and cooking gas. |
| supply | Whether the essentials the household buys can be had. |
| fx | Imported goods and foreign-currency subscriptions the household pays for. |
| infrastructure | Electricity, data and payment fees the household pays. |
| policy | Taxes, levies and fees that fall on the household. |

Measures: `real_amount`.

Reached by: Price shock, Currency move, Demand shift, Supply constraint, Seasonality, Policy change, Infrastructure disruption.

### Assets

What the person owns and what it is worth. Depth: full. Area id: `assets`.

Holds: Property, land and vehicles; Equipment and durable goods; Estimated values and the dates they were set; Insurance and ownership documents; Rental income from assets.

| Primitive | How the area is exposed to it |
| --- | --- |
| markets | Estimated value of property and other assets. |
| rent | Rent earned from property the person lets out. |
| prices | Cost of upkeep, repair and replacement. |
| fx | Assets held or priced in a foreign currency. |
| policy | Property taxes, levies and rules on ownership. |

Measures: `real_amount`, `currency_exposure_percent`, `import_cost_local`.

Reached by: Price shock, Currency move, Policy change.

### Investments

What the person has put to work and what it has done, described and never advised. Depth: full. Area id: `investments`.

Holds: Holdings and quantities held; Cost, current value and yield; Deposits and interest-bearing products; Contributions and withdrawals.

| Primitive | How the area is exposed to it |
| --- | --- |
| markets | Prices, indices and yields of what is held. |
| rates | Interest paid on deposits and on rate-linked products. |
| fx | Holdings in a foreign currency. |
| prices | What returns are worth after prices rose. |
| policy | Taxes and rules on gains and income from investments. |

Measures: `real_return_percent`, `currency_exposure_percent`.

Reached by: Rate move, Currency move, Policy change.

### Finance

How money moves through the person's life: what comes in, what is owed and what is kept. Depth: full. Area id: `personal_finance`.

Holds: Income and its sources; Accounts, balances and transfers; Debts and repayments; Savings and goals; Money sent or received from abroad.

| Primitive | How the area is exposed to it |
| --- | --- |
| prices | What the person's income buys. |
| wages | Pay for the work the person does, against comparable work. |
| rates | Cost of borrowing and return on savings. |
| fx | Remittances and obligations in a foreign currency. |
| policy | Taxes, fees and rules that apply to income and accounts. |
| infrastructure | Fees and reliability of payment rails. |
| peers | Comparison with similar households or earners, under the peer rules. |
| demand | Demand for the kind of work the person's income rests on. |

Measures: `real_amount`, `real_wage_change_percent`, `runway_days`, `debt_service_ratio_percent`, `monthly_interest`, `real_return_percent`, `currency_exposure_percent`.

Reached by: Price shock, Rate move, Currency move, Demand shift, Seasonality, Policy change, Infrastructure disruption.


### The Business Economy

### Products and catalogue

What the business sells and what it costs to have it to sell. Depth: full. Area id: `catalogue`.

Holds: Products and categories; Catalogue, variants and unit costs; Prices set and their history; Stock on hand and its value.

| Primitive | How the area is exposed to it |
| --- | --- |
| prices | Input costs and selling prices in the product's categories. |
| supply | Availability, lead time and price of what the business buys in. |
| fx | Imported stock and inputs priced in a foreign currency. |
| fuel | Cost of moving stock. |
| demand | Buying activity for the products. |
| policy | Duties, levies and rules on the products. |

Measures: `margin_percent`, `margin_change_points`, `import_cost_local`, `replacement_cost_change_percent`, `stock_cover_days`.

Reached by: Price shock, Currency move, Demand shift, Supply constraint, Seasonality, Policy change.

### Services

What the business does for customers and what it costs to do it. Depth: full. Area id: `services`.

Holds: Services offered and their rates; Time and materials per service; Staff and capacity assigned.

| Primitive | How the area is exposed to it |
| --- | --- |
| wages | What the labour that delivers the service costs and what competitors pay. |
| fuel | Travel and generator fuel to deliver the service. |
| demand | Buying activity for the service. |
| prices | Cost of materials and overheads. |
| infrastructure | Power and connectivity the service depends on. |
| policy | Rules and levies on delivering the service. |

Measures: `margin_percent`, `margin_change_points`, `booking_utilisation_percent`.

Reached by: Price shock, Demand shift, Supply constraint, Seasonality, Policy change, Infrastructure disruption.

### Orders

What customers have asked for and how it is filled. Depth: full. Area id: `orders`.

Holds: Orders received and their size; Fulfilment status and delivery; Returns and cancellations.

| Primitive | How the area is exposed to it |
| --- | --- |
| demand | Order volume and size against the sector. |
| supply | Whether orders can be filled from what is available. |
| fuel | Cost of delivery. |
| infrastructure | Reliability and cost of logistics routes. |
| prices | What it costs to fill the orders. |
| fx | Imported goods in orders. |

Measures: `margin_percent`, `margin_change_points`, `stock_cover_days`, `replacement_cost_change_percent`.

Reached by: Price shock, Currency move, Demand shift, Supply constraint, Seasonality, Policy change, Infrastructure disruption.

### Bookings

What has been reserved and how much capacity is left. Depth: full. Area id: `bookings`.

Holds: Bookings and slots; Deposits and cancellations; Capacity by period.

| Primitive | How the area is exposed to it |
| --- | --- |
| demand | Booking activity against the season and the sector. |
| fuel | Cost of reaching customers or of customers reaching the business. |
| infrastructure | Power and connectivity at the point of service. |
| wages | Cost of the staff that bookings need. |
| prices | Cost of delivering each booking. |
| policy | Rules and levies on the activity booked. |

Measures: `booking_utilisation_percent`.

Reached by: Price shock, Demand shift, Seasonality, Infrastructure disruption.

### Website

The business's online presence as a source of orders and a cost to run. Depth: light. Area id: `website`.

Holds: The business website and its pages; Traffic and conversions; Checkout and payments on the site.

| Primitive | How the area is exposed to it |
| --- | --- |
| infrastructure | Connectivity, hosting cost and payment rails behind the site. |
| demand | Visits and conversions against the sector. |
| policy | Rules on selling and collecting data online. |

Measures: none. The area's economic exposure is thin, so it is specified briefly on purpose.

Reached by: Demand shift, Policy change, Infrastructure disruption.

### Customers

Who the business sells to and how they are doing. Depth: full. Area id: `customers`.

Holds: Customers and their history; Balances owed; Repeat and concentration of revenue.

| Primitive | How the area is exposed to it |
| --- | --- |
| demand | Customers' buying activity against the sector. |
| wages | What customers earn, where the customers are people. |
| prices | What customers can afford as prices move. |
| rates | Cost of credit to customers who buy on credit. |
| peers | Comparison with similar businesses, under the peer rules. |

Measures: `receivable_days`.

Reached by: Price shock, Rate move, Demand shift.

### Customer support

How the business answers its customers. Depth: light. Area id: `support`.

Holds: Enquiries and tickets; Response times; Refunds and complaints.

| Primitive | How the area is exposed to it |
| --- | --- |
| infrastructure | Connectivity and power behind the support channels. |
| demand | Enquiry volume against sales and the season. |
| wages | Cost of the staff who answer. |

Measures: none. The area's economic exposure is thin, so it is specified briefly on purpose.

Reached by: Demand shift, Infrastructure disruption.

### Team

The people who work in the business and what they cost. Depth: full. Area id: `team`.

Holds: Staff, roles and pay; Attendance and leave; Payroll and statutory deductions.

| Primitive | How the area is exposed to it |
| --- | --- |
| wages | Pay against the market for the same work. |
| prices | Cost of living that staff face. |
| policy | Minimum wage, pension and statutory rules. |
| fuel | Transport costs that staff and allowances depend on. |
| peers | Comparison of payroll with similar businesses, under the peer rules. |

Measures: `payroll_share_percent`, `real_wage_change_percent`.

Reached by: Price shock, Demand shift, Seasonality, Policy change.

### Domain and email

The business's professional identity online and what it costs to keep. Depth: light. Area id: `online_identity`.

Holds: Domains and mailboxes; Renewals and their currency; Subscriptions the business runs on.

| Primitive | How the area is exposed to it |
| --- | --- |
| fx | Subscriptions and renewals priced in a foreign currency. |
| infrastructure | Connectivity behind the services. |
| policy | Taxes on digital services. |

Measures: `import_cost_local`.

Reached by: Currency move, Policy change, Infrastructure disruption.

### Reports

How the business reads its own numbers. Depth: light. Area id: `reports`.

Holds: Reports and the periods they cover; Comparisons over time; Targets set.

| Primitive | How the area is exposed to it |
| --- | --- |
| prices | Real figures beside nominal ones. |
| demand | Sector context beside the business's own trend. |
| peers | Comparison with similar businesses, under the peer rules. |

Measures: `real_amount`.

Reached by: Demand shift.

### Growth and visibility

How the business gets known and what that costs. Depth: full. Area id: `growth`.

Holds: Campaigns and spend; Reach, listings and conversions; Channels used.

| Primitive | How the area is exposed to it |
| --- | --- |
| demand | Buying activity that campaigns are meant to reach. |
| fx | Advertising and tools priced in a foreign currency. |
| infrastructure | Cost and reliability of the channels. |
| prices | Cost of media and materials. |
| peers | Comparison with similar businesses, under the peer rules. |

Measures: `import_cost_local`.

Reached by: Currency move, Demand shift, Infrastructure disruption.

### Business banking

Where the business's money sits and what it costs to hold or borrow. Depth: full. Area id: `banking`.

Holds: Accounts and balances; Credit lines and loans; Fees and charges.

| Primitive | How the area is exposed to it |
| --- | --- |
| rates | Cost of borrowing and return on balances. |
| fx | Balances and obligations in a foreign currency. |
| infrastructure | Fees and reliability of payment rails. |
| policy | Rules on accounts, reserves and charges. |
| prices | What the business's cash buys. |

Measures: `runway_days`, `monthly_interest`, `debt_service_ratio_percent`, `currency_exposure_percent`.

Reached by: Rate move, Currency move, Seasonality, Policy change, Infrastructure disruption.

### Finance and records

The business's books. Depth: full. Area id: `records`.

Holds: Ledger of income and expenses; Assets and liabilities; Periods and closing balances.

| Primitive | How the area is exposed to it |
| --- | --- |
| prices | Real figures beside nominal ones. |
| fx | Items booked in a foreign currency. |
| rates | Interest costs and income. |
| policy | Accounting, reporting and levy rules. |
| wages | Payroll against the market. |

Measures: `real_amount`, `margin_percent`, `margin_change_points`, `runway_days`, `payroll_share_percent`.

Reached by: Price shock, Rate move, Currency move, Seasonality, Policy change.

### Payments and collections

How the business gets paid. Depth: full. Area id: `collections`.

Holds: Payments received and by what method; Failed and delayed payments; Settlement times.

| Primitive | How the area is exposed to it |
| --- | --- |
| infrastructure | Fees and success rates of the payment rails. |
| fx | Payments in a foreign currency. |
| demand | Payment behaviour against the season and the sector. |
| policy | Rules and charges on collecting payments. |

Measures: `receivable_days`.

Reached by: Currency move, Demand shift, Policy change, Infrastructure disruption.

### Invoices

What the business has billed and is waiting to be paid. Depth: full. Area id: `invoicing`.

Holds: Invoices raised and their terms; Ageing of what is owed; Currency of each invoice.

| Primitive | How the area is exposed to it |
| --- | --- |
| fx | Invoices raised or owed in a foreign currency. |
| prices | Whether prices on open invoices still cover costs. |
| rates | Cost of waiting to be paid. |
| demand | Customers' ability to pay on time. |
| policy | Taxes charged on invoices. |

Measures: `receivable_days`, `real_amount`, `currency_exposure_percent`.

Reached by: Rate move, Currency move, Demand shift, Policy change.

### Tax

What the business owes the state and when. Depth: full. Area id: `tax`.

Holds: Obligations and due dates; Filings and payments; Withholding and deductions.

| Primitive | How the area is exposed to it |
| --- | --- |
| policy | Rates, bases, reliefs and due dates. |
| prices | How price changes move the tax base. |
| wages | Payroll taxes that follow pay. |
| fx | Foreign-currency items in the tax base. |
| rates | Interest and penalty rates on late tax. |

Measures: `effective_tax_rate_percent`.

Reached by: Currency move, Policy change.
