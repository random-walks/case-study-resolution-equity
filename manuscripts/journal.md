# showcase-resolution-equity — analysis journal

Append-only run log written by `jellycell run`. Each section below is
one invocation: timestamp, notebook, cell-change summary, and any new
or updated artifacts. Safe to hand-edit for commentary — the next
`jellycell run` only appends at the bottom.

Disable via `[journal] enabled = false` in `jellycell.toml`.

## 2026-04-20T16:39:45+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 97150ms

**Artifacts:**
- `artifacts/raw_records_summary.json` (197 B) — Loaded 121,717 NYC 311 noise-complaint records (days 1-3 of each month, 2020-2024)
- `artifacts/clean_records.parquet` (4.6 MB)
- `artifacts/clean_records_summary.json` (183 B) — Resolved-complaint subsample with derived resolution_hours; bounded (0, 365d]
- `artifacts/panel.parquet` (78.0 KB)
- `artifacts/panel_summary.json` (141 B) — Community-board × month panel: 3,496 cells across 60 months
- `artifacts/borough_descriptive.parquet` (6.9 KB) — Table 1. Community-board × month panel descriptives by NYC borough (2020-2024 Noise complaints, days 1-3 sample).
- `artifacts/figures/figure-1-temporal.png` (119.6 KB)

## 2026-04-20T16:40:34+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** error · 3 ran · 0 cached · 1 errored · 4220ms

**Artifacts:**
- `artifacts/city_monthly.parquet` (6.1 KB)
- `artifacts/city_monthly_summary.json` (157 B) — City-wide monthly series of mean resolution hours (volume-weighted) and complaint counts
- `artifacts/stl_decomp.parquet` (6.0 KB)
- `artifacts/stl_summary.json` (263 B) — STL(period=12, robust) of city-wide monthly mean resolution hours
- `artifacts/changepoints.json` (342 B) — PELT change-points on resolution-hours and complaint-volume series

**Errors:**
- `02_temporal_analysis:4 (stl_components_table)` — KeyError: 'results'

## 2026-04-20T16:41:10+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 2 ran · 3 cached · 0 errored · 1268ms

**Artifacts:**
- `artifacts/stl_components_table.parquet` (2.4 KB) — Table 2. STL decomposition + PELT change-points, city-wide 2020-2024.
- `artifacts/figures/figure-2-stl.png` (132.3 KB)

## 2026-04-20T16:41:19+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 7 ran · 0 cached · 0 errored · 1847ms

**Artifacts:**
- `artifacts/panel_eq.parquet` (114.0 KB)
- `artifacts/panel_eq_summary.json` (114 B) — Panel with z-standardized covariates for equity regressions
- `artifacts/twfe_results.json` (1.7 KB) — Four-model OLS/TWFE equity regressions; HC1 in M1-M3, cluster-on-board in M4.
- `artifacts/theil.json` (477 B) — Theil T decomposition: between- vs within-borough inequality in resolution hours
- `artifacts/oaxaca_blinder.json` (590 B) — Oaxaca-Blinder decomposition (Manhattan vs Bronx) on seasonality-controlled gap
- `artifacts/equity_coefficients.parquet` (5.9 KB) — Table 3. Equity regressions: standardized β per +1 SD of borough demographic exposure on monthly community-board mean resolution hours.
- `artifacts/theil_table.parquet` (2.4 KB) — Table 4. Theil T decomposition and Oaxaca-Blinder gap between highest- and lowest-income boroughs.
- `artifacts/figures/figure-3-borough-trajectories.png` (142.5 KB)

## 2026-04-20T16:41:33+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 6 ran · 0 cached · 0 errored · 1264ms

**Artifacts:**
- `artifacts/pooled_cb.parquet` (5.2 KB)
- `artifacts/pooled_summary.json` (96 B) — Community-board pooled resolution hours (weighted over months)
- `artifacts/centroids_summary.json` (209 B) — Synthetic-but-deterministic CB centroids for Moran's I sensitivity analysis
- `artifacts/pooled_cb_geo.parquet` (7.5 KB)
- `artifacts/morans_i_sweep.json` (448 B) — Moran's I sensitivity across three distance bands (999 permutation reps)
- `artifacts/lisa.parquet` (9.7 KB)
- `artifacts/lisa_summary.json` (181 B) — Local Indicators of Spatial Association (LISA) at 2 km band; labels HH/LL/HL/LH/ns
- `artifacts/spatial_sweep_table.parquet` (4.4 KB) — Table 5. Moran's I sensitivity to distance-band weights (1 km, 2 km, 5 km); 999-permutation p-values.
- `artifacts/figures/figure-4-lisa.png` (55.6 KB)

## 2026-04-20T16:42:06+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 3 ran · 0 cached · 0 errored · 1095ms

**Artifacts:**
- `artifacts/headline_findings.json` (1.7 KB) — Headline numbers for manuscripts/FINDINGS.md + MANUSCRIPT.md
- `artifacts/headline_table.parquet` (2.5 KB) — Headline indicators — resolution-equity showcase

## 2026-04-20T16:47:23+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 0 ran · 3 cached · 0 errored · 756ms

## 2026-04-20T23:49:04+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 0 ran · 5 cached · 0 errored · 702ms

## 2026-04-20T23:49:05+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 0 ran · 5 cached · 0 errored · 697ms

## 2026-04-20T23:49:06+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 0 ran · 7 cached · 0 errored · 700ms

## 2026-04-20T23:49:07+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 0 ran · 6 cached · 0 errored · 700ms

## 2026-04-20T23:49:08+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 0 ran · 3 cached · 0 errored · 698ms

## 2026-04-20T23:54:49+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 0 ran · 5 cached · 0 errored · 704ms

## 2026-04-20T23:54:50+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 0 ran · 5 cached · 0 errored · 701ms

## 2026-04-20T23:54:51+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 0 ran · 7 cached · 0 errored · 702ms

## 2026-04-20T23:54:53+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 3 ran · 3 cached · 0 errored · 1292ms

**Artifacts:**
- `artifacts/centroids_summary.json` (229 B) — Real CB representative-point centroids via nyc-geo-toolkit 0.4.0
- `artifacts/pooled_cb_geo.parquet` (3.8 KB)
- `artifacts/morans_i_sweep.json` (410 B) — Moran's I sensitivity across three distance bands (999 permutation reps)
- `artifacts/lisa.parquet` (5.0 KB)
- `artifacts/lisa_summary.json` (97 B) — Local Indicators of Spatial Association (LISA) at 2 km band; labels HH/LL/HL/LH/ns

## 2026-04-20T23:54:54+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 0 ran · 3 cached · 0 errored · 708ms

## 2026-04-20T23:56:49+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 3 ran · 2 cached · 0 errored · 1629ms

**Artifacts:**
- `artifacts/raw_records_summary.json` (197 B) — Loaded 121,717 NYC 311 noise-complaint records (days 1-3 of each month, 2020-2024)
- `artifacts/clean_records.parquet` (4.6 MB)
- `artifacts/clean_records_summary.json` (183 B) — Resolved-complaint subsample with derived resolution_hours; bounded (0, 365d]
- `artifacts/panel.parquet` (78.0 KB)
- `artifacts/panel_summary.json` (141 B) — Community-board × month panel: 3,496 cells across 60 months

## 2026-04-20T23:56:50+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 0 ran · 5 cached · 0 errored · 701ms

## 2026-04-20T23:56:51+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 0 ran · 7 cached · 0 errored · 705ms

## 2026-04-20T23:56:53+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 3 ran · 3 cached · 0 errored · 1156ms

**Artifacts:**
- `artifacts/centroids_summary.json` (288 B) — Real CB representative-point centroids via nyc-geo-toolkit 0.4.0
- `artifacts/pooled_cb_geo.parquet` (7.1 KB)
- `artifacts/morans_i_sweep.json` (437 B) — Moran's I sensitivity across three distance bands (999 permutation reps)
- `artifacts/lisa.parquet` (9.0 KB)
- `artifacts/lisa_summary.json` (114 B) — Local Indicators of Spatial Association (LISA) at 2 km band; labels HH/LL/HL/LH/ns

## 2026-04-20T23:56:54+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 0 ran · 3 cached · 0 errored · 755ms

## 2026-04-27T14:57:43+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 0 ran · 6 cached · 0 errored · 884ms

## 2026-07-15T20:19:36+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** error · 0 ran · 0 cached · 1 errored · 1801891ms

**Errors:**
- `01_load_and_explore:1 (raw_records)` — Timeout: cell exceeded 1800s wall-clock (elapsed=1800.0s iopub_msgs=[execute_input=1, status=1, stream=31] kernel_alive=yes busy_after=0.0s idle_wait=55.1s)

## 2026-07-15T20:57:24+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** error · 0 ran · 0 cached · 1 errored · 8659ms

**Errors:**
- `01_load_and_explore:1 (raw_records)` — KeyError: 'community_board'

## 2026-07-15T20:58:25+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** error · 0 ran · 0 cached · 1 errored · 2486ms

**Errors:**
- `01_load_and_explore:1 (raw_records)` — KeyError: 'community_board'

## 2026-07-15T21:00:02+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** error · 2 ran · 0 cached · 1 errored · 1289ms

**Artifacts:**
- `artifacts/raw_records_summary.json` (190 B) — Loaded 164,515 NYC 311 noise-complaint records (day 1 of each month, 2020–2026)
- `artifacts/clean_records.parquet` (5.9 KB)
- `artifacts/clean_records_summary.json` (171 B) — Resolved-complaint subsample with derived resolution_hours; bounded (0, 365d]

**Errors:**
- `01_load_and_explore:3 (panel_df)` — ZeroDivisionError: division by zero

## 2026-07-15T22:15:03+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 13066ms

**Artifacts:**
- `artifacts/raw_records_summary.json` (197 B) — Loaded 164,515 NYC 311 noise-complaint records (day 1 of each month, 2020–2026)
- `artifacts/clean_records.parquet` (6.0 MB)
- `artifacts/clean_records_summary.json` (183 B) — Resolved-complaint subsample with derived resolution_hours; bounded (0, 365d]
- `artifacts/panel.parquet` (97.9 KB)
- `artifacts/panel_summary.json` (141 B) — Community-board × month panel: 4,559 cells across 78 months
- `artifacts/borough_descriptive.parquet` (6.9 KB) — Table 1. Community-board × month panel descriptives by NYC borough (2020–2026 Noise complaints, day-1 sample).
- `artifacts/figures/figure-1-temporal.png` (114.7 KB)

## 2026-07-15T22:15:11+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 7896ms

**Artifacts:**
- `artifacts/city_monthly.parquet` (6.9 KB)
- `artifacts/city_monthly_summary.json` (157 B) — City-wide monthly series of mean resolution hours (volume-weighted) and complaint counts
- `artifacts/stl_decomp.parquet` (6.9 KB)
- `artifacts/stl_summary.json` (262 B) — STL(period=12, robust) of city-wide monthly mean resolution hours
- `artifacts/changepoints.json` (342 B) — PELT change-points on resolution-hours and complaint-volume series
- `artifacts/stl_components_table.parquet` (2.4 KB) — Table 2. STL decomposition + PELT change-points, city-wide 2020–2026.
- `artifacts/figures/figure-2-stl.png` (130.2 KB)

## 2026-07-15T22:15:16+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 7 ran · 0 cached · 0 errored · 4957ms

**Artifacts:**
- `artifacts/panel_eq.parquet` (143.9 KB)
- `artifacts/panel_eq_summary.json` (114 B) — Panel with z-standardized covariates for equity regressions
- `artifacts/twfe_results.json` (1.7 KB) — Four-model OLS/TWFE equity regressions; HC1 in M1-M3, cluster-on-board in M4.
- `artifacts/theil.json` (478 B) — Theil T decomposition: between- vs within-borough inequality in resolution hours
- `artifacts/oaxaca_blinder.json` (592 B) — Oaxaca-Blinder decomposition (Manhattan vs Bronx) on seasonality-controlled gap
- `artifacts/equity_coefficients.parquet` (5.9 KB) — Table 3. Equity regressions: standardized β per +1 SD of borough demographic exposure on monthly community-board mean resolution hours.
- `artifacts/theil_table.parquet` (2.4 KB) — Table 4. Theil T decomposition and Oaxaca-Blinder gap between highest- and lowest-income boroughs.
- `artifacts/figures/figure-3-borough-trajectories.png` (112.9 KB)

## 2026-07-15T22:15:19+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 6 ran · 0 cached · 0 errored · 1971ms

**Artifacts:**
- `artifacts/pooled_cb.parquet` (5.3 KB)
- `artifacts/pooled_summary.json` (97 B) — Community-board pooled resolution hours (weighted over months)
- `artifacts/centroids_summary.json` (229 B) — Real CB representative-point centroids via nyc-geo-toolkit 0.4.0
- `artifacts/pooled_cb_geo.parquet` (3.8 KB)
- `artifacts/morans_i_sweep.json` (410 B) — Moran's I sensitivity across three distance bands (999 permutation reps)
- `artifacts/lisa.parquet` (5.0 KB)
- `artifacts/lisa_summary.json` (97 B) — Local Indicators of Spatial Association (LISA) at 2 km band; labels HH/LL/HL/LH/ns
- `artifacts/spatial_sweep_table.parquet` (4.0 KB) — Table 5. Moran's I sensitivity to distance-band weights (1 km, 2 km, 5 km); 999-permutation p-values.
- `artifacts/figures/figure-4-lisa.png` (31.3 KB)

## 2026-07-15T22:15:20+00:00 — `notebooks/05_findings.py`

> **Status:** error · 1 ran · 0 cached · 1 errored · 878ms

**Artifacts:**
- `artifacts/headline_findings.json` (1.7 KB) — Headline numbers for manuscripts/FINDINGS.md + MANUSCRIPT.md

**Errors:**
- `05_findings:2 (emit_findings)` — ValueError: cannot convert float NaN to integer

## 2026-07-15T22:20:52+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 6 ran · 0 cached · 0 errored · 1549ms

**Artifacts:**
- `artifacts/pooled_cb.parquet` (5.3 KB)
- `artifacts/pooled_summary.json` (97 B) — Community-board pooled resolution hours (weighted over months)
- `artifacts/centroids_summary.json` (289 B) — Real CB representative-point centroids via nyc-geo-toolkit 0.4.0
- `artifacts/pooled_cb_geo.parquet` (7.1 KB)
- `artifacts/morans_i_sweep.json` (439 B) — Moran's I sensitivity across three distance bands (999 permutation reps)
- `artifacts/lisa.parquet` (9.0 KB)
- `artifacts/lisa_summary.json` (114 B) — Local Indicators of Spatial Association (LISA) at 2 km band; labels HH/LL/HL/LH/ns
- `artifacts/spatial_sweep_table.parquet` (4.4 KB) — Table 5. Moran's I sensitivity to distance-band weights (1 km, 2 km, 5 km); 999-permutation p-values.
- `artifacts/figures/figure-4-lisa.png` (56.5 KB)

## 2026-07-15T22:20:53+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 3 ran · 0 cached · 0 errored · 1044ms

**Artifacts:**
- `artifacts/headline_findings.json` (1.7 KB) — Headline numbers for manuscripts/FINDINGS.md + MANUSCRIPT.md
- `artifacts/headline_table.parquet` (2.5 KB) — Headline indicators — resolution-equity showcase

## 2026-07-15T22:23:16+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 6 ran · 0 cached · 0 errored · 1388ms

**Artifacts:**
- `artifacts/pooled_cb.parquet` (5.3 KB)
- `artifacts/pooled_summary.json` (97 B) — Community-board pooled resolution hours (weighted over months)
- `artifacts/centroids_summary.json` (289 B) — Real CB representative-point centroids via nyc-geo-toolkit 0.4.0
- `artifacts/pooled_cb_geo.parquet` (7.1 KB)
- `artifacts/morans_i_sweep.json` (439 B) — Moran's I sensitivity across three distance bands (999 permutation reps)
- `artifacts/lisa.parquet` (9.0 KB)
- `artifacts/lisa_summary.json` (114 B) — Local Indicators of Spatial Association (LISA) at 2 km band; labels HH/LL/HL/LH/ns
- `artifacts/spatial_sweep_table.parquet` (4.4 KB) — Table 5. Moran's I sensitivity to distance-band weights (1 km, 2 km, 5 km); 999-permutation p-values.
- `artifacts/figures/figure-4-lisa.png` (56.5 KB)

## 2026-07-15T22:23:18+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 3 ran · 0 cached · 0 errored · 1041ms

**Artifacts:**
- `artifacts/headline_findings.json` (1.7 KB) — Headline numbers for manuscripts/FINDINGS.md + MANUSCRIPT.md
- `artifacts/headline_table.parquet` (2.5 KB) — Headline indicators — resolution-equity showcase

## 2026-07-15T22:48:24+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 3061ms

**Artifacts:**
- `artifacts/city_monthly.parquet` (6.9 KB)
- `artifacts/city_monthly_summary.json` (157 B) — City-wide monthly series of mean resolution hours (volume-weighted) and complaint counts
- `artifacts/stl_decomp.parquet` (6.9 KB)
- `artifacts/stl_summary.json` (262 B) — STL(period=12, robust) of city-wide monthly mean resolution hours
- `artifacts/changepoints.json` (346 B) — PELT change-points on resolution-hours and complaint-volume series
- `artifacts/stl_components_table.parquet` (2.4 KB) — Table 2. STL decomposition + PELT change-points, city-wide 2020–2026.
- `artifacts/figures/figure-2-stl.png` (130.2 KB)

## 2026-07-17T14:24:33+00:00 — `notebooks/01_load_and_explore.py`

> **Status:** ok · 5 ran · 0 cached · 0 errored · 13117ms

**Artifacts:**
- `artifacts/raw_records_summary.json` (197 B) — Loaded 164,515 NYC 311 noise-complaint records (day 1 of each month, 2020–2026)
- `artifacts/clean_records.parquet` (6.0 MB)
- `artifacts/clean_records_summary.json` (183 B) — Resolved-complaint subsample with derived resolution_hours; bounded (0, 365d]
- `artifacts/panel.parquet` (97.9 KB)
- `artifacts/panel_summary.json` (141 B) — Community-board × month panel: 4,559 cells across 78 months
- `artifacts/borough_descriptive.parquet` (6.9 KB) — Table 1. Community-board × month panel descriptives by NYC borough (2020–2026 Noise complaints, day-1 sample).
- `artifacts/figures/figure-1-temporal.png` (114.7 KB)

## 2026-07-17T14:24:35+00:00 — `notebooks/02_temporal_analysis.py`

> **Status:** ok · 0 ran · 5 cached · 0 errored · 705ms

## 2026-07-17T14:24:50+00:00 — `notebooks/03_equity_and_inequality.py`

> **Status:** ok · 7 ran · 0 cached · 0 errored · 14479ms

**Artifacts:**
- `artifacts/panel_eq.parquet` (143.9 KB)
- `artifacts/panel_eq_summary.json` (114 B) — Panel with z-standardized covariates for equity regressions
- `artifacts/twfe_results.json` (1.7 KB) — Four-model OLS/TWFE equity regressions; HC1 in M1-M3, cluster-on-board in M4.
- `artifacts/theil.json` (478 B) — Theil T decomposition: between- vs within-borough inequality in resolution hours
- `artifacts/oaxaca_blinder.json` (592 B) — Oaxaca-Blinder decomposition (Manhattan vs Bronx) on seasonality-controlled gap
- `artifacts/equity_coefficients.parquet` (5.9 KB) — Table 3. Equity regressions: standardized β per +1 SD of borough demographic exposure on monthly community-board mean resolution hours.
- `artifacts/theil_table.parquet` (2.4 KB) — Table 4. Theil T decomposition and Oaxaca-Blinder gap between highest- and lowest-income boroughs.
- `artifacts/figures/figure-3-borough-trajectories.png` (112.9 KB)

## 2026-07-17T14:24:52+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 1 ran · 5 cached · 0 errored · 1014ms

**Artifacts:**
- `artifacts/spatial_sweep_table.parquet` (4.4 KB) — Table 5. Moran's I sensitivity to distance-band weights (1 km, 2 km, 5 km); 999-permutation p-values.

## 2026-07-17T14:24:53+00:00 — `notebooks/05_findings.py`

> **Status:** ok · 1 ran · 2 cached · 0 errored · 836ms

## 2026-07-17T14:27:50+00:00 — `notebooks/04_spatial_analysis.py`

> **Status:** ok · 0 ran · 6 cached · 0 errored · 709ms
