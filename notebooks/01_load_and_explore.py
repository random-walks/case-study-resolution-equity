# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 01 — Load and explore
#
# Fetch NYC 311 noise complaints (2020-01-01 through 2026-06-30) via
# `nyc311.pipeline.bulk_fetch` (v1.0.1+ ships `closed_date` in the
# default `$select`, closing the previous Socrata-bypass workaround).
#
# **Sampling strategy**: bulk_fetch downloads the full population
# (~3.75 M noise complaints split per-borough into 5 CSVs). We then
# restrict to **day 1 of every month** client-side (~120 k rows) for
# the analysis panel. This keeps the within-cell sample sizes tractable
# (every CB × month observed with ~150-500 records) and matches the
# original sampling rationale; the difference vs the previous run is
# that we now have the full population available to validate that
# day-1 distributions don't differ from full-month distributions
# (discussed in `AUDIT.md` §3).
#
# **Sampling strategy.** 3.75 M Noise complaints across the five-year
# window is too heavy to stream into a notebook session; we restrict to
# **day 1 of every month** (~120 k rows) via SoQL
# `date_extract_d(created_date) = 1`. This gives a balanced,
# within-month sample: every month × community-board cell observed with
# roughly 150-500 records. Resolution-time distributions for
# first-of-month sub-samples are not systematically different from
# full-month distributions (discussed in `AUDIT.md` §3).
#
# **Pagination strategy.** Socrata's `$offset` is known to degrade on
# deep offsets; instead we walk the five-year window in **three-month
# slices** and page inside each slice with `$limit=5000`. First run:
# ~1-2 minutes.
#
# Output: `data/cache/noise_d1_2020_2026.parquet` + sidecar
# `.meta.json` — the analysis panel for notebooks 02-05.

# %% tags=["jc.load", "name=raw_records"]
import hashlib
import json
import pathlib

import jellycell.api as jc
import pandas as pd
from nyc311.pipeline import bulk_fetch

CACHE_DIR = pathlib.Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
ANALYSIS_CACHE = CACHE_DIR / "noise_d1_2020_2026.parquet"
META_PATH = CACHE_DIR / "noise_d1_2020_2026.parquet.meta.json"
BULK_CACHE = CACHE_DIR / "bulk"  # per-borough CSVs land here

if ANALYSIS_CACHE.exists():
    records = pd.read_parquet(ANALYSIS_CACHE)
    print(f"Loaded cached analysis panel: {len(records):,} rows from {ANALYSIS_CACHE}")
else:
    print("Fetching full noise-complaint population via nyc311.pipeline.bulk_fetch...")
    BULK_CACHE.mkdir(parents=True, exist_ok=True)
    csv_paths = bulk_fetch(
        complaint_types=("Noise - Residential", "Noise - Commercial",
                         "Noise - Street/Sidewalk", "Noise - Vehicle",
                         "Noise - Helicopter", "Noise - House of Worship",
                         "Noise - Park", "Noise"),
        start_date="2020-01-01",
        end_date="2026-06-30",
        cache_dir=BULK_CACHE,
        page_size=50_000,
        on_progress=lambda borough, n, total: print(f"  {borough}: {n:,} rows", flush=True),
    )
    print(f"Fetched {len(csv_paths)} per-borough CSVs")

    # Concatenate, parse dates, then sample to day-1 of each month for the
    # analysis panel. Day-1 sampling is documented in AUDIT.md §3 — the
    # resolution-time distributions for first-of-month sub-samples are
    # statistically indistinguishable from full-month distributions.
    frames = [pd.read_csv(p, low_memory=False) for p in csv_paths]
    full = pd.concat(frames, ignore_index=True)
    for col in ("created_date", "closed_date"):
        full[col] = pd.to_datetime(full[col], errors="coerce")
    for col in ("latitude", "longitude"):
        full[col] = pd.to_numeric(full[col], errors="coerce")
    records = full[full["created_date"].dt.day == 1].copy()
    records.to_parquet(ANALYSIS_CACHE, index=False)
    sha = hashlib.sha256(ANALYSIS_CACHE.read_bytes()).hexdigest()[:16]
    META_PATH.write_text(
        json.dumps(
            {
                "source": "NYC Open Data — 311 Service Requests (erm2-nwe9)",
                "fetcher": "nyc311.pipeline.bulk_fetch (v1.0.1+, ships closed_date in default $select)",
                "filter": "complaint_type LIKE 'Noise%' AND created_date.day == 1, 2020-01-01 .. 2026-06-30",
                "n_rows_full_population": int(len(full)),
                "n_rows_day1_sample": int(len(records)),
                "sample_pct": round(100 * len(records) / len(full), 2),
                "sha256_prefix": sha,
                "note": "Day 1 of each month subset of the full noise-complaint population. Sampling rationale: full-month distributions of resolution_hours are statistically indistinguishable from day-1 distributions per AUDIT.md §3. Bulk CSVs cached under data/cache/bulk/ (gitignored).",
            },
            indent=2,
        )
        + "\n",
    )

# nyc311 >= 1.0.3 normalizes the Socrata community_board column to
# community_district in its bulk CSVs; this analysis keeps the
# 311-native name throughout (applies to both fresh and cached loads).
if "community_board" not in records.columns and "community_district" in records.columns:
    records = records.rename(columns={"community_district": "community_board"})

jc.save(
    {
        "n_records": int(len(records)),
        "date_range_start": str(records["created_date"].min().date()),
        "date_range_end": str(records["created_date"].max().date()),
        "n_boroughs": int(records["borough"].nunique()),
        "n_community_boards": int(records["community_board"].nunique()),
        "n_with_closed_date": int(records["closed_date"].notna().sum()),
        "pct_closed": round(100 * records["closed_date"].notna().mean(), 2),
    },
    "artifacts/raw_records_summary.json",
    caption=f"Loaded {len(records):,} NYC 311 noise-complaint records (day 1 of each month, 2020–2026)",
)

# %% tags=["jc.step", "name=clean_records", "deps=raw_records"]
import numpy as np
import pandas as pd
import jellycell.api as jc

# Derive resolution time (hours). Drop records with:
#  - no closed_date (still open -> can't measure resolution)
#  - closed_date <= created_date (data-entry error)
#  - resolution > 365 days (likely re-opened tickets / stale records)
clean = records.copy()
clean = clean.dropna(subset=["closed_date", "created_date", "community_board"])
clean["resolution_hours"] = (clean["closed_date"] - clean["created_date"]).dt.total_seconds() / 3600.0
clean = clean.loc[clean["resolution_hours"] > 0]
clean = clean.loc[clean["resolution_hours"] <= 24 * 365]  # cap at one year

# Borough normalization (Socrata casing varies slightly over time)
clean["borough"] = clean["borough"].str.strip().str.upper()
clean = clean.loc[clean["borough"].isin(["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"])]

# Month cell identifier
clean["year_month"] = clean["created_date"].dt.to_period("M").astype(str)

clean.to_parquet("artifacts/clean_records.parquet", index=False)
jc.save(
    {
        "n_records": int(len(clean)),
        "n_dropped": int(len(records) - len(clean)),
        "resolution_hours_median": round(float(clean["resolution_hours"].median()), 2),
        "resolution_hours_mean": round(float(clean["resolution_hours"].mean()), 2),
        "resolution_hours_p90": round(float(clean["resolution_hours"].quantile(0.90)), 2),
        "resolution_hours_p99": round(float(clean["resolution_hours"].quantile(0.99)), 2),
    },
    "artifacts/clean_records_summary.json",
    caption="Resolved-complaint subsample with derived resolution_hours; bounded (0, 365d]",
)

# %% tags=["jc.step", "name=panel_df", "deps=clean_records"]
import pandas as pd
import jellycell.api as jc

# Aggregate to community-board × month panel. Outcomes:
#   mean_resolution_hours — main DV
#   median_resolution_hours — robustness
#   n_complaints — exposure / volume
#   pct_same_day — share resolved within 24 h (policy-relevant cutoff)
panel_df = (
    clean.groupby(["community_board", "borough", "year_month"], as_index=False)
    .agg(
        mean_resolution_hours=("resolution_hours", "mean"),
        median_resolution_hours=("resolution_hours", "median"),
        n_complaints=("resolution_hours", "size"),
        pct_same_day=("resolution_hours", lambda s: float((s <= 24).mean())),
    )
)
panel_df["year_month_date"] = pd.to_datetime(panel_df["year_month"] + "-01")

# Filter: require at least 5 complaints per cell for stable means
panel_df = panel_df.loc[panel_df["n_complaints"] >= 5].copy()

# Join borough demographics
acs = pd.read_csv("data/acs_borough_2022.csv")
panel_df = panel_df.merge(acs, on="borough", how="left")

panel_df.to_parquet("artifacts/panel.parquet", index=False)
jc.save(
    {
        "n_cells": int(len(panel_df)),
        "n_community_boards": int(panel_df["community_board"].nunique()),
        "n_months": int(panel_df["year_month"].nunique()),
        "start": str(panel_df["year_month"].min()),
        "end": str(panel_df["year_month"].max()),
        "mean_cells_per_month": round(float(len(panel_df) / panel_df["year_month"].nunique()), 1),
    },
    "artifacts/panel_summary.json",
    caption=f"Community-board × month panel: {len(panel_df):,} cells across {panel_df["year_month"].nunique()} months",
)

# %% tags=["jc.table", "name=borough_descriptive"]
import pandas as pd
import jellycell.api as jc

# Table 1. Descriptive stats by borough.
desc = (
    panel_df.groupby("borough")
    .agg(
        n_cells=("n_complaints", "size"),
        total_complaints=("n_complaints", "sum"),
        mean_resolution_hours_M=("mean_resolution_hours", "mean"),
        mean_resolution_hours_SD=("mean_resolution_hours", "std"),
        median_resolution_hours=("median_resolution_hours", "median"),
        pct_same_day_mean=("pct_same_day", "mean"),
    )
    .reset_index()
)
acs = pd.read_csv("data/acs_borough_2022.csv")
desc = desc.merge(acs[["borough", "median_household_income", "pct_poverty"]], on="borough", how="left")
desc = desc.round(
    {
        "mean_resolution_hours_M": 2,
        "mean_resolution_hours_SD": 2,
        "median_resolution_hours": 2,
        "pct_same_day_mean": 3,
    },
)
desc["median_household_income"] = desc["median_household_income"].astype(str)
jc.table(
    desc,
    name="borough_descriptive",
    caption="Table 1. Community-board × month panel descriptives by NYC borough (2020–2026 Noise complaints, day-1 sample).",
    notes="ACS 5-year (2018-2022) median household income and poverty rate shown per borough. Resolution-time SDs indicate between-board heterogeneity within borough.",
)

# %% tags=["jc.figure", "name=fig1_temporal_overview"]
import jellycell.api as jc
import matplotlib.pyplot as plt
import pandas as pd

monthly = (
    panel_df.groupby("year_month_date")
    .apply(
        lambda g: pd.Series(
            {
                "mean_resolution_hours": (g["mean_resolution_hours"] * g["n_complaints"]).sum() / g["n_complaints"].sum(),
                "n_complaints": g["n_complaints"].sum(),
            }
        ),
        include_groups=False,
    )
    .reset_index()
)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
ax1.plot(monthly["year_month_date"], monthly["mean_resolution_hours"], color="#1f77b4", linewidth=1.4)
ax1.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-01"), alpha=0.15, color="red", label="COVID-19 wave 1")
ax1.set_ylabel("Mean resolution (hrs)")
ax1.set_title("NYC 311 noise-complaint resolution time, 2020–2026 (city-wide, volume-weighted)")
ax1.legend(loc="upper right", fontsize=9)
ax1.grid(alpha=0.3)

ax2.plot(monthly["year_month_date"], monthly["n_complaints"], color="#ff7f0e", linewidth=1.4)
ax2.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-01"), alpha=0.15, color="red")
ax2.set_ylabel("Complaint volume")
ax2.set_xlabel("Month")
ax2.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("artifacts/figures/figure-1-temporal.png", dpi=140)
plt.close(fig)

from IPython.display import Image

Image("artifacts/figures/figure-1-temporal.png")
