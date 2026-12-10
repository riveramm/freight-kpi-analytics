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
