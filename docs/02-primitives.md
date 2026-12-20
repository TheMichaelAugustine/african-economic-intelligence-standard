# 2. Economic primitives

## What a primitive is

An economic primitive is a named outside condition, with a definition, a unit, a geography, a movement test, a publication lag and a freshness limit. The standard defines twelve, and as of v0.5 all twelve are fully specified. The machine-readable register is [`spec/primitives.json`](../spec/primitives.json).

A primitive is deliberately specific. Inflation is not a primitive. The movement in what this operator buys, in their own city, over their own window, is. A national average cannot tell a trader what changed for her this month. A specific reading can.

## Four families

| Family | What it is | Primitives |
| --- | --- | --- |
| Costs | What it costs to live and to operate | Prices, Rent, Fuel, Supply |
| Income and trade | What is earned, traded and held | Wages, Markets, Demand, Peers |
| Money | The price of money and of other currencies | FX, Rates |
| Environment | The rules and services the operator depends on | Policy, Infrastructure |

## The register

| Primitive | Family | What it measures | Stale after |
| --- | --- | --- | --- |
| Prices | What it costs to live and to operate | Price level and change by category, applied to the operator's own basket. | default: 50 days; food: 50 days |
| FX | The price of money and of other currencies | The local currency against the currencies that holdings, inputs or remittances touch, official and parallel. | official: 5 days; parallel: 3 days |
| Rates | The price of money and of other currencies | Policy, lending and deposit rates. | default: 3 days from the last check; policy: 3 days from the last check; lending: 40 days; more variants below |
| Rent | What it costs to live and to operate | Housing and commercial rent. | default: 6 months; housing: 6 months; commercial: 6 months |
| Fuel | What it costs to live and to operate | Fuel and transport fares. | default: 3 weeks; petrol: 3 weeks; diesel: 3 weeks; more variants below |
| Supply | What it costs to live and to operate | Availability, lead times and input prices for goods the operator buys. | default: 4 weeks; availability: 4 weeks; lead_time: 4 weeks; more variants below |
| Wages | What is earned, traded and held | Pay benchmarks by occupation and sector. | default: 6 months; occupation: 6 months; sector: 6 months; more variants below |
| Markets | What is earned, traded and held | Investment index level, volatility, yields and asset values. | trading: 3 days; fixed_income: 1 week; property: 6 months |
| Demand | What is earned, traded and held | Trading conditions in the operator's sector: buying activity, seasons, competitors. | default: 4 weeks; sector: 4 weeks; seasonal: 1 year |
| Peers | What is earned, traded and held | Anonymised comparison groups of similar households, earners or businesses. | 90 days |
| Policy | The rules and services the operator depends on | Taxes, levies, subsidies, fees and regulation that apply to the operator. | default: Until the next notice; tax: Until the next notice; subsidy: Until the next notice; more variants below |
| Infrastructure | The rules and services the operator depends on | Power, connectivity, payment rails and logistics: cost, reliability, fees. | default: 6 weeks; power: 6 weeks; connectivity: 6 weeks; more variants below |

The limits are proposals. Each carries an evidence status of proposed, sourced or tested, and in this release every limit is proposed. See [sources and evidence](12-sources-and-evidence.md).

## How the primitives relate

Primitives do not act alone. The register records the main relationships, and the stressors build on them.

| From | To | What happens |
| --- | --- | --- |
| prices and wages | real income | Prices and wages together make real income: pay that rises slower than prices buys less. |
| fx | prices and supply | A move in the exchange rate changes the price of imported goods and the cost and availability of inputs. |
| fuel | prices, supply and infrastructure | Fuel is an input to transport, power and production, so it feeds the cost of goods, their availability and the cost of services. |
| policy | prices, rates, fuel and wages | Taxes, subsidies and regulation move what things cost, what money costs, what fuel costs and what work pays. |
| wages and prices | demand | What people earn and what things cost set what they can buy. |
| rates | borrowing cost, savings return and the pace of demand | The price of money changes repayments, what savings earn and how fast buying slows or quickens. |

## Variants

Most primitives have named variants, each with its own definition and freshness limit. A reading names its variant. FX and Markets have no default variant, so a reading of either must name one. For the other primitives, a reading that names no variant uses `default`, which keeps records written to earlier versions valid. A reading that names a variant the register does not list is an error (E001).

## Freshness

Every outside reading is stored with its `as_of` date. A reading is stale when more than its limit has passed since `as_of`. A reading that depends on a stale source must be paused: it is not shown as current, and the operator's own figures may still be shown without the outside comparison. A limit of "until the next notice" means the reading stays current until a newer notice replaces it, which is how a policy rule or a minimum wage behaves.

When a source fails, keep the last good reading and stamp it with its own date. Do not present it as today's.

## Movement

Each primitive says how a movement is tested. Most use the rule that a reading has moved when it falls outside its own range over a stated history. Rates and Policy count any change as a movement, because a decision either happened or did not. Peers is a comparator and is never tested for movement. The movement test feeds the [stressor trigger rule](03-stressors.md).

## Sources

The standard names source types, not products. An adopter chooses and licenses its sources, and records in each reading which reading it used and when it was taken. The reference engine does not fetch data. See [sources and evidence](12-sources-and-evidence.md) for how to keep a source register.

## The twelve in full

### Prices

The change in what a defined basket of goods and services costs, by category and place, from a published price statistic, applied with the weights of the operator's own spending or buying.

| Field | Value |
| --- | --- |
| Family | costs |
| Unit | Index points, and percent change over a stated period. |
| Economies | personal and business |
| Geography | national, region, state, city |
| Refresh | Checked monthly, on each release of the underlying price statistics. |
| Movement test | beyond range. Month on month and year on year, by category. |
| Typical publication lag | About 16 days |
| Binds to | Weights come from the operator's own recorded spending (personal) or purchases and sales (business). Where the operator has no history, the statistic's published weights are used and the record says so. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 50 days | A price index or price change for the categories in the operator's own basket. |
| food | 50 days | Average prices of named food items, by state or region, from a published food price survey. |

Source types: National statistics office consumer price release; National statistics office food price survey; Published category weights and base year.

Known limits: A national or state index is not the operator's own price. A rebase changes the base year and may change the categories. A reading must name its base year.

Rules for this primitive: `name_base_year` = true.

### FX

The price of one unit of a foreign currency in the local currency, for each rate that is published or observed in the market, each with its own date.

| Field | Value |
| --- | --- |
| Family | money |
| Unit | Local currency per unit of foreign currency, and percent change over a stated period. |
| Economies | personal and business |
| Geography | national |
| Refresh | Official rate daily. Parallel rate pulled hourly and cached. |
| Movement test | beyond range. Day on day and over the stressor window, for each variant separately. |
| Typical publication lag | About 1 days |
| Binds to | The currencies the operator actually holds, owes, imports, exports or receives. A reading for a currency the operator does not touch is not an exposure. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| official | 5 days | The official reference rate published by the central bank, named by its method (for example volume-weighted average). |
| parallel | 3 days | A rate observed outside the official market, from a named provider, with the method and market covered stated. |

Source types: Central bank published official rate; Observed parallel-market quotations; Independent cross-check of the official rate.

Known limits: The parallel rate is a private observation, not a rate anyone is guaranteed. When both rates are shown, each carries its own date and neither replaces the other. A cross-check source never produces the official rate.

Rules for this primitive: `show_both_when_different` = true; `name_method` = true.

### Rates

The interest rates set or published by the central bank and by lenders and deposit-takers, and the dates they take effect.

| Field | Value |
| --- | --- |
| Family | money |
| Unit | Percent per year, and basis points of change. |
| Economies | personal and business |
| Geography | national |
| Refresh | Checked on each policy decision, and at least every 3 days. |
| Movement test | any change. Any change in the policy rate is a movement. For lending and deposit rates, a reading beyond the 12-month range. |
| Typical publication lag | About 0 days |
| Binds to | The operator's own loans, overdrafts, savings and investments that carry an interest rate, and the rate each actually carries. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 3 days from the last check | The policy rate, checked on each decision and at least every 3 days. A policy rate stays current until a newer decision replaces it. |
| policy | 3 days from the last check | The central bank's policy rate. |
| lending | 40 days | Published lending rates of banks, by product where given. |
| deposit | 40 days | Published deposit and savings rates of banks, by product where given. |

Source types: Central bank policy rate announcement; Published bank lending and deposit rates.

Known limits: A policy rate is not the rate the operator pays. The record names which rate it uses.

Rules for this primitive: `each_reading_shows_last_check_date` = true.

### Rent

What it costs to occupy a home or a place of business, by type and place, from published surveys, listings or rent indices.

| Field | Value |
| --- | --- |
| Family | costs |
| Unit | Local currency per month or per year, and percent change. |
| Economies | personal and business |
| Geography | national, region, state, city, district |
| Refresh | Checked quarterly, and on each release of a rent survey or index. |
| Movement test | beyond range. Year on year. Rent moves slowly, so a longer history is used. |
| Typical publication lag | About 90 days |
| Binds to | The operator's own rent, if they pay one, and the rent of comparable places in the same area. An owner-occupier is exposed to rent only as a measure of the value of the property. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 6 months | Any rent reading not named below. |
| housing | 6 months | Rent for homes, by type of dwelling and place. |
| commercial | 6 months | Rent for shops, offices, workshops and warehouses, by place. |

Source types: Published rent survey or index; Property listing data with stated method; National statistics office housing component.

Known limits: Rent data in many places is thin and uneven. Asking rents are not paid rents. A reading says which it is.

Rules for this primitive: `state_asking_or_paid` = true.

### Fuel

The pump or delivered price of fuels used for transport, power and cooking, and the fares charged for moving people and goods.

| Field | Value |
| --- | --- |
| Family | costs |
| Unit | Local currency per litre, per kilogram or per trip, and percent change. |
| Economies | personal and business |
| Geography | national, region, state, city |
| Refresh | Checked weekly where a regulator or survey publishes weekly, otherwise monthly. |
| Movement test | beyond range. Week on week for fuels, month on month for fares. |
| Typical publication lag | About 14 days |
| Binds to | The fuels and fares the operator actually buys: commuting and household transport, generator fuel, delivery and logistics, cooking gas. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 3 weeks | Any fuel or fare reading not named below. |
| petrol | 3 weeks | Pump price of petrol. |
| diesel | 3 weeks | Pump or delivered price of diesel. |
| cooking_gas | 5 weeks | Price of cooking gas by cylinder size or by weight. |
| transport_fare | 50 days | Fares for public or commercial transport on named routes or in a named city. |

Source types: Regulator or statistics office fuel price watch; Published fare survey; Observed pump prices with stated method.

Known limits: Pump prices differ by place and by station. A reading names its geography. Fuel feeds Prices, Supply and Infrastructure, so it is also an input to those stressors.

### Supply

Whether the goods and inputs an operator depends on can be had, how long they take to arrive, and what they cost at the point of purchase.

| Field | Value |
| --- | --- |
| Family | costs |
| Unit | Days of lead time, an availability rating from a stated scale, and percent change in input price. |
| Economies | personal and business |
| Geography | national, region, state, city, market |
| Refresh | Checked weekly where a source exists, and at least every 4 weeks. |
| Movement test | beyond range. Against the operator's own usual lead time or input price, and against the market's. |
| Typical publication lag | About 14 days |
| Binds to | The goods and inputs the operator buys, taken from their own purchase and stock records, and the suppliers and routes they use. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 4 weeks | Any supply reading not named below. |
| availability | 4 weeks | Whether a named good can be had in a named place, on a stated scale. |
| lead_time | 4 weeks | Days from order to delivery for a named good or supplier route. |
| input_price | 4 weeks | The price the operator or comparable buyers pay for a named input. |

Source types: Market price survey by commodity; Supplier or wholesaler price lists with stated method; Port, border or logistics lead-time reports; The operator's own purchase records.

Known limits: Outside supply data is often weak. The operator's own purchase records are often the best source, and the record says when it relies on them.

### Wages

What people are paid for a defined kind of work, by occupation, sector and place, and the legal minimum where one is set.

| Field | Value |
| --- | --- |
| Family | income |
| Unit | Local currency per month, and percent change. |
| Economies | personal and business |
| Geography | national, region, state, city |
| Refresh | Checked on each release of a labour or pay survey, and at least every 6 months. |
| Movement test | beyond range. Year on year. The minimum wage counts as moved on any change. |
| Typical publication lag | About 180 days |
| Binds to | The operator's own pay (personal) or the pay of their staff and of the local labour market for the same work (business). |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 6 months | Any wage reading not named below. |
| occupation | 6 months | Pay for a named occupation, from a survey or a published benchmark. |
| sector | 6 months | Average pay in a named sector. |
| minimum_wage | Until the next notice | The legal minimum wage. It stays current until a newer notice replaces it. |

Source types: National labour force or household survey; Published pay benchmark with stated method; Minimum wage notice.

Known limits: Wage data is usually slow and coarse, and much work is informal and unmeasured. A benchmark is not what any one person earns. Wages with Prices make real income.

### Markets

The level and movement of traded and non-traded asset prices that the operator's investments and assets depend on.

| Field | Value |
| --- | --- |
| Family | income |
| Unit | Index points, percent change, yield in percent per year. |
| Economies | personal and business |
| Geography | national, regional, global |
| Refresh | Trading daily, fixed income weekly, property at least every 6 months. |
| Movement test | beyond range. Percent change over the stressor window, against the 12-month range of that instrument. |
| Typical publication lag | About 1 days |
| Binds to | The instruments and assets the operator actually holds, with the quantity held. A market reading for something they do not hold is not an exposure. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| trading | 3 days | Prices and index levels of instruments that trade daily. |
| fixed_income | 1 week | Yields on government and other bonds and bills. |
| property | 6 months | Estimated values of property by type and place. |

Source types: Exchange or market operator published prices; Central bank or debt office published yields; Published property value index with stated method.

Known limits: Past movement does not say what comes next. The standard describes what a market did to what the operator holds. It does not forecast, and it gives no advice.

Rules for this primitive: `no_forecast` = true.

### Demand

How much people and businesses are buying in the operator's sector and place, how that changes through the year, and how crowded the field is.

| Field | Value |
| --- | --- |
| Family | income |
| Unit | Index or percent change in sales activity, and counts of comparable businesses. |
| Economies | personal and business |
| Geography | national, region, state, city, market |
| Refresh | Checked monthly, and on each release of a sector or retail activity measure. |
| Movement test | beyond range. Against the same period in earlier years for seasonal series, and against the 12-month range otherwise. |
| Typical publication lag | About 30 days |
| Binds to | For a business, its own sales, orders and bookings by period and the sector they belong to. For a person, the demand for the kind of work their income rests on. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 4 weeks | Any demand reading not named below. |
| sector | 4 weeks | Buying activity in a named sector and place. |
| seasonal | 1 year | The usual seasonal shape of demand for a named sector, built from a full year or more of history. |

Source types: Sector or retail activity survey; Aggregated and anonymised transaction activity with stated method; The operator's own sales, orders and bookings.

Known limits: Demand is the hardest primitive to measure from outside. The operator's own records are usually the main evidence, and the record says so.

### Peers

A group of similar operators, formed without identifying any of them, against which one operator's figure can be set.

| Field | Value |
| --- | --- |
| Family | income |
| Unit | A group figure such as a median, a range or a percentile, with the size of the group. |
| Economies | personal and business |
| Geography | national, region, state, city |
| Refresh | Recomputed at least every 90 days. |
| Movement test | not applicable. A peer figure is a comparator. It is not tested for movement. |
| Typical publication lag | About 30 days |
| Binds to | The operator is placed in a group by a small number of stated attributes, never by identity. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 90 days | A comparison group figure, recomputed at least every 90 days. |

Source types: Aggregated and anonymised records of consenting operators; Published survey groups with stated size.

Known limits: A small group can reveal a person. The group-size, attribute and consent rules in this register are checked by the audit and are not optional.

Rules for this primitive: `minimum_group_size` = 20; `maximum_attributes` = 3; `consent_required` = true.

### Policy

A rule made by a government or regulator that changes what the operator pays, receives, may do or must report, and the date it takes effect.

| Field | Value |
| --- | --- |
| Family | environment |
| Unit | A rule, a rate or an amount, with an effective date. |
| Economies | personal and business |
| Geography | national, region, state, local |
| Refresh | Checked on each official notice, finance act, circular or regulation. |
| Movement test | any change. A new notice with an effective date is a movement. A notice announced but not yet in effect is reported as announced. |
| Typical publication lag | About 0 days |
| Binds to | The taxes, levies, fees and regulations that apply to this operator by kind, place and size, and the dates they apply from. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | Until the next notice | Any policy reading not named below. |
| tax | Until the next notice | A tax or levy rate or base. |
| subsidy | Until the next notice | A subsidy or support payment. |
| fee | Until the next notice | A fee set by a regulator or authority. |
| regulation | Until the next notice | A rule about what the operator may or must do. |

Source types: Official gazette, finance act or regulator circular; Tax authority notice; Published fee schedule.

Known limits: A policy stays in force until a notice replaces it, so it is never stale by age. A reading says whether the rule is announced, in effect or withdrawn.

Rules for this primitive: `state_effective_date` = true.

### Infrastructure

The cost and reliability of the services the operator depends on to trade and live: electricity, internet and mobile data, payment systems and the movement of goods.

| Field | Value |
| --- | --- |
| Family | environment |
| Unit | Local currency per unit of service, hours of outage, a reliability rate, a fee in percent or an amount. |
| Economies | personal and business |
| Geography | national, region, state, city, district |
| Refresh | Checked at least every 6 weeks, and on each tariff notice or published performance report. |
| Movement test | beyond range. Tariffs and fees against their 12-month range. Outages against the operator's usual hours of supply. |
| Typical publication lag | About 30 days |
| Binds to | The services the operator actually uses: the tariff band they are in, the networks and payment rails they accept and the routes they ship on. |
| Evidence status | proposed |

| Variant | Stale after | What it is |
| --- | --- | --- |
| default | 6 weeks | Any infrastructure reading not named below. |
| power | 6 weeks | Electricity tariff and hours of supply. |
| connectivity | 6 weeks | Cost of data and connection, and network reliability. |
| payment_rails | 6 weeks | Fees and success rates of payment systems. |
| logistics | 6 weeks | Cost and reliability of moving goods on named routes. |

Source types: Regulator tariff order; Regulator or operator performance report; Published payment system fee schedule and success rates; The operator's own outage and fee records.

Known limits: Reliability varies by street and by day. A reading names the place and the period it covers.
