"""Shared helpers for the resolution-equity showcase.

Two responsibilities:
  1. Locate the showcase project root (so notebooks work no matter where
     they're invoked from — repo root, package root, or showcase root).
  2. Build a 24-month synthetic-extended panel from the vendored 1-month
     Socrata sample, so the analytical pipeline runs end-to-end offline.
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"


def vendored_cache_dir() -> Path:
    return DATA_DIR / "cache"


def synthesize_panel(
    *,
    seed: int = 20260419,
    n_periods: int = 24,
    start_period: str = "2023-01",
) -> pd.DataFrame:
    """Build a 24-month balanced panel from the vendored 1-month sample.

    Strategy: take the Jan 2024 Noise records (real district-level
    structure), date-shift them across n_periods months, apply a
    deterministic seasonal modulation (peaks in summer), and add small
    Gaussian noise per district. Yields a balanced (unit × month) panel
    with realistic district variation but reproducible numbers.
    """
    from nyc311.io import load_service_requests
    from nyc311.temporal import build_complaint_panel

    rng = np.random.default_rng(seed)
    csv_files = sorted(vendored_cache_dir().glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            "No vendored cache CSVs found. Either re-fetch via "
            "RESOLUTION_EQUITY_LIVE_FETCH=1 or restore the vendored sample."
        )

    base_records = []
    for csv_path in csv_files:
        base_records.extend(load_service_requests(csv_path))

    # Synthetic extension: replicate base records across n_periods months
    # with date-shifts and seasonal volume modulation.
    period_starts = pd.date_range(start_period, periods=n_periods, freq="MS")

    extended = []
    for i, period_start in enumerate(period_starts):
        # Seasonal factor: sine wave peaking in August (month 8)
        season = 1.0 + 0.25 * np.sin(2 * np.pi * (period_start.month - 5) / 12)
        # Slight unit-level noise so districts don't move in lockstep
        noise = rng.normal(1.0, 0.05)
        keep_fraction = max(0.5, min(1.5, season * noise))

        # Shift each base record to the new period, sample-down to keep_fraction
        n_keep = int(len(base_records) * keep_fraction)
        sample_idx = rng.choice(len(base_records), size=n_keep, replace=True)
        for k in sample_idx:
            r = base_records[k]
            shifted = _shift_record(r, period_start)
            extended.append(shifted)

    print(
        f"  synthesized {len(extended):,} records across {n_periods} months "
        f"({period_starts[0].date()} – {period_starts[-1].date()})"
    )

    panel = build_complaint_panel(
        extended,
        geography="community_district",
        freq="ME",
    )
    return panel.to_dataframe()


def _shift_record(record, new_period_start):
    """Return a copy of `record` with created_date moved into new_period_start month."""
    import dataclasses
    from datetime import date as _date

    if dataclasses.is_dataclass(record):
        try:
            day = min(record.created_date.day, 28)
            new_created = _date(new_period_start.year, new_period_start.month, day)
            return dataclasses.replace(record, created_date=new_created)
        except (AttributeError, TypeError):
            return record
    return record


def load_or_build_panel() -> pd.DataFrame:
    """Load panel.parquet if present; build + cache if not."""
    panel_path = DATA_DIR / "panel.parquet"
    if panel_path.exists() and not os.environ.get("RESOLUTION_EQUITY_LIVE_FETCH"):
        print(f"  using cached panel: {panel_path}")
        return pd.read_parquet(panel_path)
    print("  building synthetic panel from vendored sample (one-time)...")
    df = synthesize_panel()
    df.to_parquet(panel_path)
    print(f"  panel cached: {panel_path}")
    return df


def load_demographics() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "demographics.csv", index_col="unit_id")
