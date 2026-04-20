# showcase-resolution-equity — analysis journal

Append-only run log written by `jellycell run`. Each section below is
one invocation: timestamp, notebook, cell-change summary, and any new
or updated artifacts. Safe to hand-edit for commentary — the next
`jellycell run` only appends at the bottom.

Disable via `[journal] enabled = false` in `jellycell.toml`.

## 2026-04-19T07:47:30+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 2063ms

**Artifacts:**
- `artifacts/panel_summary.json` (299 B) — Panel summary statistics
- `artifacts/top_10_districts.parquet` (2.4 KB) — Top 10 districts by total complaint volume (24 months)
- `artifacts/demographics_preview.parquet` (4.3 KB) — ACS 2022 demographics — first 10 districts

## 2026-04-19T07:47:45+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** error · 5 ran · 0 cached · 1 errored · 14352ms

**Artifacts:**
- `artifacts/stl_summary.json` (165 B) — City-wide STL decomposition summary
- `artifacts/stl_decomposition.png` (79.1 KB)
- `artifacts/anomalies.json` (115 B) — STL anomaly detection — 0 flagged at |z|>2σ

**Errors:**
- `02_temporal_analysis:6 (changepoints)` — TypeError: detect_changepoints() got an unexpected keyword argument 'model'

## 2026-04-19T07:47:47+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 1948ms

**Artifacts:**
- `artifacts/panel_ols_coefficients.parquet` (3.6 KB) — Two-way FE: median_resolution_days ~ log_complaints (clustered SE)
- `artifacts/panel_ols_summary.json` (153 B) — Two-way FE regression summary
- `artifacts/theil_summary.json` (138 B) — Theil T inequality decomposition
- `artifacts/oaxaca_blinder.json` (258 B) — Oaxaca-Blinder: low-income vs high-income districts

## 2026-04-19T07:47:49+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** error · 2 ran · 0 cached · 1 errored · 1054ms

**Errors:**
- `04_spatial_analysis:3 (morans_i_sensitivity)` — ImportError: cannot import name 'centroids_from_boundaries' from 'nyc311.geographies' (/Users/blaise/Code/blaise-website/packages/python-showcase/.venv/lib/python3.12/site-packages/nyc311/geographies/__init__.py)

## 2026-04-19T07:47:50+00:00 — `notebooks/05_findings_and_synthesis.py`

> **Status:** error · 0 ran · 1 cached · 1 errored · 848ms

**Errors:**
- `05_findings_and_synthesis:2 (panel)` — NameError: name 'load_or_build_panel' is not defined

## 2026-04-19T07:49:01+00:00 — `notebooks/05_findings_and_synthesis.py`

> **Status:** error · 0 ran · 1 cached · 1 errored · 857ms

**Errors:**
- `05_findings_and_synthesis:2 (panel)` — NameError: name 'load_or_build_panel' is not defined

## 2026-04-19T07:51:43+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 4 ran · 0 cached · 0 errored · 1462ms

**Artifacts:**
- `artifacts/panel_summary.json` (299 B) — Panel summary statistics
- `artifacts/top_10_districts.parquet` (2.4 KB) — Top 10 districts by total complaint volume (24 months)
- `artifacts/demographics_preview.parquet` (4.3 KB) — ACS 2022 demographics — first 10 districts

## 2026-04-19T07:51:47+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 2776ms

**Artifacts:**
- `artifacts/stl_summary.json` (165 B) — City-wide STL decomposition summary
- `artifacts/stl_decomposition.png` (79.1 KB)
- `artifacts/anomalies.json` (115 B) — STL anomaly detection — 0 flagged at |z|>2σ
- `artifacts/changepoints.json` (157 B) — PELT changepoint detection

## 2026-04-19T07:51:49+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 4 ran · 0 cached · 0 errored · 1699ms

**Artifacts:**
- `artifacts/panel_ols_coefficients.parquet` (3.6 KB) — Two-way FE: median_resolution_days ~ log_complaints (clustered SE)
- `artifacts/panel_ols_summary.json` (153 B) — Two-way FE regression summary
- `artifacts/theil_summary.json` (138 B) — Theil T inequality decomposition
- `artifacts/oaxaca_blinder.json` (258 B) — Oaxaca-Blinder: low-income vs high-income districts

## 2026-04-19T07:51:51+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** error · 1 ran · 0 cached · 1 errored · 1155ms

**Errors:**
- `04_spatial_analysis:2 (centroids)` — TypeError: 'BoundaryCollection' object is not iterable

## 2026-04-19T07:51:52+00:00 — `notebooks/05_findings_and_synthesis.py`

> **Status:** ok · 3 ran · 0 cached · 0 errored · 1093ms

**Artifacts:**
- `artifacts/equity_gap_summary.json` (168 B) — Equity Gap Factor headline numbers
- `artifacts/fastest_resolving_districts.parquet` (2.3 KB) — Top 10 fastest-resolving districts (EGF < 1.0 = faster than citywide median)
- `artifacts/slowest_resolving_districts.parquet` (2.3 KB) — Top 10 slowest-resolving districts (EGF > 1.0 = slower than citywide median)
- `artifacts/headline_findings.json` (506 B) — Headline findings — full pipeline summary

## 2026-04-19T07:53:02+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** error · 1 ran · 1 cached · 1 errored · 9979ms

**Artifacts:**
- `artifacts/centroid_summary.json` (42 B) — Centroid extraction summary

**Errors:**
- `04_spatial_analysis:3 (morans_i_sensitivity)` — AttributeError: 'MoranResult' object has no attribute 'n_units'

## 2026-04-19T07:53:20+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** error · 1 ran · 2 cached · 1 errored · 1853ms

**Artifacts:**
- `artifacts/morans_i_sensitivity.parquet` (3.9 KB) — Moran's I sensitivity to distance-weight threshold

**Errors:**
- `04_spatial_analysis:4 (lisa_clusters)` — AttributeError: 'LISAResult' object has no attribute 'quadrants'

## 2026-04-19T07:53:36+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** error · 0 ran · 3 cached · 1 errored · 1729ms

**Errors:**
- `04_spatial_analysis:4 (lisa_clusters)` — AttributeError: 'tuple' object has no attribute 'get'

## 2026-04-19T07:53:56+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 1 ran · 3 cached · 0 errored · 1675ms

**Artifacts:**
- `artifacts/lisa_cluster_counts.json` (59 B) — LISA cluster classification — significant at p<.05
