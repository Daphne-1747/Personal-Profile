# Music sales and customer retention

[Open dashboard](https://daphne-1747.github.io/Personal-Profile/) · [中文](#中文) · [SQL](analysis.sql) · [Python](analyze.py) · [Aggregate results](summary.json) · [Download dashboard](https://github.com/Daphne-1747/Personal-Profile/raw/main/index.html)

**Decision** — With limited outreach capacity, which previous high spenders merit a review, and which genre pairing deserves a test?

![Follow-up sensitivity across three thresholds](cover.svg)

### Count orders first

The class dataset covers 1 January 2008 through 22 December 2012. Its 2,143 line items represent 412 distinct invoices, 59 customers and 24 categories. Counting rows would treat multiple tracks on the same invoice as repeat purchases. The analysis checks that each invoice maps to one date and one customer, then counts it once.

### How sensitive is the shortlist?

Fifty-eight customers have seven orders each. The remaining customer has six. I retained frequency as a diagnostic and used two dimensions for segmentation. High spend means a cumulative spend percentile rank of at least 0.75. Recency is measured from the final transaction date. Customers exactly at the cutoff stay in the recent group.

| Gap since last order | High spenders to review | Historical spend | Share of all sales |
|---|---:|---:|---:|
| Over 90 days | 8 of 15 | 1,083.37 | 16.3% |
| Over 168 days, the sample median | 5 of 15 | 654.04 | 9.9% |
| Over 270 days | 2 of 15 | 256.67 | 3.9% |

The 168-day rule is a starting point. Check each person's usual purchase interval before sending an offer. The data do not establish churn or estimate recoverable revenue. Monetary amounts use the source units.

### Which pairing should go into a test?

164 orders spanned multiple categories. Each category gets one vote per invoice. Among the three most frequent pairings with Rock, only Alternative & Punk had lift above one.

| Paired with Rock | Shared invoices | Share of Rock orders | Share of all orders containing the paired genre | Lift |
|---|---:|---:|---:|---:|
| Alternative & Punk | 54 | 25.0% | 22.6% | 1.11 |
| Latin | 50 | 23.1% | 27.7% | 0.84 |
| Metal | 46 | 21.3% | 23.3% | 0.91 |

For Alternative & Punk, lift equals (54 / 216) divided by (93 / 412). A larger study could randomise eligible customers between the usual recommendation and a paired recommendation, measure revenue per assigned customer over a fixed period and monitor opt-outs. No experiment was run. Multiple orders come from the same customers, so the observed association is exploratory.

## 中文

**同样是高消费客户，谁值得优先回访？** 先按发票去重，再看客户差异。59 名客户中有 58 人恰好下单 7 次，频次很难区分人群。按累计消费额百分位排名达到 75% 筛出 15 人，再按距最后购买日的天数筛选。

- 以样本中位数 168 天为门槛，5 人进入回访候选名单，历史消费占全部销售额的 9.9%。调整到 90 天或 270 天后，名单变为 8 人或 2 人。建议先核查个人购买周期。
- 216 笔摇滚乐订单中有 54 笔也购买了另类与朋克，占 25.0%，高于该品类在全部订单中的占比 22.6%。共购提升度为 1.11，不能据此推断推荐能增加 11% 的收入。
- 下一步可按客户随机分配常规推荐和组合推荐，比较同一观察期内的人均销售额，同时监测退订率。小样本结论仍需验证。

## Reproduce the checks

Use Python 3.10+ with SQLite window functions. From this directory run the following commands. Windows users can replace `python` with `py -3`.

```sh
python analyze.py
python -m unittest -v
```

The first command reconciles the published aggregates. The tests run the SQL against invented baskets and check a repeated genre, distinct invoices and the exact cutoff. Open the repository's `index.html` locally for the interactive report. Its figures are embedded so it needs no network connection.

For a full private rerun, use `python analyze.py "/path/to/Music Sales.csv"`. Required columns are `CustomerID`, `InvoiceID`, `InvoiceDate` (US month/day/year or ISO date), `Sales` (positive, at most two decimals) and `Genre`. When supplied, `Quantity` and `UnitPrice` are checked against sales. The script compares the computed results with the snapshot for this specific course dataset. Amounts are stored in hundredths. The snapshot contains group totals only. The original records are excluded.

**Project history** — Individual Python coursework in 2024 covered cleaning, trends, customer preferences and category performance. The 2026 portfolio extension used AI assistance for SQL, sensitivity checks, basket analysis, testing and presentation.
