# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 01 — Load and explore
#
# Fetch NYC 311 noise complaints (2020-01-01 through 2026-06-30) via
# `nyc311.pipeline.bulk_fetch` (v1.0.4+ — the first release whose CSV
# cache preserves full-timestamp `closed_date` rather than truncating it
# to whole days, per random-walks/nyc311#28).
#
# **Sample**: the analysis uses the full population that `bulk_fetch`
# returns (about 4.9 M noise complaints, split per borough into five
# CSVs). An earlier version of this study kept only complaints filed on
# day 1 of each month; the `day1_check` cell below compares that
# subsample with the full population and shows why it was dropped (it
# matches the full population on borough medians but distorts the
# monthly series, because 1 January and 1 December are unusual days).
#
# Output: `data/cache/noise_2020_2026.parquet` (gitignored record-level
# cache) plus the committed summaries and panel under `artifacts/`.

# %% tags=["jc.load", "name=raw_records"]
import glob
import hashlib
import json
import pathlib

import jellycell.api as jc
import pandas as pd
from nyc311.pipeline import bulk_fetch

CACHE_DIR = pathlib.Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
ANALYSIS_CACHE = CACHE_DIR / "noise_2020_2026.parquet"
META_PATH = CACHE_DIR / "noise_2020_2026.parquet.meta.json"
BULK_CACHE = CACHE_DIR / "bulk"  # per-borough CSVs land here
COLUMNS = ["created_date", "closed_date", "complaint_type", "descriptor",
           "borough", "community_district"]

if ANALYSIS_CACHE.exists():
    records = pd.read_parquet(ANALYSIS_CACHE)
    print(f"Loaded cached records: {len(records):,} rows from {ANALYSIS_CACHE}")
else:
    BULK_CACHE.mkdir(parents=True, exist_ok=True)
    csv_paths = sorted(glob.glob(str(BULK_CACHE / "*.csv")))
    if len(csv_paths) < 5:
        print("Fetching full noise-complaint population via nyc311.pipeline.bulk_fetch...")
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
    print(f"Reading {len(csv_paths)} per-borough CSVs")
    frames = [pd.read_csv(p, usecols=COLUMNS, low_memory=False) for p in csv_paths]
    records = pd.concat(frames, ignore_index=True)
    for col in ("created_date", "closed_date"):
        records[col] = pd.to_datetime(records[col], errors="coerce")
    records.to_parquet(ANALYSIS_CACHE, index=False)
    sha = hashlib.sha256(ANALYSIS_CACHE.read_bytes()).hexdigest()[:16]
    META_PATH.write_text(
        json.dumps(
            {
                "source": "NYC Open Data — 311 Service Requests (erm2-nwe9)",
                "fetcher": "nyc311.pipeline.bulk_fetch (v1.0.4+, preserves full-timestamp closed_date in CSV cache)",
                "filter": "complaint_type LIKE 'Noise%', 2020-01-01 .. 2026-06-30, full population",
                "n_rows": int(len(records)),
                "sha256_prefix": sha,
            },
            indent=2,
        )
        + "\n",
    )

# nyc311 >= 1.0.3 normalizes the Socrata community_board column to
# community_district in its bulk CSVs; this analysis keeps the
# 311-native name throughout.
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
        "complaints_per_year": int(round(len(records) / 6.5)),
    },
    "artifacts/raw_records_summary.json",
    caption=f"Loaded {len(records):,} NYC 311 noise-complaint records (full population, 2020-01 to 2026-06)",
)

# %% tags=["jc.step", "name=clean_records", "deps=raw_records"]
import numpy as np
import pandas as pd
import jellycell.api as jc

# Derive resolution time (hours). Drop records with:
#  - no closed_date (still open -> can't measure resolution)
#  - closed_date <= created_date (data-entry error)
#  - resolution > 365 days (likely re-opened tickets / stale records)
clean = records.dropna(subset=["closed_date", "created_date", "community_board"]).copy()
clean["resolution_hours"] = (clean["closed_date"] - clean["created_date"]).dt.total_seconds() / 3600.0
clean = clean.loc[(clean["resolution_hours"] > 0) & (clean["resolution_hours"] <= 24 * 365)]

# Borough normalization (Socrata casing varies slightly over time)
clean["borough"] = clean["borough"].str.strip().str.upper()
clean = clean.loc[clean["borough"].isin(["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"])]

# Routing agency, from complaint type (the bulk CSV has no agency
# column; the mapping was checked against the Socrata `agency` field).
# The bare "Noise" type is DEP's (construction, equipment, alarms, etc.),
# "Noise - Helicopter" is EDC's, and every other "Noise - <subtype>" type
# is NYPD's.
clean["agency"] = np.select(
    [clean["complaint_type"] == "Noise", clean["complaint_type"] == "Noise - Helicopter"],
    ["DEP", "EDC"],
    default="NYPD",
)

clean["year_month"] = clean["created_date"].dt.to_period("M").astype(str)

# Record-level data is too large to commit (~4.9 M rows); it stays in the
# gitignored cache and only aggregates go to artifacts/.
clean.to_parquet("data/cache/clean_records.parquet", index=False)

h = clean["resolution_hours"]
_long = h > 24
jc.save(
    {
        "n_records": int(len(clean)),
        "n_dropped": int(len(records) - len(clean)),
        "resolution_hours_median": round(float(h.median()), 2),
        "resolution_hours_mean": round(float(h.mean()), 2),
        "resolution_hours_p75": round(float(h.quantile(0.75)), 2),
        "resolution_hours_p90": round(float(h.quantile(0.90)), 2),
        "resolution_hours_p99": round(float(h.quantile(0.99)), 2),
        "pct_within_24h": round(100 * float((h <= 24).mean()), 2),
        "pct_over_7d": round(100 * float((h > 24 * 7).mean()), 2),
        "pct_of_total_hours_from_over_24h": round(100 * float(h[_long].sum() / h.sum()), 1),
        "pct_dep": round(100 * float((clean["agency"] == "DEP").mean()), 2),
        "pct_edc_helicopter": round(100 * float((clean["agency"] == "EDC").mean()), 2),
    },
    "artifacts/clean_records_summary.json",
    caption="Resolved complaints with derived resolution_hours, bounded (0, 365 d]",
)

# %% tags=["jc.step", "name=day1_check", "deps=clean_records"]
import jellycell.api as jc
import numpy as np
import pandas as pd

# Representativeness check for the day-1-of-month subsample an earlier
# version of this study used. Same cleaning as above; compare day-1
# complaints with the full population.
d1 = clean["created_date"].dt.day == 1


def _summ(s):
    return {
        "n": int(len(s)),
        "median_hours": round(float(s.median()), 3),
        "mean_hours": round(float(s.mean()), 2),
        "p90_hours": round(float(s.quantile(0.9)), 2),
        "pct_within_24h": round(100 * float((s <= 24).mean()), 2),
    }


by_borough = {}
for b, g in clean.groupby("borough"):
    gd1 = d1.loc[g.index]
    by_borough[b] = {
        "full": _summ(g["resolution_hours"]),
        "day1": _summ(g.loc[gd1, "resolution_hours"]),
    }

_ym = clean["created_date"].dt.to_period("M")
m_full = clean.groupby(_ym)["resolution_hours"].mean()
m_d1 = clean.loc[d1].groupby(_ym[d1])["resolution_hours"].mean()
_m = pd.concat([m_full, m_d1], axis=1, keys=["full", "d1"]).dropna()
by_moy_full = m_full.groupby(m_full.index.month).mean()
by_moy_d1 = m_d1.groupby(m_d1.index.month).mean()
jan1 = d1 & (clean["created_date"].dt.month == 1)

jc.save(
    {
        "overall": {
            "full": _summ(clean["resolution_hours"]),
            "day1": _summ(clean.loc[d1, "resolution_hours"]),
            "jan1_only": _summ(clean.loc[jan1, "resolution_hours"]),
        },
        "by_borough": by_borough,
        "monthly_mean_correlation_full_vs_day1": round(float(_m["full"].corr(_m["d1"])), 3),
        "peak_month_full": int(by_moy_full.idxmax()),
        "peak_month_day1": int(by_moy_d1.idxmax()),
        "december_mean_full": round(float(by_moy_full[12]), 1),
        "december_mean_day1": round(float(by_moy_d1[12]), 1),
        "note": (
            "Day-1 complaints match the full population closely on borough medians, "
            "but the monthly mean series correlates only moderately with the full-month "
            "series and the day-1 sample puts the seasonal peak in December, which the full "
            "population does not show. The analysis therefore uses the full population."
        ),
    },
    "artifacts/day1_vs_full.json",
    caption="Day-1-of-month subsample vs full population: resolution-time summaries",
)

# %% tags=["jc.table", "name=borough_distribution"]
import jellycell.api as jc
import numpy as np
import pandas as pd

# Table 2 (manuscript). Record-level distribution of resolution time by
# borough: the median and the long tail, not only the mean.
acs = pd.read_csv("data/acs_borough_2022.csv")


def _dist(g):
    h = g["resolution_hours"]
    return pd.Series(
        {
            "n_complaints": int(len(h)),
            "median_hours": round(float(h.median()), 2),
            "p75_hours": round(float(h.quantile(0.75)), 2),
            "p90_hours": round(float(h.quantile(0.90)), 2),
            "pct_within_24h": round(100 * float((h <= 24).mean()), 1),
            "pct_over_7d": round(100 * float((h > 24 * 7).mean()), 2),
            "mean_hours": round(float(h.mean()), 2),
            "pct_dep": round(100 * float((g["agency"] == "DEP").mean()), 1),
            "pct_helicopter": round(100 * float((g["agency"] == "EDC").mean()), 2),
        }
    )


# Two scopes: every complaint, and every complaint except helicopter
# complaints (EDC), which close after weeks and dominate the means.
dist = pd.concat(
    [
        clean.groupby("borough").apply(_dist, include_groups=False).reset_index().assign(scope="all"),
        clean.loc[clean["agency"] != "EDC"]
        .groupby("borough").apply(_dist, include_groups=False).reset_index().assign(scope="excl_helicopter"),
    ],
    ignore_index=True,
)
dist["n_complaints"] = dist["n_complaints"].astype(int)
dist = dist.merge(acs[["borough", "median_household_income", "pct_poverty"]], on="borough", how="left")
dist.to_parquet("artifacts/borough_distribution.parquet", index=False)
jc.table(
    dist,
    name="borough_distribution",
    caption="Table 2. Resolution time by borough, complaint level (2020-01 to 2026-06, full population), with and without helicopter complaints.",
    notes="Median and percentiles in hours. pct_dep = share routed to DEP (complaint_type 'Noise'); pct_helicopter = share routed to EDC ('Noise - Helicopter'); the rest route to NYPD. ACS 2018-2022 income and poverty shown for context.",
)

# %% tags=["jc.step", "name=panel_df", "deps=clean_records"]
import pandas as pd
import jellycell.api as jc

# Aggregate to community-board × month panel. Outcomes:
#   mean_resolution_hours — cell mean (helicopter complaints excluded)
#   median_resolution_hours — cell median
#   n_complaints — exposure / volume
#   pct_same_day — share resolved within 24 h
# Helicopter complaints (EDC, about 2% of the total) are excluded from
# the panel: they close after a median of about five weeks, are not a
# neighbourhood-level service response, and would otherwise dominate
# every cell mean in Manhattan and Queens. Table 2 reports them.
panel_df = (
    clean.loc[clean["agency"] != "EDC"]
    .groupby(["community_board", "borough", "year_month"], as_index=False)
    .agg(
        mean_resolution_hours=("resolution_hours", "mean"),
        median_resolution_hours=("resolution_hours", "median"),
        n_complaints=("resolution_hours", "size"),
        pct_same_day=("resolution_hours", lambda s: float((s <= 24).mean())),
    )
)
panel_df["year_month_date"] = pd.to_datetime(panel_df["year_month"] + "-01")

# Require at least 5 complaints per cell for stable means
n_cells_before = len(panel_df)
panel_df = panel_df.loc[panel_df["n_complaints"] >= 5].copy()

# Join borough demographics
acs = pd.read_csv("data/acs_borough_2022.csv")
panel_df = panel_df.merge(acs, on="borough", how="left")

panel_df.to_parquet("artifacts/panel.parquet", index=False)
jc.save(
    {
        "n_cells": int(len(panel_df)),
        "n_cells_before_min5_filter": int(n_cells_before),
        "n_community_boards": int(panel_df["community_board"].nunique()),
        "n_months": int(panel_df["year_month"].nunique()),
        "start": str(panel_df["year_month"].min()),
        "end": str(panel_df["year_month"].max()),
        "mean_complaints_per_cell": round(float(panel_df["n_complaints"].mean()), 1),
        "median_complaints_per_cell": round(float(panel_df["n_complaints"].median()), 1),
    },
    "artifacts/panel_summary.json",
    caption=f"Community-board × month panel: {len(panel_df):,} cells across {panel_df['year_month'].nunique()} months",
)

# %% tags=["jc.figure", "name=fig1_temporal_overview"]
import jellycell.api as jc
import matplotlib.pyplot as plt
import pandas as pd

_nh = clean.loc[clean["agency"] != "EDC"]
_ym = _nh["created_date"].dt.to_period("M")
monthly = (
    _nh.groupby(_ym)["resolution_hours"]
    .agg(mean_resolution_hours="mean", median_resolution_hours="median", n_complaints="size")
    .reset_index()
)
monthly["year_month_date"] = monthly["created_date"].dt.to_timestamp()

fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
ax1.plot(monthly["year_month_date"], monthly["mean_resolution_hours"], color="#1f77b4", linewidth=1.4)
ax1.set_ylabel("Mean (hrs)")
ax1.set_title("NYC 311 noise-complaint resolution time, 2020–2026 (city-wide, excluding helicopter complaints)")
ax1.grid(alpha=0.3)

ax2.plot(monthly["year_month_date"], monthly["median_resolution_hours"], color="#2ca02c", linewidth=1.4)
ax2.set_ylabel("Median (hrs)")
ax2.grid(alpha=0.3)

ax3.plot(monthly["year_month_date"], monthly["n_complaints"], color="#ff7f0e", linewidth=1.4)
ax3.set_ylabel("Complaints")
ax3.set_xlabel("Month")
ax3.grid(alpha=0.3)
for ax in (ax1, ax2, ax3):
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-01"), alpha=0.15, color="red")
ax1.text(pd.Timestamp("2020-03-15"), ax1.get_ylim()[1] * 0.9, "COVID-19 wave 1", fontsize=8, color="darkred")

fig.tight_layout()
fig.savefig("artifacts/figures/figure-1-temporal.png", dpi=140)
plt.close(fig)

from IPython.display import Image

Image("artifacts/figures/figure-1-temporal.png")
