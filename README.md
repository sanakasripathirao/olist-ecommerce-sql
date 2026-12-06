# Olist E-Commerce: What Late Delivery Actually Costs

**[Portfolio write-up →](https://sanakasripathirao.github.io/#work)** · the short version,
with the decision this supports.

**Question:** Olist promises a delivery date. What happens to the business when an order
misses it?

**Finding:** The estimate is padded by roughly 11 days, and 92% of orders beat it. The 8%
that don't are not slightly disappointed — their average review falls from **4.30 to 2.57**,
and **53.9% of late orders get 1 or 2 stars** against 9.2% of on-time orders. Because **97%
of Olist customers never place a second order**, a late *first* delivery measurably reduces
the chance of a second one at all (2.51% vs 3.04%, p = 0.0096).

![Review score by delivery status](output/delivery_vs_review.png)

**Stack:** SQL (SQLite, CTEs, window functions), Python, Pandas, Matplotlib.
**Scale:** 99,441 orders across 8 relational tables, 96,470 delivered orders with usable dates.

---

## Why this dataset

The Brazilian e-commerce dataset published by Olist is a real marketplace export, not a
tutorial fixture: ~100k orders, 9 published tables (8 loaded here — the 61 MB geolocation
file is excluded as unnecessary), genuine mess (duplicate reviews, missing delivery
timestamps, orders stuck in `unavailable`). It is the closest thing to a production schema
a student can get without an employer, and it lets the analysis live in SQL rather than in
a notebook — which is how the job is actually done.

## Data model

```
customers ──┐
            ├── orders ──┬── order_items ── products ── category_translation
            │            ├── payments
            │            └── reviews
            └── sellers
```

Loaded into SQLite by `src/build_db.py`, with indexes on every join key. Dates are
normalised to `YYYY-MM-DD HH:MM:SS` so `julianday()` arithmetic works, and numeric columns
are coerced at load time rather than in each query.

| Table | Rows |
|---|---|
| customers | 99,441 |
| orders | 99,441 |
| order_items | 112,650 |
| payments | 103,886 |
| reviews | 99,224 |
| products | 32,951 |
| sellers | 3,095 |
| category_translation | 71 |

## Findings

### 1. Late delivery costs about 1.7 stars

| Delivery | Orders | Avg review | % 1–2 star |
|---|---|---|---|
| On time or early | 88,163 | **4.30** | 9.2% |
| Late | 7,661 | **2.57** | **53.9%** |

The damage scales with how late the order is:

| Delay | Orders | Avg review |
|---|---|---|
| 1–29 days early | 84,376 | 4.30 |
| On time | 1,450 | 4.16 |
| Late 1–7 days | 4,409 | 3.19 |
| Late 8–30 days | 2,909 | **1.70** |

![Review score by delay bucket](output/delay_buckets.png)

### 2. The estimate is padded by 11 days

| | Days |
|---|---|
| Average actual delivery | 12.6 |
| Average promised delivery | 23.7 |
| Average margin | **11.2 days early** |
| Orders that still miss | 8.1% |

![Delivery accuracy](output/late_by_state.png)

The buffer is doing its job for most customers, but it also means a late order has already
absorbed eleven days of slack and *still* missed. That is the group worth intervening on,
and it is 8% of volume — small enough to target individually.

### 3. Geography is the strongest predictor of lateness

São Paulo handles 40,494 orders at 5.9% late and 8.8 days average delivery. Alagoas runs
23.9% late on 397 orders, Maranhão 19.7%, Piauí 16.0%. The spread is not random — it tracks
distance from the São Paulo seller cluster.

### 4. Almost nobody comes back

| Orders per customer | Customers | Share |
|---|---|---|
| 1 | 90,557 | **97.0%** |
| 2 | 2,573 | 2.8% |
| 3+ | 228 | 0.2% |

This is the finding that reframes everything above. In a business with a 97% one-order
rate, a bad first experience is not a discountable annoyance — there is no second
transaction to recover it in.

### 5. Revenue is concentrated, and instalments drive order size

The top decile of sellers (297 of 2,970) accounts for **67.1%** of delivered revenue.
Customers paying in 7+ instalments spend **BRL 337** per order against **BRL 121** for
those paying in full — a 2.8x difference, which is partly a proxy for basket size rather
than a lever in itself.

## The finding I threw away

My first test of "does late delivery lose customers" compared repeat rates between
customers who had ever experienced a late order and those who hadn't. It said late
customers repeat **more** (4.61% vs 2.85%).

That result is an artifact. A customer who orders five times has five chances to hit a
late delivery, so "had a late order" is partly a *consequence* of being a repeat customer.
The comparison runs backwards.

The corrected test restricts to each customer's **first** delivered order and asks whether
a second order ever happens (`sql/11_first_order_experience.sql`):

| First experience | Customers | Placed a 2nd order |
|---|---|---|
| Late | 7,604 | 2.51% |
| On time | 85,746 | 3.04% |

Two-proportion z-test: **z = −2.59, p = 0.0096**. Real, but small in absolute terms —
because the repeat rate is low for everyone. Both queries are kept in the repo, because
the wrong version is the more instructive one.

![Repeat rate by first-order experience](output/first_order_repeat.png)

## Honest limitations

1. **The data stops in August 2018.** It is a historical snapshot, not current market
   conditions. The monthly revenue series is also truncated at both ends — September and
   December 2016 contain a single order each — so trend readings should start from 2017-01.
2. **No causal claim.** Late delivery correlates with bad reviews, but a long or
   badly-handled route may drive both. The p-value in the repeat-purchase test says the
   difference is unlikely to be noise, not that lateness caused it.
3. **Reviews were deduplicated by maximum score.** 547 orders carry more than one review;
   taking the max is a defensible but arbitrary choice that slightly flatters scores.
4. **"Late" is measured against Olist's own estimate**, which they control. A padded
   estimate mechanically reduces the late rate. The 11-day margin is the real story.
5. **Small-sample artifact:** the `late 30+ days` bucket (343 orders) shows a *higher*
   score (2.03) than `late 8–30 days` (1.70). That is noise from a thin bucket, not a
   rebound — worth stating so nobody reads a trend into it.
6. **Revenue is item price only**, excluding freight and refunds.

## Files

```
sql/01_delivery_vs_review.sql      late vs on-time review scores
sql/02_delay_buckets.sql           score by delay bucket
sql/03_late_rate_by_state.sql      lateness by customer state
sql/04_revenue_by_category.sql     revenue and freight share by category
sql/05_monthly_revenue.sql         monthly revenue with MoM growth (window fn)
sql/06_repeat_purchase.sql         orders-per-customer distribution
sql/07_seller_concentration.sql    revenue deciles (NTILE)
sql/08_delivery_accuracy.sql       estimate vs actual
sql/09_instalments.sql             order value by payment plan
sql/10_late_delivery_vs_repeat.sql the confounded version (kept on purpose)
sql/11_first_order_experience.sql  the corrected version
src/download_data.py               fetch the 8 source CSVs
src/build_db.py                    load into SQLite, index the join keys
src/run_analysis.py                run all queries, export CSVs, build charts
output/queries/                    one CSV per query
output/*.png                       charts used above
```

## Run

```bash
pip install pandas matplotlib
python src/download_data.py     # ~64 MB of CSVs into data/raw/
python src/build_db.py          # builds data/olist.db
python src/run_analysis.py      # 11 queries -> CSVs + 6 charts
```

Raw data and the SQLite file are gitignored; both are rebuilt by the commands above.

## What I would do next

- Fit a model that predicts, at day 5, which in-flight orders will miss the estimate —
  turning this from description into a targeting tool.
- Test whether the effect of lateness is monotonic across states or driven by a few routes.
- Replace the "max review score" deduplication with a documented rule (latest review wins).

## Data source

Olist, *Brazilian E-Commerce Public Dataset* — CC BY-NC-SA 4.0.
