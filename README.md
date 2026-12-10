# Freight KPI Analytics

A small analytics project that turns weekly carrier performance data into
a KPI report. It checks the data first, rolls it up by carrier mode, and
produces a Markdown report and a chart.

The data is sample data for demonstration. It does not come from a real
shipper or carrier.

## What it does

- **Data quality checks:** duplicate week and carrier rows, on-time counts
  larger than shipment counts, negative values, and missing values.
- **KPIs by mode (Parcel, LTL):** shipments, spend, cost per shipment,
  on-time %, damage claims per 1,000 shipments, accessorial share of spend,
  and rate-shopping savings as a share of spend.
- **Top lanes:** the highest-volume lanes with cost, transit time and on-time %.
- **Outputs:** `reports/kpi_report.md` and `reports/on_time_by_mode.png`.

## Key findings

From the sample data (see `reports/kpi_report.md`):

- **Cost per shipment:** LTL averages about $303, versus $9.36 for parcel.
- **On-time %:** LTL is 91.9%, versus 94.3% for parcel.
- **Damage claims per 1,000 shipments:** LTL is 19.3, versus 4.7 for parcel.
- **Accessorial share of spend:** 16.0% for LTL, versus 11.0% for parcel.
- **Top lane by volume:** Orlando to Atlanta, with 410 shipments at $248 each.

![On-time performance by mode](reports/on_time_by_mode.png)

## Limitations

- The data is a small sample, so the figures show how the calculations work, not real performance.
- The lane table covers only LTL lanes out of Orlando.
- Weekly data is summed before rates are calculated, which keeps busier weeks from being underweighted.

## Companion dashboard

I also built an interactive web dashboard on the same three sample files. It shows:

- **Headline cards:** shipments, freight spend, parcel and LTL cost per shipment, on-time %, and accessorials as a share of spend, each with the last 4 weeks compared to the 4 before.
- **Weekly trends:** spend by mode and on-time % by week.
- **Carrier scorecard:** a table and an on-time chart by carrier.
- **Accessorials and lanes:** charges by type (fuel, residential, liftgate and others) and the top LTL lanes.
- **Rate shopping:** estimated savings from choosing the lowest-cost carrier.

This repo recalculates the same KPIs in Python and SQL, with tests, so the dashboard's numbers can be checked.

![Dashboard overview](reports/dashboard_overview.png)

![Carrier scorecard](reports/dashboard_carriers.png)

## Project layout

```
data/        sample CSVs (carrier weeks, LTL lanes, accessorials)
src/         kpi_report.py - loading, checks, KPI calculations, report
sql/         kpis.sql - the same KPIs written as SQL
tests/       pytest tests for the KPI math and data checks
reports/     generated report and chart
```

## Run it

```bash
pip install -r requirements.txt
python src/kpi_report.py --data data --out reports
pytest
```

## Notes on the method

- Cost per shipment = total spend / total shipments.
- On-time % = on-time shipments / total shipments.
- Damage per 1k = damage claims / shipments x 1,000.
- Accessorial share = accessorial spend / total spend.
- Rates are calculated after summing the weekly rows, not by averaging weekly
  percentages, so busier weeks count more.

## Tools

Python (pandas, matplotlib, pytest) and SQL.

## Copyright
© 2026 Melanie Rivera. All rights reserved. Shared as a portfolio for viewing. Please don't copy, reuse or redistribute this work without permission.
