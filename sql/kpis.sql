-- Carrier KPIs by mode, using the same definitions as src/kpi_report.py.
-- Table: carrier_weeks (one row per week and carrier), loaded from data/sample_carrier_weeks.csv.

SELECT
    mode,
    SUM(shipments)                                        AS shipments,
    ROUND(SUM(spend), 2)                                  AS spend,
    ROUND(SUM(spend) / SUM(shipments), 2)                 AS cost_per_shipment,
    ROUND(100.0 * SUM(on_time) / SUM(shipments), 1)       AS on_time_pct,
    ROUND(1000.0 * SUM(damage_claims) / SUM(shipments), 2) AS damage_per_1k,
    ROUND(100.0 * SUM(accessorial_spend) / SUM(spend), 1) AS accessorial_share_pct,
    ROUND(100.0 * SUM(rate_shop_savings) / SUM(spend), 2) AS savings_pct_of_spend
FROM carrier_weeks
GROUP BY mode
ORDER BY shipments DESC;
