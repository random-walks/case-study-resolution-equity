# Reviewer notes — resolution-equity

Honest list of limitations a reviewer should be aware of before
treating any number in this showcase as a real-world finding.

## Data

- **Synthetic temporal extension.** The 24-month panel is built from
  one month of real Socrata data (Jan 2024 Noise complaints) by
  date-shifting + applying a seasonal modulation. **The seasonal cycle
  is built-in by construction**, so the STL decomposition recovers
  what the synthesizer put in. Treat the temporal-analysis notebook
  as a *pipeline demonstration*, not a real-world finding. Set
  `RESOLUTION_EQUITY_LIVE_FETCH=1` for a real multi-year Socrata pull
  and re-run.
- **Demographics matching is lossy.** Only 51 of ~60 panel districts
  have ACS data (some share PUMAs). Notebook 03 logs the dropped
  units; the equity decomposition runs on the matched subset only.
- **Resolution times are derived inside the panel builder.** We don't
  audit how `nyc311.temporal.build_complaint_panel` computes
  `median_resolution_days` — short-window samples may overstate
  resolution rates because complaints opened in the last few days
  haven't had time to close.

## Methods

- **Two-way FE regression** with `log_complaints` as the only
  regressor is a minimal specification chosen to demonstrate the
  pipeline. A real analysis would add covariates (weather, fiscal
  year, agency-level FE).
- **Theil index** uses raw complaint counts as the inequality target.
  Population-weighting is done; per-capita complaint *rates* would be
  the more interpretable metric.
- **Oaxaca-Blinder** is a descriptive decomposition, not a causal
  estimator. The "unexplained" share is **not** "discrimination" — it
  could reflect omitted variables, measurement, or model
  misspecification.
- **Moran's I** is sensitive to the distance threshold. We test
  2/3/5 km — the I statistic and p-value can vary materially across
  these. Report the range, not a single point estimate.
- **No reporting-bias correction.** Upstream's latent EM model
  (`07_reporting_bias.py`) is omitted here because the synthetic
  panel collapses identifiability — reporting probabilities estimate
  to ~0.5 uniformly. A real multi-year panel with covariates is the
  prerequisite.

## What this showcase is for

A **best-practices reference** for porting a real `nyc311` pipeline
into the jellycell shape. It demonstrates:

- The `load → step → save → figure → table` cell flow
- Headline numbers as `jc.save(...)` JSON artifacts
- Tabular outputs as `jc.table(...)` parquet artifacts
- Sensitivity analyses (Moran's I @ multiple thresholds) instead of
  single-point estimates
- Honest separation of pipeline demonstration vs. real-world findings
  (this document)

It is **not** a published research finding. For the real analysis,
see [`random-walks/nyc311`](https://github.com/random-walks/nyc311)
upstream.
