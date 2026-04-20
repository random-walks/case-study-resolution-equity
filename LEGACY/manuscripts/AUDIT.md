# Audit — resolution-equity showcase

A statistical / methodological audit. The showcase is a port of the
upstream `nyc311/examples/case_studies/resolution_equity` pipeline
into the jellycell shape. This document captures what's strong, what's
still gappy, and what we'd want for a publication-quality version.

---

## What's strong

- **Clean separation of pipeline-demo vs. real-world findings.** The
  REVIEWER_NOTES.md is unusually honest about the synthetic temporal
  extension (1 month of real Socrata data → 24 months via deterministic
  seasonal modulation). Reviewers don't have to dig to find the
  caveat.
- **Multi-threshold Moran's I sensitivity** (notebook 04, 2/3/5 km
  thresholds) — improvement over upstream's hardcoded 3 km.
- **Demographics-matching transparency** — index logging at panel
  load surfaces dropped CDs explicitly.
- **Real ACS demographics vendored** (51 community districts, 2.1 KB).
  The Theil + Oaxaca-Blinder run on real demographic data even though
  the panel itself is synthesized.
- **Per-notebook tearsheets** under `manuscripts/tearsheets/` — five
  of them, regenerable via `jellycell export tearsheet`.

## What's gappy

### Methodological

- **Synthetic temporal extension is a real limitation.** The STL
  decomposition recovers the seasonal cycle the synthesizer put in.
  The PELT changepoint test on the synthetic series doesn't tell us
  anything about real NYC trends. The right fix is to wire up the
  `RESOLUTION_EQUITY_LIVE_FETCH=1` escape hatch and rerun against a
  real 5-year Socrata pull (~500 MB cached, ~30 min on first fetch).
- **PanelOLS spec is minimal.** Only one regressor (`log_complaints`).
  Real publications would add ACS controls (income, demographics) as
  time-invariant covariates (absorbed by entity FE but useful for
  HTE).
- **Theil index on raw counts, not rates.** Population-weighted via
  ACS, but the underlying inequality target is total complaints
  rather than per-capita rates. Per-capita is more interpretable.
- **No formal test for spatial autocorrelation in regression
  residuals.** Moran's I is computed on the outcome; significant I
  there says nothing about the OLS standard errors. Should refit
  with a spatial-lag model (we have `nyc311.stats.spatial_lag_model`
  available — already wired up in the rat showcase, easy to port).
- **Oaxaca-Blinder split is binary by income median.** A more nuanced
  decomposition would split by tercile or quintile and report
  intra-vs-inter-group contributions.

### Tooling

- **No event-study / DiD.** This case study is descriptive — it
  doesn't have a treatment event. If we extended it to evaluate a
  311-related policy (e.g., the 2022 311 service redesign), we'd
  add a DiD layer using the same multi-estimator pattern as the rat
  showcase.
- **Reporting-bias step omitted.** Upstream has `07_reporting_bias.py`
  using `latent_reporting_bias_em`; we omitted because the synthetic
  panel collapses identifiability. With real data, we should bring
  it back.

## What I'd want for a "proper paper" version

### Figures

- **F1 — Per-borough monthly trends.** Multi-line plot, one line per
  borough, of monthly mean complaint resolution time. Visually
  identifies which boroughs lag.
- **F2 — Equity gap factor map.** Choropleth of NYC CDs colored by
  EGF (ratio of district median to citywide median). High EGF =
  slowest resolving = most equity-disadvantaged.
- **F3 — Theil decomposition stacked bar.** Single stacked bar:
  between-borough share + within-borough share = 100%. Standard
  inequality decomposition viz.
- **F4 — Oaxaca-Blinder waterfall.** Total gap → explained
  contribution per covariate → unexplained residual. Reviewers love
  these for decomposition results.

### Tables

- **T1 — Panel summary.** N units / N periods / total complaints
  / mean rate / median resolution time / matched ACS units. Already
  in `panel_summary.json`; needs paper-grade rendering.
- **T2 — PanelOLS coefficients.** Already produced by notebook 03 as
  `panel_ols_coefficients.parquet`; needs polished formatting.
- **T3 — LISA cluster summary.** HH / LL / HL / LH counts by borough.
  Notebook 04 produces the JSON; needs a paper-grade pivot table.
- **T4 — Top-10 slowest + fastest districts.** Already in notebook 05's
  `slowest_resolving_districts.parquet` + `fastest_resolving_districts.parquet`.
  Side-by-side rendering for the manuscript.

### Narrative tighten

- **Abstract** stating: research question → 5-tool methodology
  ensemble → headline finding (Theil decomposition split) → key
  caveat (synthetic temporal extension).
- **Live-fetch demonstration.** A separate notebook (or section)
  re-runs the pipeline against the real multi-year panel via the
  `RESOLUTION_EQUITY_LIVE_FETCH=1` escape hatch. Numbers should
  meaningfully differ from the synthetic-extension version — that's
  itself an interesting illustration of why the temporal source
  matters.

## Status of each component

| Notebook | Component | Status |
|---|---|---|
| 01 | Panel summary + top-10 + ACS preview | OK |
| 02 | STL decomposition + PELT changepoints | OK (synthetic-driven; flagged) |
| 02 | STL anomaly detection (z>2σ) | OK (synthetic-driven; flagged) |
| 03 | Two-way FE PanelOLS, clustered SE | OK; minimal spec |
| 03 | Theil T (between/within decomposition) | OK |
| 03 | Oaxaca-Blinder (low/high income) | OK; binary split |
| 04 | Moran's I sensitivity (2/3/5 km) | OK; improvement over upstream |
| 04 | LISA cluster classification | OK |
| 05 | Equity gap factor + headline JSON | OK |
| 05 | Findings synthesis | OK |
