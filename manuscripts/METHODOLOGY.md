# Methodology — resolution-equity

## Research questions

1. **Equity in resolution times.** Do NYC 311 complaint resolution
   times differ systematically across community districts after
   absorbing district-level and temporal heterogeneity?
2. **Inequality decomposition.** How much of the cross-district
   inequality in complaint volume is attributable to between-borough
   vs. within-borough variation?
3. **Demographic gap explanation.** When the equity gap is split into
   high- vs. low-income districts, how much of the resolution-time
   difference is "explained" by observable demographic differences vs.
   "unexplained" structural factors?
4. **Spatial concentration.** Do high-volume districts cluster
   geographically, suggesting corridor-level rather than scattered
   patterns?
5. **Temporal dynamics.** Are there detectable seasonal cycles,
   anomalous months, or structural breaks in the city-wide trend?

## Pipeline

| Step | Method | Notebook |
|---|---|---|
| Load + describe | data/EDA | `01_load_and_explore.py` |
| Seasonal decomposition | STL (Cleveland et al. 1990) | `02_temporal_analysis.py` |
| Anomaly detection | STL residual z-score >2σ | `02_temporal_analysis.py` |
| Changepoint detection | PELT (Killick et al. 2012) | `02_temporal_analysis.py` |
| Equity regression | Two-way FE (district + month), clustered SE | `03_equity_and_inequality.py` |
| Inequality | Theil T (between/within decomposition) | `03_equity_and_inequality.py` |
| Gap decomposition | Oaxaca-Blinder (Oaxaca 1973; Blinder 1973) | `03_equity_and_inequality.py` |
| Spatial autocorrelation | Global Moran's I @ {2,3,5} km | `04_spatial_analysis.py` |
| Local clustering | LISA quadrant typing | `04_spatial_analysis.py` |
| Equity gap factor | Per-district / citywide median | `05_findings_and_synthesis.py` |
| Findings synthesis | JSON aggregation | `05_findings_and_synthesis.py` |

## Identification assumptions

- **Two-way FE regression** assumes log-complaints is exogenous to
  resolution times conditional on district + month FE. The 24-month
  panel is short — temporal FE absorb common trends but cannot
  identify dynamic responses.
- **Theil index** assumes complaint counts are comparable across
  districts after population normalization (we use ACS 2022).
- **Oaxaca-Blinder** is descriptive, not causal — the "explained"
  share quantifies how much demographic differences would account for
  the gap if coefficients were identical, not what the policy
  intervention should be.
- **Moran's I** assumes the chosen distance threshold is informative.
  We test 2/3/5 km thresholds for sensitivity (notebook 04) — upstream
  hardcoded 3 km without justification.

## Data

- **Demographics:** real ACS 2022 5-year estimates, 51 community
  districts, vendored from upstream (`data/demographics.csv`).
- **Complaints:** real Socrata pull for January 2024 (Noise type, all
  5 boroughs) — vendored under `data/cache/`. `_helpers.synthesize_panel`
  date-shifts these records across 24 months with a deterministic
  seasonal modulation to support pipeline-level demonstrations.

The synthetic-extension is **clearly labelled as such** — the live-fetch
escape hatch (`RESOLUTION_EQUITY_LIVE_FETCH=1`) rebuilds against a real
multi-year Socrata pull. See [`data/README.md`](../data/README.md).

## What changed vs. upstream

- **Spatial weights sensitivity** — upstream used a single hardcoded
  3 km threshold. We refit Moran's I across 2/3/5 km and report the
  range, exposing how brittle the result is to the threshold choice.
- **Index assertions** — upstream's panel index coercion is implicit;
  we assert `MultiIndex(unit_id × period)` at load.
- **Demographics drop logging** — upstream silently dropped CDs without
  ACS matches; we log the count of dropped units explicitly.
- **Reporting bias step omitted** — upstream's latent EM model on
  reporting probabilities collapses to ~0.5 (uniform) in our truncated
  sample; we omit it here and document the underdetermination in
  [`REVIEWER_NOTES.md`](REVIEWER_NOTES.md).

## References

- Cleveland, R. B., et al. (1990). STL: A seasonal-trend decomposition
  procedure based on loess. *J. Official Statistics*, 6(1), 3–33.
- Killick, R., et al. (2012). Optimal detection of changepoints with a
  linear computational cost. *JASA*, 107(500), 1590–1598.
- Theil, H. (1967). *Economics and Information Theory*. North-Holland.
- Oaxaca, R. (1973). Male-female wage differentials in urban labor
  markets. *Int. Econ. Review*, 14(3), 693–709.
- Blinder, A. S. (1973). Wage discrimination: Reduced form and
  structural estimates. *J. Human Resources*, 8(4), 436–455.
- Anselin, L. (1995). Local indicators of spatial association — LISA.
  *Geographical Analysis*, 27(2), 93–115.
- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena.
  *Biometrika*, 37(1/2), 17–23.
