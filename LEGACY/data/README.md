# Data dir — showcase-resolution-equity

## Vendored

- **`demographics.csv`** — ACS 2022 5-year estimates for 51 NYC community
  districts (2.1 KB). Real data, vendored verbatim from upstream
  `random-walks/nyc311/examples/case_studies/resolution_equity/data/`.
  Columns: `unit_id`, `population`, `pct_nonwhite`, `log_median_income`,
  `pct_renter`. Required for the equity decomposition (notebook 03).

- **`cache/*.csv`** — one-month real Socrata pull (Jan 2024, Noise
  complaint type, all 5 boroughs, ~1.5 MB total). Fetched via
  `nyc311.pipeline.bulk_fetch` — vendored so the showcase runs offline
  for reviewers without an internet round-trip.

## Synthesized (built on first run)

- **`panel.parquet`** — 24-month district×month balanced panel (Jan 2023
  through Dec 2024). Built by `_helpers.synthesize_panel` from the
  vendored Jan 2024 records by date-shifting + applying a deterministic
  seasonal modulation. Real district structure, synthetic temporal
  signal — runs through every analysis step in notebooks 02–05.

## Live mode (opt-in)

To rebuild against a live multi-year fetch instead of the vendored
sample:

```bash
RESOLUTION_EQUITY_LIVE_FETCH=1 \
  pnpm showcase:run showcase-resolution-equity/notebooks/01_load_and_explore.py
```

This overrides the vendored cache, fetches the full 2020–2024 window
(~500 MB CSV cache, ~30 min on first run), and rebuilds `panel.parquet`
from real data.
