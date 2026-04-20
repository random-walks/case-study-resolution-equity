# Data

This showcase fetches NYC 311 noise-complaint records directly from the
Socrata Open Data API (`erm2-nwe9`) at notebook-01 runtime and caches
them under `data/cache/` (git-ignored).

## Why a direct Socrata call

`nyc311` v1.0 ships `bulk_fetch` / `cached_fetch` helpers, but its
Socrata `$select` fragment only exposes `created_date` (not
`closed_date`). Resolution-time equity requires `closed_date` too, so
notebook 01 issues a narrow-scope SoQL query that pulls:

```
unique_key, created_date, closed_date, complaint_type,
descriptor, borough, community_board, latitude, longitude
```

for `complaint_type LIKE 'Noise%'` between 2020-01-01 and 2024-12-31,
aggregated server-side to monthly community-board totals so the
first-run payload is ~5 MB rather than ~5 GB. Cached as
`data/cache/noise_cb_month_2020_2024.parquet` with a sidecar
`.meta.json`.

When `nyc311` exposes `closed_date` upstream (filed as a gap note in
`AUDIT.md`), this showcase will migrate to the adapter-based path the
rest of the modernization plan assumes.

## Offline-reproducible rerun

```bash
# from the showcase directory
rm data/cache/*.parquet
pnpm showcase:run showcase-resolution-equity notebooks/01_load_and_explore.py
```

First run: ~60-120 s depending on Socrata latency. Subsequent runs:
cache hits, <5 s.

## Demographic covariates

ACS tract-level demographics would be the ideal joined covariate per
the modernization plan. Because (a) the nyc311 v1.0 record schema
carries `community_board` (not census tract) as the finest committed
geography and (b) the tract↔community-district crosswalk adds
load-time + reproducibility friction we decided to defer, this version
of the showcase operates at the **community-district × month** level.
Demographic context enters via borough-level ACS aggregates bundled in
`data/acs_borough_2022.csv` (hand-assembled from the ACS 5-year
summary file). See `AUDIT.md` §2 for the full limitation.
