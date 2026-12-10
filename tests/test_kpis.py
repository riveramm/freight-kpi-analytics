import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from kpi_report import check_quality, mode_kpis  # noqa: E402


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "week_start": pd.to_datetime(["2026-08-24", "2026-08-24", "2026-08-31"]),
            "carrier": ["A", "B", "A"],
            "mode": ["Parcel", "LTL", "Parcel"],
            "shipments": [100, 50, 200],
            "spend": [1000.0, 5000.0, 2000.0],
            "accessorial_spend": [100.0, 500.0, 200.0],
            "on_time": [90, 45, 180],
            "damage_claims": [1, 0, 2],
            "rate_shop_savings": [50.0, 250.0, 100.0],
        }
    )


def test_mode_kpis_rollup():
    kpis = mode_kpis(sample_frame()).set_index("mode")
    parcel = kpis.loc["Parcel"]
    assert parcel["shipments"] == 300
    assert parcel["cost_per_shipment"] == pytest.approx(10.0)
    assert parcel["on_time_pct"] == pytest.approx(90.0)
    assert parcel["damage_per_1k"] == pytest.approx(10.0)
    assert parcel["accessorial_share_pct"] == pytest.approx(10.0)


def test_clean_data_passes_quality_checks():
    assert check_quality(sample_frame()) == []


def test_on_time_above_shipments_is_flagged():
    df = sample_frame()
    df.loc[0, "on_time"] = 999
    assert any("On-time" in p for p in check_quality(df))


def test_duplicate_week_carrier_is_flagged():
    df = pd.concat([sample_frame(), sample_frame().iloc[[0]]], ignore_index=True)
    assert any("Duplicate" in p for p in check_quality(df))
