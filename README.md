# showcase-resolution-equity

Five-year equity audit of NYC 311 noise-complaint resolution times
(2020-01-01 → 2024-12-31). Uses `factor-factory` for STL + changepoint
+ inequality decomposition, `statsmodels` for the panel regressions,
and a hand-rolled distance-band Moran's *I* / LISA for spatial
sensitivity analysis.

## Run it

```bash
# from repo root
pnpm showcase:run showcase-resolution-equity notebooks/01_load_and_explore.py
pnpm showcase:run showcase-resolution-equity notebooks/02_temporal_analysis.py
pnpm showcase:run showcase-resolution-equity notebooks/03_equity_and_inequality.py
pnpm showcase:run showcase-resolution-equity notebooks/04_spatial_analysis.py
pnpm showcase:run showcase-resolution-equity notebooks/05_findings.py

pnpm showcase:render showcase-resolution-equity
pnpm showcase:lint   showcase-resolution-equity
pnpm showcase:view   showcase-resolution-equity   # http://127.0.0.1:5180
```

First run: ~95 seconds of Socrata fetch on notebook 01, plus <5 s
each for notebooks 02-05. Subsequent runs: all cached, <1 s total.

## Headline finding

Across the 2020-2024 panel (**68 community boards × 60 months = 3,496
cell-months, 119,873 resolved complaints**) the Bronx resolves its
noise complaints **58 hours faster** on average than Manhattan — the
opposite of the naive expectation that lower-income boroughs suffer
slower service. Theil decomposition confirms the story: 90.4% of
community-board resolution-time inequality is **within** borough;
only 9.6% is **between** boroughs. Poverty still predicts
resolution time significantly (M1: β = −11.85 hrs per +1 SD, *p*
< .001), but its sign flips once age-structure and racial-composition
covariates enter (M2: β = +38.45, *p* = .009) — multicollinearity
between borough-level demographics is the dominant signal.

See [`manuscripts/MANUSCRIPT.md`](manuscripts/MANUSCRIPT.md) for the
full write-up, [`manuscripts/FINDINGS.md`](manuscripts/FINDINGS.md)
for the auto-regenerated headline table, and
[`manuscripts/AUDIT.md`](manuscripts/AUDIT.md) for the honest
limitations and engine-fit decisions.

## Notebook map

| File | Purpose |
|---|---|
| `notebooks/01_load_and_explore.py` | Direct Socrata fetch (SoQL); community-board × month panel; descriptives (Table 1, Figure 1) |
| `notebooks/02_temporal_analysis.py` | STL decomposition + PELT change-points (Table 2, Figure 2) |
| `notebooks/03_equity_and_inequality.py` | 4-model panel regression + Theil + Oaxaca-Blinder (Tables 3-4, Figure 3) |
| `notebooks/04_spatial_analysis.py` | Moran's *I* at 1/2/5 km bands + LISA classification (Table 5, Figure 4) |
| `notebooks/05_findings.py` | Synthesis → `manuscripts/FINDINGS.md` with stable overrides |

## File tour

```
showcase-resolution-equity/
├── jellycell.toml                   # project config (port 5180)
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
