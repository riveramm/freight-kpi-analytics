"""Freight carrier KPI report.

Reads weekly carrier performance and lane data, checks data quality,
calculates carrier-mode KPIs, and writes a Markdown report and a chart.

Usage:
    python src/kpi_report.py --data data --out reports
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

REQUIRED_CARRIER_COLUMNS = {
    "week_start", "carrier", "mode", "shipments", "spend",
    "accessorial_spend", "on_time", "damage_claims", "rate_shop_savings",
}
REQUIRED_LANE_COLUMNS = {
    "lane", "shipments", "avg_weight_lb", "avg_cost", "transit_days", "ontime_pct",
}


def load_carrier_weeks(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["week_start"])
    missing = REQUIRED_CARRIER_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")
    return df


def load_lanes(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED_LANE_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")
    return df


def check_quality(carrier: pd.DataFrame) -> list[str]:
    """Return a list of data-quality problems. An empty list means the data passed."""
    problems = []
    if carrier.duplicated(["week_start", "carrier"]).any():
        problems.append("Duplicate rows for the same week and carrier.")
    if (carrier["on_time"] > carrier["shipments"]).any():
        problems.append("On-time shipments exceed total shipments in some rows.")
    if (carrier[["shipments", "spend"]] < 0).any().any():
        problems.append("Negative shipments or spend found.")
    if carrier.isna().any().any():
        problems.append("Missing values found.")
    return problems


def mode_kpis(carrier: pd.DataFrame) -> pd.DataFrame:
    """Roll weekly carrier rows up to one row per mode."""
    grouped = carrier.groupby("mode").agg(
        shipments=("shipments", "sum"),
        spend=("spend", "sum"),
        accessorial_spend=("accessorial_spend", "sum"),
        on_time=("on_time", "sum"),
        damage_claims=("damage_claims", "sum"),
        rate_shop_savings=("rate_shop_savings", "sum"),
    )
    grouped["cost_per_shipment"] = grouped["spend"] / grouped["shipments"]
    grouped["on_time_pct"] = 100 * grouped["on_time"] / grouped["shipments"]
    grouped["damage_per_1k"] = 1000 * grouped["damage_claims"] / grouped["shipments"]
    grouped["accessorial_share_pct"] = 100 * grouped["accessorial_spend"] / grouped["spend"]
    grouped["savings_pct_of_spend"] = 100 * grouped["rate_shop_savings"] / grouped["spend"]
    return grouped.reset_index()


def lane_summary(lanes: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """Top lanes by shipment volume, with cost per shipment and on-time rate."""
    out = lanes.sort_values("shipments", ascending=False).head(top_n).copy()
    out["cost_per_shipment"] = out["avg_cost"]
    return out[["lane", "shipments", "cost_per_shipment", "transit_days", "ontime_pct"]]


def to_markdown(kpis: pd.DataFrame, lanes: pd.DataFrame, problems: list[str]) -> str:
    lines = ["# Freight KPI report", ""]
    lines.append("## Data quality")
    lines += [f"- {p}" for p in problems] or ["- All checks passed."]
    lines.append("")
    lines.append("## KPIs by mode")
    lines.append("")
    lines.append(
        "| Mode | Shipments | Spend | Cost/shipment | On-time % | Damage per 1k | "
        "Accessorial share % | Savings % of spend |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in kpis.iterrows():
        lines.append(
            f"| {r['mode']} | {r['shipments']:,.0f} | ${r['spend']:,.0f} | "
            f"${r['cost_per_shipment']:,.2f} | {r['on_time_pct']:.1f} | "
            f"{r['damage_per_1k']:.2f} | {r['accessorial_share_pct']:.1f} | "
            f"{r['savings_pct_of_spend']:.2f} |"
        )
    lines.append("")
    lines.append("## Top lanes by volume")
    lines.append("")
    lines.append("| Lane | Shipments | Avg cost | Transit days | On-time % |")
    lines.append("|---|---:|---:|---:|---:|")
    for _, r in lanes.iterrows():
        lines.append(
            f"| {r['lane']} | {r['shipments']:,.0f} | ${r['cost_per_shipment']:,.2f} | "
            f"{r['transit_days']} | {r['ontime_pct']:.1f} |"
        )
    return "\n".join(lines) + "\n"


def plot_on_time(kpis: pd.DataFrame, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(kpis["mode"], kpis["on_time_pct"], color=["#2f6690", "#81a4cd"][: len(kpis)])
    ax.set_ylabel("On-time %")
    ax.set_ylim(0, 100)
    ax.set_title("On-time performance by mode")
    for i, v in enumerate(kpis["on_time_pct"]):
        ax.text(i, v + 1, f"{v:.1f}%", ha="center")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("reports"))
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    carrier = load_carrier_weeks(args.data / "sample_carrier_weeks.csv")
    lanes = load_lanes(args.data / "sample_ltl_lanes.csv")

    problems = check_quality(carrier)
    kpis = mode_kpis(carrier)
    top_lanes = lane_summary(lanes)

    (args.out / "kpi_report.md").write_text(to_markdown(kpis, top_lanes, problems))
    plot_on_time(kpis, args.out / "on_time_by_mode.png")
    print(f"Wrote {args.out / 'kpi_report.md'} and on_time_by_mode.png")


if __name__ == "__main__":
    main()
