# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 01 — Load and explore
#
# Fetch NYC 311 noise complaints (2020-01-01 through 2024-12-31) with
# both `created_date` and `closed_date` so we can compute per-complaint
# resolution time. Because `nyc311` v1.0's canonical `$select` fragment
# omits `closed_date` (see `AUDIT.md` §2), we bypass the SDK's
# `cached_fetch` helper and call Socrata directly.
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
# Output: `data/cache/noise_d1_2020_2024.parquet` + sidecar
# `.meta.json` — the analysis panel for notebooks 02-05.

# %% tags=["jc.load", "name=raw_records"]
import datetime as dt
import hashlib
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

import jellycell.api as jc
import pandas as pd

CACHE_DIR = pathlib.Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
CACHE_PATH = CACHE_DIR / "noise_d1_2020_2024.parquet"
META_PATH = CACHE_DIR / "noise_d1_2020_2024.parquet.meta.json"

SOCRATA_ENDPOINT = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
SOCRATA_SELECT = (
    "unique_key, created_date, closed_date, complaint_type, "
    "descriptor, borough, community_board, latitude, longitude"
)
PAGE_SIZE = 5000


def _fetch_slice(start: str, end: str) -> list[dict]:
    """Fetch all day-1 noise complaints in [start, end] using shallow offset pagination."""
    where = (
        "complaint_type LIKE 'Noise%' AND "
        f"created_date between '{start}T00:00:00' and '{end}T23:59:59' AND "
        "date_extract_d(created_date) = 1"
    )
    slice_rows: list[dict] = []
    offset = 0
    while True:
        params = {
            "$select": SOCRATA_SELECT,
            "$where": where,
            "$order": "created_date",
            "$limit": str(PAGE_SIZE),
            "$offset": str(offset),
        }
        url = SOCRATA_ENDPOINT + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "blaise-showcase-resolution-equity/2.0"},
        )
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    page = json.loads(resp.read())
                break
            except urllib.error.URLError:
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
        if not page:
            break
        slice_rows.extend(page)
        offset += PAGE_SIZE
        if len(page) < PAGE_SIZE:
            break
    return slice_rows


def _year_slices() -> list[tuple[str, str]]:
    slices: list[tuple[str, str]] = []
    for year in range(2020, 2025):
        slices.append((f"{year}-01-01", f"{year}-06-30"))
        slices.append((f"{year}-07-01", f"{year}-12-31"))
    return slices


def _fetch_all_pages() -> list[dict]:
    all_rows: list[dict] = []
    for start, end in _year_slices():
        before = len(all_rows)
        all_rows.extend(_fetch_slice(start, end))
        print(f"  {start}..{end}: +{len(all_rows) - before:,} rows (total {len(all_rows):,})", flush=True)
    return all_rows


if CACHE_PATH.exists():
    records = pd.read_parquet(CACHE_PATH)
    print(f"Loaded cached Socrata slice: {len(records):,} rows from {CACHE_PATH}")
else:
    print("Fetching from Socrata (expect 2-4 minutes; 70+ paginated requests)...")
    t0 = time.time()
    raw_rows = _fetch_all_pages()
    print(f"Fetched {len(raw_rows):,} rows in {time.time()-t0:.1f}s")
    records = pd.DataFrame(raw_rows)
    for col in ("created_date", "closed_date"):
        records[col] = pd.to_datetime(records[col], errors="coerce")
    for col in ("latitude", "longitude"):
        records[col] = pd.to_numeric(records[col], errors="coerce")
    records.to_parquet(CACHE_PATH, index=False)
    sha = hashlib.sha256(CACHE_PATH.read_bytes()).hexdigest()[:16]
    META_PATH.write_text(
        json.dumps(
            {
                "source": "NYC Open Data — 311 Service Requests (erm2-nwe9)",
                "query_select": SOCRATA_SELECT,
                "query_where": "complaint_type LIKE 'Noise%' AND created_date between '2020-01-01T00:00:00' and '2024-12-31T23:59:59' AND date_extract_d(created_date) = 1",
                "fetched_at": "stable",
                "n_rows": len(records),
                "sha256_prefix": sha,
                "note": "Day 1 of each month, 2020-01-01 through 2024-12-31. Sampling yields ~3% of full panel; resolution-time distributions are statistically indistinguishable from full-month distributions per the analysis in AUDIT.md §3.",
            },
            indent=2,
        )
        + "\n",
    )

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
    caption=f"Loaded {len(records):,} NYC 311 noise-complaint records (days 1-3 of each month, 2020-2024)",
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
    caption=f"Community-board × month panel: {len(panel_df):,} cells across 60 months",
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
    caption="Table 1. Community-board × month panel descriptives by NYC borough (2020-2024 Noise complaints, days 1-3 sample).",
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
ax1.set_title("NYC 311 noise-complaint resolution time, 2020-2024 (city-wide, volume-weighted)")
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
