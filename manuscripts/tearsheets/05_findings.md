# 05 — Findings synthesis

> **Tearsheet** for [`notebooks/05_findings.py`](../../notebooks/05_findings.py) · [HTML report](../../site/05_findings.html) · last run `2026-12-06T05:13:02+00:00`

Gathers the headline numbers from 01-04 and writes the committed
`manuscripts/FINDINGS.md` with stable template overrides so
regenerations are byte-identical (see
`.claude/skills/committed-tearsheets.md`). Package versions are read
from the installed environment, not hard-coded.

**Headline numbers for manuscripts/FINDINGS.md + MANUSCRIPT.md**

| field | value |
| --- | --- |
| `pipeline.n_records_fetched` | `4945716` |
| `pipeline.complaints_per_year` | `760879` |
| `pipeline.pct_with_closed_date` | `99.22` |
| `pipeline.n_usable_records` | `4863365` |
| `pipeline.median_resolution_hours` | `0.87` |
| `pipeline.mean_resolution_hours` | `44.01` |
| `pipeline.p90_resolution_hours` | `14.76` |
| `pipeline.pct_within_24h` | `91.89` |
| `pipeline.pct_of_total_hours_from_over_24h` | `95.9` |
| `pipeline.pct_helicopter` | `1.98` |
| `pipeline.panel_dim_cells` | `5407` |
| `pipeline.panel_dim_community_boards` | `75` |
| `pipeline.panel_dim_months` | `78` |
| `pipeline.day1_monthly_corr` | `0.648` |
| `borough.all.BRONX.n_complaints` | `1.427e+06` |
| `borough.all.BRONX.median_hours` | `1.27` |
| `borough.all.BRONX.p75_hours` | `4.08` |
| `borough.all.BRONX.p90_hours` | `12.11` |
| `borough.all.BRONX.pct_within_24h` | `94.2` |
| `borough.all.BRONX.pct_over_7d` | `1.59` |
| `borough.all.BRONX.mean_hours` | `13` |
| `borough.all.BRONX.pct_dep` | `2.1` |
| `borough.all.BRONX.pct_helicopter` | `0.05` |
| `borough.all.BRONX.median_household_income` | `4.684e+04` |
| `borough.all.BRONX.pct_poverty` | `26.4` |
| `borough.all.BROOKLYN.n_complaints` | `1.199e+06` |
| `borough.all.BROOKLYN.median_hours` | `0.77` |
| `borough.all.BROOKLYN.p75_hours` | `1.94` |
| `borough.all.BROOKLYN.p90_hours` | `8.03` |
| `borough.all.BROOKLYN.pct_within_24h` | `92.7` |
| `borough.all.BROOKLYN.pct_over_7d` | `2.81` |
| `borough.all.BROOKLYN.mean_hours` | `31.51` |
| `borough.all.BROOKLYN.pct_dep` | `8.1` |
| `borough.all.BROOKLYN.pct_helicopter` | `1.13` |
| `borough.all.BROOKLYN.median_household_income` | `7.469e+04` |
| `borough.all.BROOKLYN.pct_poverty` | `18.4` |
| `borough.all.MANHATTAN.n_complaints` | `1.212e+06` |
| `borough.all.MANHATTAN.median_hours` | `0.68` |
| `borough.all.MANHATTAN.p75_hours` | `2.1` |
| `borough.all.MANHATTAN.p90_hours` | `52.62` |
| `borough.all.MANHATTAN.pct_within_24h` | `87.8` |
| `borough.all.MANHATTAN.pct_over_7d` | `6.29` |
| `borough.all.MANHATTAN.mean_hours` | `82` |
| `borough.all.MANHATTAN.pct_dep` | `10.5` |
| `borough.all.MANHATTAN.pct_helicopter` | `4.67` |
| `borough.all.MANHATTAN.median_household_income` | `9.988e+04` |
| `borough.all.MANHATTAN.pct_poverty` | `15.7` |
| `borough.all.QUEENS.n_complaints` | `9.204e+05` |
| `borough.all.QUEENS.median_hours` | `0.95` |
| `borough.all.QUEENS.p75_hours` | `2.66` |
| `borough.all.QUEENS.p90_hours` | `10.46` |
| `borough.all.QUEENS.pct_within_24h` | `92.6` |
| `borough.all.QUEENS.pct_over_7d` | `3.53` |
| `borough.all.QUEENS.mean_hours` | `59.33` |
| `borough.all.QUEENS.pct_dep` | `7.1` |
| `borough.all.QUEENS.pct_helicopter` | `2.69` |
| `borough.all.QUEENS.median_household_income` | `7.977e+04` |
| `borough.all.QUEENS.pct_poverty` | `12.7` |
| `borough.all.STATEN ISLAND.n_complaints` | `1.048e+05` |
| `borough.all.STATEN ISLAND.median_hours` | `0.73` |
| `borough.all.STATEN ISLAND.p75_hours` | `1.71` |
| `borough.all.STATEN ISLAND.p90_hours` | `12.2` |
| `borough.all.STATEN ISLAND.pct_within_24h` | `91.4` |
| `borough.all.STATEN ISLAND.pct_over_7d` | `2.75` |
| `borough.all.STATEN ISLAND.mean_hours` | `35.28` |
| `borough.all.STATEN ISLAND.pct_dep` | `10.6` |
| `borough.all.STATEN ISLAND.pct_helicopter` | `0.78` |
| `borough.all.STATEN ISLAND.median_household_income` | `9.045e+04` |
| `borough.all.STATEN ISLAND.pct_poverty` | `11.2` |
| `borough.excl_helicopter.BRONX.n_complaints` | `1.426e+06` |
| `borough.excl_helicopter.BRONX.median_hours` | `1.27` |
| `borough.excl_helicopter.BRONX.p75_hours` | `4.07` |
| `borough.excl_helicopter.BRONX.p90_hours` | `12.04` |
| `borough.excl_helicopter.BRONX.pct_within_24h` | `94.3` |
| `borough.excl_helicopter.BRONX.pct_over_7d` | `1.54` |
| `borough.excl_helicopter.BRONX.mean_hours` | `12.21` |
| `borough.excl_helicopter.BRONX.pct_dep` | `2.1` |
| `borough.excl_helicopter.BRONX.pct_helicopter` | `0` |
| `borough.excl_helicopter.BRONX.median_household_income` | `4.684e+04` |
| `borough.excl_helicopter.BRONX.pct_poverty` | `26.4` |
| `borough.excl_helicopter.BROOKLYN.n_complaints` | `1.186e+06` |
| `borough.excl_helicopter.BROOKLYN.median_hours` | `0.75` |
| `borough.excl_helicopter.BROOKLYN.p75_hours` | `1.86` |
| `borough.excl_helicopter.BROOKLYN.p90_hours` | `6.42` |
| `borough.excl_helicopter.BROOKLYN.pct_within_24h` | `93.7` |
| `borough.excl_helicopter.BROOKLYN.pct_over_7d` | `1.75` |
| `borough.excl_helicopter.BROOKLYN.mean_hours` | `10.7` |
| `borough.excl_helicopter.BROOKLYN.pct_dep` | `8.2` |
| `borough.excl_helicopter.BROOKLYN.pct_helicopter` | `0` |
| `borough.excl_helicopter.BROOKLYN.median_household_income` | `7.469e+04` |
| `borough.excl_helicopter.BROOKLYN.pct_poverty` | `18.4` |
| `borough.excl_helicopter.MANHATTAN.n_complaints` | `1.155e+06` |
| `borough.excl_helicopter.MANHATTAN.median_hours` | `0.63` |
| `borough.excl_helicopter.MANHATTAN.p75_hours` | `1.67` |
| `borough.excl_helicopter.MANHATTAN.p90_hours` | `15.3` |
| `borough.excl_helicopter.MANHATTAN.pct_within_24h` | `91.9` |
| `borough.excl_helicopter.MANHATTAN.pct_over_7d` | `2.03` |
| `borough.excl_helicopter.MANHATTAN.mean_hours` | `12.98` |
| `borough.excl_helicopter.MANHATTAN.pct_dep` | `11` |
| `borough.excl_helicopter.MANHATTAN.pct_helicopter` | `0` |
| `borough.excl_helicopter.MANHATTAN.median_household_income` | `9.988e+04` |
| `borough.excl_helicopter.MANHATTAN.pct_poverty` | `15.7` |
| `borough.excl_helicopter.QUEENS.n_complaints` | `8.957e+05` |
| `borough.excl_helicopter.QUEENS.median_hours` | `0.91` |
| `borough.excl_helicopter.QUEENS.p75_hours` | `2.41` |
| `borough.excl_helicopter.QUEENS.p90_hours` | `6.74` |
| `borough.excl_helicopter.QUEENS.pct_within_24h` | `95.1` |
| `borough.excl_helicopter.QUEENS.pct_over_7d` | `0.98` |
| `borough.excl_helicopter.QUEENS.mean_hours` | `8.04` |
| `borough.excl_helicopter.QUEENS.pct_dep` | `7.3` |
| `borough.excl_helicopter.QUEENS.pct_helicopter` | `0` |
| `borough.excl_helicopter.QUEENS.median_household_income` | `7.977e+04` |
| `borough.excl_helicopter.QUEENS.pct_poverty` | `12.7` |
| `borough.excl_helicopter.STATEN ISLAND.n_complaints` | `1.04e+05` |
| `borough.excl_helicopter.STATEN ISLAND.median_hours` | `0.72` |
| `borough.excl_helicopter.STATEN ISLAND.p75_hours` | `1.66` |
| `borough.excl_helicopter.STATEN ISLAND.p90_hours` | `8.32` |
| `borough.excl_helicopter.STATEN ISLAND.pct_within_24h` | `92.1` |
| `borough.excl_helicopter.STATEN ISLAND.pct_over_7d` | `2.02` |
| `borough.excl_helicopter.STATEN ISLAND.mean_hours` | `12.09` |
| `borough.excl_helicopter.STATEN ISLAND.pct_dep` | `10.7` |
| `borough.excl_helicopter.STATEN ISLAND.pct_helicopter` | `0` |
| `borough.excl_helicopter.STATEN ISLAND.median_household_income` | `9.045e+04` |
| `borough.excl_helicopter.STATEN ISLAND.pct_poverty` | `11.2` |
| `agency.by_agency_by_borough.NYPD.BRONX.n` | `1396372` |
| `agency.by_agency_by_borough.NYPD.BRONX.mean` | `10.45` |
| `agency.by_agency_by_borough.NYPD.BRONX.median` | `1.22` |
| `agency.by_agency_by_borough.NYPD.BRONX.p90` | `10.16` |
| `agency.by_agency_by_borough.NYPD.BRONX.pct_within_24h` | `95.73` |
| `agency.by_agency_by_borough.NYPD.BROOKLYN.n` | `1088023` |
| `agency.by_agency_by_borough.NYPD.BROOKLYN.mean` | `1.7` |
| `agency.by_agency_by_borough.NYPD.BROOKLYN.median` | `0.67` |
| `agency.by_agency_by_borough.NYPD.BROOKLYN.p90` | `2.93` |
| `agency.by_agency_by_borough.NYPD.BROOKLYN.pct_within_24h` | `99.87` |
| `agency.by_agency_by_borough.NYPD.MANHATTAN.n` | `1028340` |
| `agency.by_agency_by_borough.NYPD.MANHATTAN.mean` | `1.11` |
| `agency.by_agency_by_borough.NYPD.MANHATTAN.median` | `0.55` |
| `agency.by_agency_by_borough.NYPD.MANHATTAN.p90` | `2.39` |
| `agency.by_agency_by_borough.NYPD.MANHATTAN.pct_within_24h` | `99.95` |
| `agency.by_agency_by_borough.NYPD.QUEENS.n` | `829999` |
| `agency.by_agency_by_borough.NYPD.QUEENS.mean` | `2.51` |
| `agency.by_agency_by_borough.NYPD.QUEENS.median` | `0.81` |
| `agency.by_agency_by_borough.NYPD.QUEENS.p90` | `4.01` |
| `agency.by_agency_by_borough.NYPD.QUEENS.pct_within_24h` | `99.68` |
| `agency.by_agency_by_borough.NYPD.STATEN ISLAND.n` | `92863` |
| `agency.by_agency_by_borough.NYPD.STATEN ISLAND.mean` | `1.11` |
| `agency.by_agency_by_borough.NYPD.STATEN ISLAND.median` | `0.63` |
| `agency.by_agency_by_borough.NYPD.STATEN ISLAND.p90` | `2.31` |
| `agency.by_agency_by_borough.NYPD.STATEN ISLAND.pct_within_24h` | `99.93` |
| `agency.by_agency_by_borough.DEP.BRONX.n` | `29881` |
| `agency.by_agency_by_borough.DEP.BRONX.mean` | `94.26` |
| `agency.by_agency_by_borough.DEP.BRONX.median` | `62.27` |
| `agency.by_agency_by_borough.DEP.BRONX.p90` | `176.2` |
| `agency.by_agency_by_borough.DEP.BRONX.pct_within_24h` | `26.68` |
| `agency.by_agency_by_borough.DEP.BROOKLYN.n` | `97592` |
| `agency.by_agency_by_borough.DEP.BROOKLYN.mean` | `111` |
| `agency.by_agency_by_borough.DEP.BROOKLYN.median` | `67.1` |
| `agency.by_agency_by_borough.DEP.BROOKLYN.p90` | `236.8` |
| `agency.by_agency_by_borough.DEP.BROOKLYN.pct_within_24h` | `24.93` |
| `agency.by_agency_by_borough.DEP.MANHATTAN.n` | `126957` |
| `agency.by_agency_by_borough.DEP.MANHATTAN.mean` | `109.2` |
| `agency.by_agency_by_borough.DEP.MANHATTAN.median` | `63.78` |
| `agency.by_agency_by_borough.DEP.MANHATTAN.p90` | `219.6` |
| `agency.by_agency_by_borough.DEP.MANHATTAN.pct_within_24h` | `26.77` |
| `agency.by_agency_by_borough.DEP.QUEENS.n` | `65659` |
| `agency.by_agency_by_borough.DEP.QUEENS.mean` | `78` |
| `agency.by_agency_by_borough.DEP.QUEENS.median` | `40.73` |
| `agency.by_agency_by_borough.DEP.QUEENS.p90` | `171.1` |
| `agency.by_agency_by_borough.DEP.QUEENS.pct_within_24h` | `37.14` |
| `agency.by_agency_by_borough.DEP.STATEN ISLAND.n` | `11147` |
| `agency.by_agency_by_borough.DEP.STATEN ISLAND.mean` | `103.5` |
| `agency.by_agency_by_borough.DEP.STATEN ISLAND.median` | `58.9` |
| `agency.by_agency_by_borough.DEP.STATEN ISLAND.p90` | `211.7` |
| `agency.by_agency_by_borough.DEP.STATEN ISLAND.pct_within_24h` | `26.52` |
| `agency.by_agency_by_borough.EDC.BRONX.n` | `736` |
| `agency.by_agency_by_borough.EDC.BRONX.mean` | `1554` |
| `agency.by_agency_by_borough.EDC.BRONX.median` | `982.7` |
| `agency.by_agency_by_borough.EDC.BRONX.p90` | `3748` |
| `agency.by_agency_by_borough.EDC.BRONX.pct_within_24h` | `3.26` |
| `agency.by_agency_by_borough.EDC.BROOKLYN.n` | `13572` |
| `agency.by_agency_by_borough.EDC.BROOKLYN.mean` | `1850` |
| `agency.by_agency_by_borough.EDC.BROOKLYN.median` | `824.8` |
| `agency.by_agency_by_borough.EDC.BROOKLYN.p90` | `7083` |
| `agency.by_agency_by_borough.EDC.BROOKLYN.pct_within_24h` | `3.84` |
| `agency.by_agency_by_borough.EDC.MANHATTAN.n` | `56649` |
| `agency.by_agency_by_borough.EDC.MANHATTAN.mean` | `1490` |
| `agency.by_agency_by_borough.EDC.MANHATTAN.median` | `840.4` |
| `agency.by_agency_by_borough.EDC.MANHATTAN.p90` | `3719` |
| `agency.by_agency_by_borough.EDC.MANHATTAN.pct_within_24h` | `4.65` |
| `agency.by_agency_by_borough.EDC.QUEENS.n` | `24762` |
| `agency.by_agency_by_borough.EDC.QUEENS.mean` | `1914` |
| `agency.by_agency_by_borough.EDC.QUEENS.median` | `1029` |
| `agency.by_agency_by_borough.EDC.QUEENS.p90` | `4509` |
| `agency.by_agency_by_borough.EDC.QUEENS.pct_within_24h` | `3.14` |
| `agency.by_agency_by_borough.EDC.STATEN ISLAND.n` | `813` |
| `agency.by_agency_by_borough.EDC.STATEN ISLAND.mean` | `3002` |
| `agency.by_agency_by_borough.EDC.STATEN ISLAND.median` | `2530` |
| `agency.by_agency_by_borough.EDC.STATEN ISLAND.p90` | `8067` |
| `agency.by_agency_by_borough.EDC.STATEN ISLAND.pct_within_24h` | `2.09` |
| `agency.helicopter_share_of_total_hours_pct.BRONX` | `6.2` |
| `agency.helicopter_share_of_total_hours_pct.BROOKLYN` | `66.4` |
| `agency.helicopter_share_of_total_hours_pct.MANHATTAN` | `84.9` |
| `agency.helicopter_share_of_total_hours_pct.QUEENS` | `86.8` |
| `agency.helicopter_share_of_total_hours_pct.STATEN ISLAND` | `66` |
| `agency.bronx_minus_manhattan.agency.mean_hours.gap` | `-69` |
| `agency.bronx_minus_manhattan.agency.mean_hours.composition` | `-78.12` |
| `agency.bronx_minus_manhattan.agency.mean_hours.rate` | `9.118` |
| `agency.bronx_minus_manhattan.agency.mean_hours.composition_share_pct` | `113.2` |
| `agency.bronx_minus_manhattan.agency.mean_hours.n_categories` | `3` |
| `agency.bronx_minus_manhattan.agency.pct_within_24h.gap` | `6.4` |
| `agency.bronx_minus_manhattan.agency.pct_within_24h.composition` | `10.3` |
| `agency.bronx_minus_manhattan.agency.pct_within_24h.rate` | `-3.9` |
| `agency.bronx_minus_manhattan.agency.pct_within_24h.composition_share_pct` | `160.7` |
| `agency.bronx_minus_manhattan.agency.pct_within_24h.n_categories` | `3` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.gap` | `-69` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.composition` | `-79.19` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.rate` | `10.19` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.composition_share_pct` | `114.8` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.n_categories` | `45` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.gap` | `6.4` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.composition` | `9.5` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.rate` | `-3.1` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.composition_share_pct` | `148.3` |
| `agency.bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.n_categories` | `45` |
| `temporal.stl_seasonal_amplitude_hours` | `14.39` |
| `temporal.stl_variance_share_seasonal` | `0.038` |
| `temporal.stl_variance_share_residual` | `0.911` |
| `temporal.stl_peak_month` | `2` |
| `temporal.stl_trough_month` | `7` |
| `temporal.resolution_changepoints` | `[]` |
| `temporal.volume_changepoints` | `[]` |
| `equity.borough_level_N5.excl_helicopter.mean_hours.spearman_rho` | `0.3` |
| `equity.borough_level_N5.excl_helicopter.mean_hours.p_exact` | `0.683` |
| `equity.borough_level_N5.excl_helicopter.median_hours.spearman_rho` | `0.5` |
| `equity.borough_level_N5.excl_helicopter.median_hours.p_exact` | `0.45` |
| `equity.borough_level_N5.excl_helicopter.pct_within_24h.spearman_rho` | `0.2` |
| `equity.borough_level_N5.excl_helicopter.pct_within_24h.p_exact` | `0.783` |
| `equity.borough_level_N5.all.mean_hours.spearman_rho` | `-0.6` |
| `equity.borough_level_N5.all.mean_hours.p_exact` | `0.35` |
| `equity.borough_level_N5.all.median_hours.spearman_rho` | `0.5` |
| `equity.borough_level_N5.all.median_hours.p_exact` | `0.45` |
| `equity.borough_level_N5.all.pct_within_24h.spearman_rho` | `0.7` |
| `equity.borough_level_N5.all.pct_within_24h.p_exact` | `0.233` |
| `equity.cell_ols_poverty.beta_hours_per_sd` | `-1.283` |
| `equity.cell_ols_poverty.n_cells` | `5407` |
| `equity.cell_ols_poverty.hc1.se` | `0.208` |
| `equity.cell_ols_poverty.hc1.t` | `-6.17` |
| `equity.cell_ols_poverty.hc1.df` | `5405` |
| `equity.cell_ols_poverty.hc1.p` | `6.944e-10` |
| `equity.cell_ols_poverty.cluster_borough.se` | `1.268` |
| `equity.cell_ols_poverty.cluster_borough.t` | `-1.01` |
| `equity.cell_ols_poverty.cluster_borough.df` | `4` |
| `equity.cell_ols_poverty.cluster_borough.p` | `0.369` |
| `equity.cell_ols_poverty.cluster_borough.ci_low` | `-4.8` |
| `equity.cell_ols_poverty.cluster_borough.ci_high` | `2.24` |
| `equity.cell_ols_poverty.cluster_borough.n_clusters` | `5` |
| `equity.cell_ols_poverty.r2` | `0.01` |
| `equity.note` | Borough covariates take five distinct values, so the effective sample for any… |
| `inequality.cell_level.theil_T_overall` | `0.3959` |
| `inequality.cell_level.between_borough_pct` | `11.58` |
| `inequality.cell_level.between_board_within_borough_pct` | `38.99` |
| `inequality.cell_level.within_board_across_months_pct` | `49.43` |
| `inequality.cell_level.n_units` | `5407` |
| `inequality.board_level.theil_T_overall` | `0.1831` |
| `inequality.board_level.between_borough_pct` | `28.71` |
| `inequality.board_level.within_borough_pct` | `71.29` |
| `inequality.board_level.n_boards` | `59` |
| `inequality.board_level.board_mean_hours_min` | `3.34` |
| `inequality.board_level.board_mean_hours_max` | `32.99` |
| `inequality.note` | Theil T on means of a heavy-tailed outcome is driven by the long tail. Cell-l… |
| `spatial.sweep` | `[{'k': 4, 'mean_neighbor_distance_km': 3.73, 'mean_neighbors': 4.0, 'morans_i': 0.5463, 'expected_I': -0.0172, 'z': 6.94, 'p_perm_999': 0.0}, {'k': 6, 'mean_neighbor_distance_km': 4.25, 'mean_neighbors': 6.0, 'morans_i': 0.5112, 'expected_I': -0.0172, 'z': 8.006, 'p_perm_999': 0.0}, {'k': 8, 'mean_neighbor_distance_km': 4.76, 'mean_neighbors': 8.0, 'morans_i': 0.4777, 'expected_I': -0.0172, 'z': 8.76, 'p_perm_999': 0.0}]` |
| `spatial.lisa_k` | `6` |
| `spatial.lisa_counts.ns` | `46` |
| `spatial.lisa_counts.HH` | `9` |
| `spatial.lisa_counts.LL` | `3` |
| `spatial.lisa_counts.HL` | `1` |
| `spatial.lisa_HH_boroughs.MANHATTAN` | `7` |
| `spatial.lisa_HH_boroughs.BROOKLYN` | `2` |
| `spatial.lisa_LL_boroughs.BRONX` | `3` |
| `spatial.lisa_n_significant_uncorrected` | `13` |
| `spatial.lisa_n_significant_bh` | `6` |
| `spatial.n_cb` | `59` |


---

*Auto-generated by `jellycell export tearsheet notebooks/05_findings.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
