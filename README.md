# case-study-resolution-equity

Equity audit of NYC 311 noise-complaint **hour-grain** resolution times
(2020-01 → 2026-06). Fetches records with `nyc311.pipeline.bulk_fetch`
(requires `nyc311 >= 1.0.4`, the release whose cache preserves
full-timestamp `closed_date`); uses `factor-factory` for STL +
changepoint + inequality decomposition, `statsmodels` for the
comparison regression, and a hand-rolled k-nearest-neighbour Moran's
*I* / LISA for the spatial analysis.

> Standalone repo since 2026-07 — extracted with full history from
> `blaise-website` `packages/python-showcase/`. The published post at
> <https://blaiseoss.com/posts/resolution-equity> is generated from
> `manuscripts/MANUSCRIPT.md` by the blaise-dev-workspace sync
> (`scripts/sync-case-study.sh resolution`); never edit the MDX directly.

## Run it

```bash
uv sync
for nb in notebooks/[0-9]*.py; do
  uv run jellycell run --force "$nb"
  uv run jellycell export tearsheet "$nb"   # refreshes manuscripts/tearsheets/
done
uv run jellycell lint
```

First run: the notebook-01 `bulk_fetch` cell downloads the full
noise-complaint population (about 4.9 M rows, 1.5 GB of CSVs) into
`data/cache/bulk/`, roughly 30-60 minutes depending on Socrata rate
limits (`jellycell.toml` sets the run timeout to 5400 s). After that,
all five notebooks run in about 30 seconds from the cache. Use `--force`
after changing an upstream cell: cells pass data through files, so a
partly cached run can fail.

## Headline finding

Across 4.86 million resolved noise complaints (2020-01 to 2026-06), the
typical complaint closes within about an hour and a half in every
borough (medians 0.68-1.27 hours; at least 87.8% closed within 24
hours). Borough means differ a lot (Bronx 13.0 hours, Manhattan 82.0),
but that gap is almost entirely helicopter complaints, which EDC closes
after weeks and which Manhattan and Queens file in volume. Without them,
borough means are 8.0-13.0 hours. Among NYPD-handled complaints (91% of
the total) the Bronx has the longest tail (4.3% open more than a day vs
at most 0.3% elsewhere), almost all in community board 12 and largely in
five months. With only five boroughs of demographic data, no association
between borough poverty and resolution time can be detected. Pooled
board means are spatially clustered (Moran's *I* = 0.51, k = 6).

See [`manuscripts/MANUSCRIPT.md`](manuscripts/MANUSCRIPT.md) for the
write-up, [`manuscripts/FINDINGS.md`](manuscripts/FINDINGS.md) for the
auto-generated numbers, and [`manuscripts/AUDIT.md`](manuscripts/AUDIT.md)
for limitations, implementation choices and revision history.

This study also serves as a worked example of the blaise-oss toolchain:
`factor-factory` engines (STL, PELT, Theil) and `jellycell` notebooks
taking a raw NYC Open Data pull to a regenerable findings sheet.

## Notebook map

| File | Purpose |
|---|---|
| `notebooks/01_load_and_explore.py` | `nyc311.pipeline.bulk_fetch` (full population); cleaning and agency routing; day-1 representativeness check; borough distributions (Table 2); board × month panel; Figure 1 |
| `notebooks/02_temporal_analysis.py` | STL decomposition + PELT change-points (Table 7, Figure 2) |
| `notebooks/03_equity_and_inequality.py` | Borough association (N = 5), nested Theil, Kitagawa agency-mix decomposition (Tables 3-5, Figure 3) |
| `notebooks/04_spatial_analysis.py` | Moran's *I* with k-NN weights (k = 4, 6, 8) + LISA (Table 6, Figure 4) |
| `notebooks/05_findings.py` | Synthesis → `manuscripts/FINDINGS.md` with stable overrides |

## File tour

```
case-study-resolution-equity/
├── jellycell.toml                   # project config (port 5182)
├── notebooks/*.py                   # five jupytext notebooks
├── data/
│   ├── README.md                    # Socrata fetch contract
│   ├── acs_borough_2022.csv         # borough-level ACS covariates
│   ├── acs_borough_2022.csv.meta.json
│   └── cache/                       # gitignored Socrata CSVs + record-level parquet
├── artifacts/
│   ├── *.json                       # engine results (committed)
│   ├── *.parquet                    # panels, tables
│   └── figures/*.png                # 4 figures
├── manuscripts/
│   ├── MANUSCRIPT.md                # APA paper, hand-authored
│   ├── FINDINGS.md                  # auto-generated, stable
│   ├── AUDIT.md                     # limitations + revision history
│   └── tearsheets/*.md              # `jellycell export tearsheet`
└── site/                            # rendered HTML (regenerable)
```
