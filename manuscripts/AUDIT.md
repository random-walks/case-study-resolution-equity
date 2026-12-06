# AUDIT — resolution-equity

Self-critique of the resolution-equity case study: what it claims, what
it does not, and the implementation choices behind it. Revised
2026-12 after an external review (see §10 for what changed and why).
Readers who want the paper should go to `MANUSCRIPT.md`.

## 1. What this study does and does not claim

**It claims**, for all NYC 311 noise complaints filed 2020-01-01 to
2026-06-30:

- The typical complaint closes within about an hour and a half in every
  borough (borough medians 0.68-1.27 hours; at least 87.8% closed within
  24 hours).
- Borough *means* differ mainly because of helicopter complaints, which
  EDC closes after weeks and which are concentrated in Manhattan and
  Queens. Without them, borough means are 8.0-13.0 hours.
- Among NYPD-handled complaints, the Bronx has the longest tail,
  almost all in community board 12 and largely in five months.
- Pooled board-level mean resolution time is spatially clustered
  (Moran's *I* ≈ 0.5 under k-NN weights).

**It does not claim**:

- Any association between resolution time and borough demographics.
  With five boroughs, none is detectable (§4).
- Causal identification of anything.
- That `closed_date` measures when a problem was addressed. It records
  administrative closure, and its meaning differs by agency.

## 2. Hour-grain resolution latency (nyc311 1.0.4)

[`nyc311` 1.0.4](https://github.com/random-walks/nyc311/releases/tag/v1.0.4)
fixed a `bulk_fetch` CSV-cache defect that dropped `closed_date` and
truncated timestamps to whole days. The study pins `nyc311 >= 1.0.4`
and computes latency at hour grain. The April 2026 version, built
before the fix, reported resolution time in whole days; its numbers are
superseded.

## 3. Sample: full population, not day 1 of each month

Until 2026-12 the study used only complaints filed on the first day of
each month (161,862 usable records), described as "representative" and
"statistically indistinguishable" from the full month. That had never
been checked. Notebook 01's `day1_check` cell now checks it
(`artifacts/day1_vs_full.json`):

- Borough medians agree closely.
- The monthly mean series correlates only 0.65 with the full-population
  series.
- The day-1 sample puts the seasonal peak in December (December mean
  100.5 h vs 54.2 h in the full population); 1 January is also unusual
  (81.5% closed within 24 h vs 91.9% overall).

Because `bulk_fetch` downloads the full population anyway, the study
now uses all of it (4,863,365 usable complaints). The record-level
cache (`data/cache/clean_records.parquet`) is gitignored because it is
too large to commit; only aggregates are committed.

## 4. Borough covariates and pseudo-replication

The ACS covariates are borough-level, so they take five values. The
earlier version regressed ~4,600 cell means on them with HC1 SEs and
reported *t*(4557) = −6.48 for poverty, then a three-covariate model
(four parameters on five points) whose sign flips it read as
"collinearity". Both treated five data points as thousands. The study
now reports Spearman correlations across the five boroughs with exact
permutation *p*-values, plus the cell-level slope with SEs clustered by
borough (*t*(4) = −1.01, *p* = .369) to show how much of the earlier
precision was illusory. Five clusters is still too few for reliable
cluster-robust inference; the clustered result is illustrative only.

## 5. Helicopter complaints

`Noise - Helicopter` complaints route to EDC (checked against the
Socrata `agency` field) and close after a median of 34-105 days,
depending on borough. They are 2% of complaints but most of the total
resolution hours in Manhattan, Queens, Brooklyn and Staten Island. The
panel, the Theil and spatial analyses, and the STL series exclude them;
Tables 2-3 of the manuscript report them. Excluding them is a judgment
call, and it is the main driver of the borough means.

## 6. Engine / adapter inventory

| Engine | Family | Status | Notes |
|---|---|---|---|
| `factor_factory.engines.stl` | STL | used | `statsmodels` STL called directly on the city-monthly series |
| `factor_factory.engines.changepoint` | PELT | used | ruptures under the hood |
| `factor_factory.engines.inequality` | Theil | *partially* | `TheilEngine`'s canonical path wants a count-outcome Panel; the same formula is reproduced inline |
| `factor_factory.engines.panel_reg` | TWFE | *not used* | Expects a count outcome built from raw records; our outcome is a pre-aggregated float |
| `factor_factory.engines.spatial` | Moran's I / LISA | *not used* | Needs a per-record Panel with lat/lon; hand-rolled k-NN version substituted |
| `nyc311.pipeline.bulk_fetch` | — | used | 1.0.4+ |
| `nyc_geo_toolkit.centroids_from_boundaries` | geometry | used | representative-point mode |
| `statsmodels.formula.api.ols` | OLS | used | cell-level comparison slope only (§4) |

A `factor-factory` Panel adapter that accepts pre-aggregated outcomes
would remove most of this friction.

## 7. Spatial weights

The earlier version used binary distance bands of 1, 2 and 5 km between
board representative points. At 1 km no board had a neighbour; at 2 km
the average was 0.44, so most boards were isolates and the "no
clustering" result was close to mechanical. The study now uses
row-standardized k-nearest-neighbour weights (k = 4, 6, 8; LISA at
k = 6). A few records carry a board code from another borough (Marble
Hill in Bronx CB 8; Rikers Island in Queens CB 1); boards are now pooled
by code and assigned their majority borough, which removed two
duplicate points that shared a centroid with their parent board.

## 8. Reproducibility

- `uv run jellycell run --force notebooks/<nb>.py` for 01-05 in order
  re-runs cleanly from the cached bulk CSVs (about 30 s in total). A
  cold run first downloads about 1.5 GB of CSVs (30-60 minutes).
- Cells pass data through the artifacts directory and the gitignored
  record cache, not kernel state. A plain `jellycell run` with some
  cells cached can fail with `NameError`; use `--force` after changing
  an upstream cell.
- `uv run jellycell export tearsheet notebooks/<nb>.py` refreshes the
  committed tearsheets.
- `manuscripts/FINDINGS.md` reads package versions from the installed
  environment.

## 9. Next steps

1. **Board- or tract-level demographics.** Join ACS at community-district
   or tract level so the equity question can be asked with more than
   five data points.
2. **Bronx CB 12.** Find out why NYPD noise complaints there stayed open
   longer in five months in 2021, 2022 and 2025 (precinct closing
   practice, a backlog, a data artefact).
3. **Board-level DEP share.** Test whether the Manhattan high-high
   cluster is explained by DEP composition.
4. **Closure semantics.** Use `resolution_description` to separate
   "responded, no violation" from "responded, action taken" and from
   administrative closures.

## 10. Revision history

- **2026-04.** First version, on day-grain data (superseded; §2).
- **2026-07.** Rebuilt on hour-grain data (nyc311 1.0.4), window
  extended to 2026-06, real board centroids.
- **2026-12.** External review. Changes: full population instead of the
  day-1 sample (§3); borough-covariate regressions replaced by N = 5
  association plus clustered comparison (§4); helicopter complaints
  identified and handled separately (§5); Oaxaca-Blinder on month
  dummies (which only restated the raw gap) replaced by a Kitagawa
  decomposition by agency and descriptor; Theil decomposed into
  borough, board and month components and also computed on pooled
  board means; k-NN spatial weights (§7). Headline changed from "the
  Bronx resolves noise complaints about 65 hours faster than Manhattan;
  91% of inequality is within borough; no spatial clustering" to "the
  typical complaint closes within about an hour everywhere; the gap in
  means is helicopter complaints; within NYPD the Bronx has the longest
  tail; board means are spatially clustered."
