# Data

This study fetches NYC 311 noise-complaint records from the Socrata
Open Data API's 311 Service Requests dataset (`erm2-nwe9`) via
`nyc311.pipeline.bulk_fetch` and analyses the full population. Both
stages cache under `data/cache/` (git-ignored): the per-borough CSVs
under `data/cache/bulk/`, the parsed records at
`data/cache/noise_2020_2026.parquet`, and the cleaned record-level table
at `data/cache/clean_records.parquet`.

## bulk_fetch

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

`bulk_fetch` downloads the full population (4,945,716 complaints,
about 1.5 GB) split per borough into five CSVs cached under
`data/cache/bulk/`. Notebook 01 parses them into
`data/cache/noise_2020_2026.parquet` with a sidecar `.meta.json`; the
analysis uses every record. (An earlier version kept only complaints
filed on day 1 of each month; `AUDIT.md` §3 explains why that was
dropped.)

## Offline-reproducible rerun

```bash
# from the repo root
rm -rf data/cache/   # clears the bulk CSVs and both parquet caches
uv run jellycell run notebooks/01_load_and_explore.py
```

First run: about 30-60 minutes; `bulk_fetch` pulls the full 4.9 M-row
population over Socrata, rate-limit dependent (see root `README.md`).
Subsequent runs read the cache; notebook 01 takes about 15 s.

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

## Data terms

NYC 311 data are published by the City of New York on NYC Open Data
under its [Terms of Use](https://www.nyc.gov/home/terms-of-use.page).
American Community Survey estimates are U.S. Census Bureau products in
the public domain.
