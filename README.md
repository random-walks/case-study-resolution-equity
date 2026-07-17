# case-study-resolution-equity

Equity audit of NYC 311 noise-complaint **hour-grain** resolution times
(2020-01 → 2026-06). Fetches records with `nyc311.pipeline.bulk_fetch`
(requires `nyc311 >= 1.0.4`, the release whose cache preserves
full-timestamp `closed_date`); uses `factor-factory` for STL +
changepoint + inequality decomposition, `statsmodels` for the panel
regressions, and a hand-rolled distance-band Moran's *I* / LISA for
spatial sensitivity analysis.

> Standalone repo since 2026-07 — extracted with full history from
> `blaise-website` `packages/python-showcase/`. The published post at
> <https://blaiseoss.com/posts/resolution-equity> is generated from
> `manuscripts/MANUSCRIPT.md` by the blaise-dev-workspace sync
> (`scripts/sync-case-study.sh resolution`); never edit the MDX directly.

## Run it

```bash
uv sync
for nb in notebooks/[0-9]*.py; do uv run jellycell run "$nb"; done
uv run jellycell render
uv run jellycell lint
```

First run: the notebook-01 `bulk_fetch` cell downloads the full
~3.75 M-row noise-complaint population into `data/cache/bulk/` —
roughly 30-60 minutes depending on Socrata rate limits (pass
`bulk_fetch`'s `app_token` argument for a faster fetch; `jellycell.toml`
sets the run timeout to 5400 s to accommodate it) — then notebooks
02-05 run in single-digit seconds each (notebook 02: ~8 s). Subsequent
runs: everything hits the cached parquet and completes in a few
seconds total.

## Headline finding

Across the 2020-01 → 2026-06 panel (**69 community boards over 78
months — 4,559 non-empty cell-months (unbalanced panel), 161,862
usable resolved complaints**) the Bronx
resolves its noise complaints roughly **65 hours faster** on average
than Manhattan (8.63 vs 73.24 hours) — the opposite of the naive
expectation that lower-income boroughs suffer slower service. Theil
decomposition confirms the story: 91.3% of community-board
resolution-time inequality is **within** borough; only 8.7% is
**between** boroughs. Poverty still predicts resolution time
significantly (M1: β = −12.65 hrs per +1 SD, *p* < .001), but its sign
flips once age-structure and racial-composition covariates enter
(M2: β = +49.38, *p* = .004) — multicollinearity between borough-level
demographics is the dominant signal. There is no statistically
significant spatial clustering and no COVID structural break.

See [`manuscripts/MANUSCRIPT.md`](manuscripts/MANUSCRIPT.md) for the
full write-up, [`manuscripts/FINDINGS.md`](manuscripts/FINDINGS.md)
for the auto-regenerated headline table, and
[`manuscripts/AUDIT.md`](manuscripts/AUDIT.md) for the honest
limitations and engine-fit decisions.

## Notebook map

| File | Purpose |
|---|---|
| `notebooks/01_load_and_explore.py` | `nyc311.pipeline.bulk_fetch` (day-1-of-month sample); community-board × month panel; descriptives (Table 2, Figure 1) |
| `notebooks/02_temporal_analysis.py` | STL decomposition + PELT change-points (Table 3, Figure 2) |
| `notebooks/03_equity_and_inequality.py` | 4-model panel regression + Theil + Oaxaca-Blinder (Tables 4-5, Figure 3) |
| `notebooks/04_spatial_analysis.py` | Moran's *I* at 1/2/5 km bands + LISA classification (Table 6, Figure 4) |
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
│   └── cache/                       # gitignored Socrata parquet
├── artifacts/
│   ├── *.json                       # engine results (committed)
│   ├── *.parquet                    # panels, tables
│   └── figures/*.png                # 4 figures
├── manuscripts/
│   ├── MANUSCRIPT.md                # APA paper, hand-authored
│   ├── FINDINGS.md                  # auto-generated, stable
│   ├── AUDIT.md                     # honest self-critique
│   └── tearsheets/*.md              # `jellycell export tearsheet`
└── site/                            # rendered HTML (regenerable)
```
