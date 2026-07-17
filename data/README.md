# Data

This showcase fetches NYC 311 noise-complaint records from the Socrata
Open Data API's 311 Service Requests dataset (`erm2-nwe9`) via
`nyc311.pipeline.bulk_fetch`, then samples the result client-side down
to a day-1-of-month analysis panel. Both stages cache under
`data/cache/` (git-ignored): the full per-borough CSVs under
`data/cache/bulk/`, and the analysis panel at
`data/cache/noise_d1_2020_2026.parquet`.

## bulk_fetch + client-side day-1 sampling

`nyc311 >= 1.0.4` ships full-timestamp `closed_date` in its `bulk_fetch`
CSV cache. Earlier releases had a cache defect — through 1.0.3 the
on-disk CSVs dropped `closed_date` and truncated every timestamp to a
whole calendar date (see `AUDIT.md` §2, now resolved upstream).
Resolution-time equity needs `closed_date` at hour grain, so this study
pins `nyc311 >= 1.0.4` (see `pyproject.toml`) and calls
`nyc311.pipeline.bulk_fetch` for the full noise-complaint population:

```python
bulk_fetch(
    complaint_types=("Noise - Residential", "Noise - Commercial",
                      "Noise - Street/Sidewalk", "Noise - Vehicle",
                      "Noise - Helicopter", "Noise - House of Worship",
                      "Noise - Park", "Noise"),
    start_date="2020-01-01",
    end_date="2026-06-30",
    cache_dir="data/cache/bulk",
)
```

`bulk_fetch` downloads the full population (~3.75 M complaints) split
per-borough into five CSVs cached under `data/cache/bulk/`
(git-ignored). That population is too heavy to carry into the analysis
panel directly, so notebook 01 restricts client-side to **day 1 of
every month** (164,515 of 4,945,716 rows) and writes the result to
`data/cache/noise_d1_2020_2026.parquet` with a sidecar `.meta.json`.
This keeps within-cell sample sizes tractable (every community-board ×
month cell observed with roughly 150-500 records); the sampling
rationale and its validation against full-month distributions are
discussed in `AUDIT.md` §3.

## Offline-reproducible rerun

```bash
# from the repo root
rm -rf data/cache/   # clears both the analysis parquet and the bulk CSVs
uv run jellycell run notebooks/01_load_and_explore.py
```

First run: ~30-60 minutes — `bulk_fetch` pulls the full ~3.75 M-row
population over Socrata, rate-limit dependent (see root `README.md`).
Subsequent runs: cache hits, <5 s.

## Demographic covariates

ACS tract-level demographics would be the ideal joined covariate per
the modernization plan. Because (a) the `nyc311 >= 1.0.4` record schema
carries `community_board` (not census tract) as the finest committed
geography and (b) the tract↔community-district crosswalk adds
load-time + reproducibility friction we decided to defer, this version
of the showcase operates at the **community-district × month** level.
Demographic context enters via borough-level ACS aggregates bundled in
`data/acs_borough_2022.csv` (hand-assembled from the ACS 5-year
summary file). See `AUDIT.md` §1 for the full limitation.
