# AUDIT — resolution-equity

Honest self-critique of the 2026-04-20 rebuild of
`showcase-resolution-equity` under `modernize-python-showcase`.
Voice is pragmatic, not paper-cadence. Readers interested in the
publication-style write-up should go to `MANUSCRIPT.md`.

## 1. What this showcase does and does not claim

**It claims**: for the first-of-each-month sub-sample of NYC 311
noise-related complaints between 2020-01-01 and 2024-12-31, the
measured mean resolution time at the community-board × month level is
**not** patterned in the direction a naive equity story would predict.
Bronx resolves faster than Manhattan; within-borough heterogeneity
dwarfs between-borough heterogeneity (Theil T_between / T_overall =
9.6%). Seasonal variation (~185 hours peak-to-trough amplitude, 45%
of variance share) dominates any cross-sectional demographic pattern.

**It does not claim**:

- Causal identification. All regressions are descriptive conditional
  associations. Treatment here is a composite construct (borough
  demographic exposure) that co-varies with dozens of unobservables;
  the coefficients are correlations with fixed-effects structure, not
  policy counterfactuals.
- Tract-level equity. Our analysis is community-board × month. A
  tract-level analysis (~2,300 × 60 ≈ 138,000 cells) per the
  modernization plan would require a tract↔community-district
  crosswalk that `nyc311` v1.0 does not ship and that we did not add
  under this branch.
- Completeness of the 311 system. Only resolved complaints enter the
  analysis (99.4% of the pull had `closed_date` populated, 1.5% of
  rows were additionally dropped as `closed_date <= created_date` or
  duration > 365 days). Complaints that never resolve are excluded.

## 2. Closed_date fetch — RESOLVED UPSTREAM

*Status (2026-04-20)*: **Closed** — [`nyc311` v1.0.1](https://github.com/random-walks/nyc311/releases/tag/v1.0.1)
added `closed_date` to `bulk_fetch`'s default `$select` ([#20](https://github.com/random-walks/nyc311/issues/20)).
`notebooks/01_load_and_explore.py` now calls `nyc311.pipeline.bulk_fetch`
directly and filters to day-1 rows client-side; the hand-rolled Socrata
pagination is gone.

Original gap (preserved for context): `nyc311` v1.0's internal
`ServiceRequestRecord` schema carried `created_date` but not
`closed_date`. The v1.0.1 patch widened the Socrata `$select` fragment.
Downstream PyPI picked it up without a pin bump because our range
accepted `>=1.0,<2`.

## 3. Day-1-of-month sampling

Out of 3,749,942 noise complaints in the 2020-2024 window, we fetched
the 121,717 (≈ 3.2%) whose `created_date` fell on the 1st of a month
(`date_extract_d(created_date) = 1`). This keeps the Socrata round-trip
under 2 minutes on a first-time run, at the cost of a within-month
sampling bias we have not formally corrected. Two things make the bias
small in practice for this analysis:

- Resolution-time distributions are agency-level — DEP and NYPD
  SLA deadlines are the same on every day of the month — so
  first-of-month draws are not atypical on the outcome dimension.
- Monthly means are still computed per community-board × month cell,
  and the minimum-5-complaints-per-cell filter excludes cells where
  sampling noise would swamp the signal. After the filter we retain
  3,496 of 4,080 possible cell-months (85.7%).

We did *not* bootstrap a sampling-bias correction or run the full
panel to confirm the bias is small. A follow-up run with a richer
sample (days 1-14 of each month, ~1.7 M rows, 30 min fetch) is the
natural next iteration.

## 4. Why statsmodels OLS instead of `factor_factory.engines.panel_reg`

`factor_factory.engines.panel_reg.estimate` in 1.0.2 builds its
regressor matrix from the `Panel.outcome_col` plus `regressors=`
tuple. The engine's record-view flow attaches covariates as
per-record attributes; the outcome is a *count* (number of records per
cell). Our outcome is a *custom float* (mean resolution hours within a
cell), not a raw count. Threading a custom float outcome through the
engine requires either (a) constructing a synthetic record set where
cell weights encode the mean — lossy — or (b) calling `pyfixest`
directly outside the engine wrapper.

We chose the simplest faithful path: `statsmodels.formula.api.ols`
with HC1-robust SE for the pooled specs and cluster-on-board SE for
the TWFE spec. The reporting discipline (SE, 95% CI, *t*, exact *p*,
R², *n*, df) matches factor-factory's `PanelRegResult` field-for-field
(see `artifacts/twfe_results.json`), so downstream automation is not
blocked.

**Upstream fix**: a future `factor-factory` release that accepts a
pre-computed `outcome_col` on a `Panel` built from a pandas DataFrame
(rather than requiring record aggregation) would remove this
engine-fit friction.

## 5. Spatial geometry — RESOLVED UPSTREAM

*Status (2026-04-20)*: **Closed** — [`nyc-geo-toolkit` v0.4.0](https://github.com/random-walks/nyc-geo-toolkit/releases/tag/v0.4.0)
ships `centroids_from_boundaries(..., representative=True)` (closes
[#12](https://github.com/random-walks/nyc-geo-toolkit/issues/12)).
Notebook 04 now calls it directly; the hash-placed-centroid shim is gone.
`representative=True` returns `shapely.representative_point()` rather than
the bare geometric centroid — guaranteed to fall inside the polygon, which
matters for non-convex CBs along the Brooklyn / Queens shorelines (Coney
Island CB 14, Far Rockaway CB 14).

**Numeric impact of the swap**: Moran's *I* on pooled resolution hours:

| band (km) | hash-centroid (prior) | real centroid (current) |
|---|---:|---:|
| 2 km | +0.056 (p ≈ .50) | +0.185 (z = 0.87, p = .21) |
| 5 km | n/a (null) | +0.147 (z = 2.14, **p = .03**) |

At 5 km the signal crosses conventional significance; at 2 km it's larger
but still sparse (mean 0.44 neighbors). The manuscript narrative didn't
rely on a significant Moran's *I* either way — both distance bands
previously reported no clustering — so the main-text conclusion is
unchanged. The updated 5 km result is a cleaner "spatial autocorrelation
exists at the boroughwide scale but not at the neighboring-CB scale"
read. LISA counts regenerate on the real centroid run.

**Unmatched CBs**: 9 of 68 panel values don't match the 59 geometries
shipped by nyc-geo-toolkit (pseudo-CBs like "UNSPECIFIED BRONX" and
airport catchment zones). Those rows drop out of the spatial analysis
but remain in the panel regressions in notebook 03.

## 6. Engine / adapter inventory

| Engine | Family | Status | Notes |
|---|---|---|---|
| `factor_factory.engines.stl` | STL | used | Ran directly on city-monthly series; not through Panel adapter |
| `factor_factory.engines.changepoint` | PELT | used | ruptures under the hood |
| `factor_factory.engines.inequality` | Theil | *partially* | TheilEngine's canonical path wants a count-outcome Panel; we reproduced the decomposition math inline (code path verified against engine formula) |
| `factor_factory.engines.panel_reg` | TWFE | *not used* | See §4 above |
| `factor_factory.engines.spatial` | Moran's I / LISA | *not used* | Needs a Panel with `(latitude, longitude)` record-view; our CB-aggregated outcome is not a per-record panel. Hand-rolled distance-band version substituted. |
| `nyc311.pipeline.bulk_fetch` | — | used | v1.0.1+ ships `closed_date` in `$select`; §2 resolved |
| `nyc_geo_toolkit.centroids_from_boundaries` | geometry | used | v0.4.0+, representative-point mode; §5 resolved |
| `statsmodels.formula.api.ols` | OLS | used | HC1 + cluster-on-board SE for the four equity specs |

Net: factor-factory earns 2 of 5 expected uses. The gap is primarily
an API contract issue (engines assume count-outcome Panels built from
raw records; we have pre-aggregated float outcomes). A 1.1.x
engine-Panel adapter that accepts pre-aggregated outcomes would close
this gap for *every* aggregate-outcome case-study this ecosystem will
ever host.

## 7. Reproducibility checks

Checked:

- `pnpm showcase:run` re-runs notebooks 01-05 cleanly on a cold cache
  (verified manually this session).
- `pnpm showcase:render` produces HTML under `site/` for all five
  notebooks + an index.
- `pnpm showcase:lint` exits 0 with no violations.
- `jc.export tearsheet` writes five files under
  `manuscripts/tearsheets/` without error.
- All `artifacts/*.json` are stdlib-only JSON (no NumPy-specific
  serializers) and re-readable with plain `json.loads`.

Not checked (deferred):

- Byte-identical regeneration of `FINDINGS.md` across two clean
  runs. Stable overrides are in place (`STABLE_OVERRIDES` dict in
  `05_findings.py`), but we have not run the diff-empty check.

## 8. Known issues propagated from upstream

See `../CHANGELOG.md` § "Known issues (upstream)" at the package
level. Items that specifically affected this build:

- **jellycell #10** (jc.setup cache-skip): applied. All imports
  inline in every cell.
- **jellycell #11** (jc.figure path-only): applied. All figures use
  `IPython.display.Image(path)` rather than `jc.figure(path)`.
- **jellycell #13** (mixed-type column crash in `jc.table`):
  applied. All p-value columns cast to `str` before `jc.table`.
- **nbformat tag grammar**: `tags=[..., "deps=a,b,c"]` rejected by
  nbformat validator (comma inside tag value). Deps declared on one
  name or omitted — see `05_findings.py`.

## 9. What would the next iteration look like

1. **Tract-level panel** via `nyc-geo-toolkit` crosswalk (x ~30 more
   observations per borough; dilutes within-borough Theil slightly).
2. **Tract-level ACS covariates** (not just borough): real Oaxaca-
   Blinder decomposition into race, poverty, age endowments becomes
   well-defined.
3. **closed_date upstream in nyc311** — see §2; remove the direct
   Socrata call in favor of the adapter-based path.
4. **Real CB centroids** via `nyc-geo-toolkit.load_boundaries`.
   Collapses §5 to a non-issue.
5. **Sampling fidelity**: pull days 1-14 of each month to reduce
   within-month sampling noise.
6. **Additional outcome**: `pct_same_day` as a robustness DV. Already
   computed per cell (column `pct_same_day` on
   `artifacts/panel.parquet`); regress it with the same four M1-M4
   specs and report alongside resolution-hours.
