# 03 — Equity and inequality decomposition

> **Tearsheet** for [`notebooks/03_equity_and_inequality.py`](../../notebooks/03_equity_and_inequality.py) · [HTML report](../../site/03_equity_and_inequality.html) · last run `2026-12-06T05:12:59+00:00`

Question: does noise-complaint resolution time differ across NYC
boroughs, does the gap line up with borough demographics, and what
drives it?

Four steps:

1. **Borough-level association.** The only demographic covariates we
   have are borough-level ACS aggregates, so they take five distinct
   values. A regression on the ~5,400 community-board × month cells
   would treat five data points as thousands (pseudo-replication). We
   therefore aggregate to the five boroughs and report the association
   descriptively (N = 5), and show what cell-level OLS with SEs
   clustered on borough (G = 5, t(4) reference) gives for comparison.
2. **Theil index decomposition**, nested: between boroughs, between
   community boards within a borough, and within a board across months.
   Computed on the board-level pooled means as well, so "within
   borough" means differences between boards and not month-to-month
   noise.
3. **Agency-mix decomposition** of the Bronx-Manhattan gap. Complaints
   route to DEP (the bare "Noise" type), EDC ("Noise - Helicopter") or
   NYPD (every other "Noise - <subtype>" type). A Kitagawa decomposition splits the gap in the
   mean, and in the share closed within 24 h, into a composition part
   (different shares of agency / descriptor) and a rate part
   (different resolution times within the same agency / descriptor).
4. Figure 3, borough trajectories.

Every estimate is descriptive. Nothing here is causally identified.

**Panel used for equity analysis; borough covariates take only five distinct values**

| field | value |
| --- | --- |
| `n_cells` | `5407` |
| `cell_mean_of_means_hours` | `10.49` |
| `cell_median_of_means_hours` | `7.6` |
| `n_distinct_poverty_values` | `5` |


**Borough-level association of resolution time with poverty (N = 5) and the cell-level OLS for comparison**

| field | value |
| --- | --- |
| `borough_level_N5.excl_helicopter.mean_hours.spearman_rho` | `0.3` |
| `borough_level_N5.excl_helicopter.mean_hours.p_exact` | `0.683` |
| `borough_level_N5.excl_helicopter.median_hours.spearman_rho` | `0.5` |
| `borough_level_N5.excl_helicopter.median_hours.p_exact` | `0.45` |
| `borough_level_N5.excl_helicopter.pct_within_24h.spearman_rho` | `0.2` |
| `borough_level_N5.excl_helicopter.pct_within_24h.p_exact` | `0.783` |
| `borough_level_N5.all.mean_hours.spearman_rho` | `-0.6` |
| `borough_level_N5.all.mean_hours.p_exact` | `0.35` |
| `borough_level_N5.all.median_hours.spearman_rho` | `0.5` |
| `borough_level_N5.all.median_hours.p_exact` | `0.45` |
| `borough_level_N5.all.pct_within_24h.spearman_rho` | `0.7` |
| `borough_level_N5.all.pct_within_24h.p_exact` | `0.233` |
| `cell_ols_poverty.beta_hours_per_sd` | `-1.283` |
| `cell_ols_poverty.n_cells` | `5407` |
| `cell_ols_poverty.hc1.se` | `0.208` |
| `cell_ols_poverty.hc1.t` | `-6.17` |
| `cell_ols_poverty.hc1.df` | `5405` |
| `cell_ols_poverty.hc1.p` | `6.944e-10` |
| `cell_ols_poverty.cluster_borough.se` | `1.268` |
| `cell_ols_poverty.cluster_borough.t` | `-1.01` |
| `cell_ols_poverty.cluster_borough.df` | `4` |
| `cell_ols_poverty.cluster_borough.p` | `0.369` |
| `cell_ols_poverty.cluster_borough.ci_low` | `-4.8` |
| `cell_ols_poverty.cluster_borough.ci_high` | `2.24` |
| `cell_ols_poverty.cluster_borough.n_clusters` | `5` |
| `cell_ols_poverty.r2` | `0.01` |
| `note` | Borough covariates take five distinct values, so the effective sample for any… |


**Nested Theil T decomposition of mean resolution hours (cell level and board level)**

| field | value |
| --- | --- |
| `cell_level.theil_T_overall` | `0.3959` |
| `cell_level.between_borough_pct` | `11.58` |
| `cell_level.between_board_within_borough_pct` | `38.99` |
| `cell_level.within_board_across_months_pct` | `49.43` |
| `cell_level.n_units` | `5407` |
| `board_level.theil_T_overall` | `0.1831` |
| `board_level.between_borough_pct` | `28.71` |
| `board_level.within_borough_pct` | `71.29` |
| `board_level.n_boards` | `59` |
| `board_level.board_mean_hours_min` | `3.34` |
| `board_level.board_mean_hours_max` | `32.99` |
| `note` | Theil T on means of a heavy-tailed outcome is driven by the long tail. Cell-l… |


**Agency- and descriptor-mix decomposition of the Bronx-Manhattan resolution-time gap**

| field | value |
| --- | --- |
| `bronx_minus_manhattan.agency.mean_hours.gap` | `-69` |
| `bronx_minus_manhattan.agency.mean_hours.composition` | `-78.12` |
| `bronx_minus_manhattan.agency.mean_hours.rate` | `9.118` |
| `bronx_minus_manhattan.agency.mean_hours.composition_share_pct` | `113.2` |
| `bronx_minus_manhattan.agency.mean_hours.n_categories` | `3` |
| `bronx_minus_manhattan.agency.pct_within_24h.gap` | `6.4` |
| `bronx_minus_manhattan.agency.pct_within_24h.composition` | `10.3` |
| `bronx_minus_manhattan.agency.pct_within_24h.rate` | `-3.9` |
| `bronx_minus_manhattan.agency.pct_within_24h.composition_share_pct` | `160.7` |
| `bronx_minus_manhattan.agency.pct_within_24h.n_categories` | `3` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.gap` | `-69` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.composition` | `-79.19` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.rate` | `10.19` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.composition_share_pct` | `114.8` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.mean_hours.n_categories` | `45` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.gap` | `6.4` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.composition` | `9.5` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.rate` | `-3.1` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.composition_share_pct` | `148.3` |
| `bronx_minus_manhattan.complaint_type_x_descriptor.pct_within_24h.n_categories` | `45` |
| `by_agency_by_borough.NYPD.BRONX.n` | `1396372` |
| `by_agency_by_borough.NYPD.BRONX.mean` | `10.45` |
| `by_agency_by_borough.NYPD.BRONX.median` | `1.22` |
| `by_agency_by_borough.NYPD.BRONX.p90` | `10.16` |
| `by_agency_by_borough.NYPD.BRONX.pct_within_24h` | `95.73` |
| `by_agency_by_borough.NYPD.BROOKLYN.n` | `1088023` |
| `by_agency_by_borough.NYPD.BROOKLYN.mean` | `1.7` |
| `by_agency_by_borough.NYPD.BROOKLYN.median` | `0.67` |
| `by_agency_by_borough.NYPD.BROOKLYN.p90` | `2.93` |
| `by_agency_by_borough.NYPD.BROOKLYN.pct_within_24h` | `99.87` |
| `by_agency_by_borough.NYPD.MANHATTAN.n` | `1028340` |
| `by_agency_by_borough.NYPD.MANHATTAN.mean` | `1.11` |
| `by_agency_by_borough.NYPD.MANHATTAN.median` | `0.55` |
| `by_agency_by_borough.NYPD.MANHATTAN.p90` | `2.39` |
| `by_agency_by_borough.NYPD.MANHATTAN.pct_within_24h` | `99.95` |
| `by_agency_by_borough.NYPD.QUEENS.n` | `829999` |
| `by_agency_by_borough.NYPD.QUEENS.mean` | `2.51` |
| `by_agency_by_borough.NYPD.QUEENS.median` | `0.81` |
| `by_agency_by_borough.NYPD.QUEENS.p90` | `4.01` |
| `by_agency_by_borough.NYPD.QUEENS.pct_within_24h` | `99.68` |
| `by_agency_by_borough.NYPD.STATEN ISLAND.n` | `92863` |
| `by_agency_by_borough.NYPD.STATEN ISLAND.mean` | `1.11` |
| `by_agency_by_borough.NYPD.STATEN ISLAND.median` | `0.63` |
| `by_agency_by_borough.NYPD.STATEN ISLAND.p90` | `2.31` |
| `by_agency_by_borough.NYPD.STATEN ISLAND.pct_within_24h` | `99.93` |
| `by_agency_by_borough.DEP.BRONX.n` | `29881` |
| `by_agency_by_borough.DEP.BRONX.mean` | `94.26` |
| `by_agency_by_borough.DEP.BRONX.median` | `62.27` |
| `by_agency_by_borough.DEP.BRONX.p90` | `176.2` |
| `by_agency_by_borough.DEP.BRONX.pct_within_24h` | `26.68` |
| `by_agency_by_borough.DEP.BROOKLYN.n` | `97592` |
| `by_agency_by_borough.DEP.BROOKLYN.mean` | `111` |
| `by_agency_by_borough.DEP.BROOKLYN.median` | `67.1` |
| `by_agency_by_borough.DEP.BROOKLYN.p90` | `236.8` |
| `by_agency_by_borough.DEP.BROOKLYN.pct_within_24h` | `24.93` |
| `by_agency_by_borough.DEP.MANHATTAN.n` | `126957` |
| `by_agency_by_borough.DEP.MANHATTAN.mean` | `109.2` |
| `by_agency_by_borough.DEP.MANHATTAN.median` | `63.78` |
| `by_agency_by_borough.DEP.MANHATTAN.p90` | `219.6` |
| `by_agency_by_borough.DEP.MANHATTAN.pct_within_24h` | `26.77` |
| `by_agency_by_borough.DEP.QUEENS.n` | `65659` |
| `by_agency_by_borough.DEP.QUEENS.mean` | `78` |
| `by_agency_by_borough.DEP.QUEENS.median` | `40.73` |
| `by_agency_by_borough.DEP.QUEENS.p90` | `171.1` |
| `by_agency_by_borough.DEP.QUEENS.pct_within_24h` | `37.14` |
| `by_agency_by_borough.DEP.STATEN ISLAND.n` | `11147` |
| `by_agency_by_borough.DEP.STATEN ISLAND.mean` | `103.5` |
| `by_agency_by_borough.DEP.STATEN ISLAND.median` | `58.9` |
| `by_agency_by_borough.DEP.STATEN ISLAND.p90` | `211.7` |
| `by_agency_by_borough.DEP.STATEN ISLAND.pct_within_24h` | `26.52` |
| `by_agency_by_borough.EDC.BRONX.n` | `736` |
| `by_agency_by_borough.EDC.BRONX.mean` | `1554` |
| `by_agency_by_borough.EDC.BRONX.median` | `982.7` |
| `by_agency_by_borough.EDC.BRONX.p90` | `3748` |
| `by_agency_by_borough.EDC.BRONX.pct_within_24h` | `3.26` |
| `by_agency_by_borough.EDC.BROOKLYN.n` | `13572` |
| `by_agency_by_borough.EDC.BROOKLYN.mean` | `1850` |
| `by_agency_by_borough.EDC.BROOKLYN.median` | `824.8` |
| `by_agency_by_borough.EDC.BROOKLYN.p90` | `7083` |
| `by_agency_by_borough.EDC.BROOKLYN.pct_within_24h` | `3.84` |
| `by_agency_by_borough.EDC.MANHATTAN.n` | `56649` |
| `by_agency_by_borough.EDC.MANHATTAN.mean` | `1490` |
| `by_agency_by_borough.EDC.MANHATTAN.median` | `840.4` |
| `by_agency_by_borough.EDC.MANHATTAN.p90` | `3719` |
| `by_agency_by_borough.EDC.MANHATTAN.pct_within_24h` | `4.65` |
| `by_agency_by_borough.EDC.QUEENS.n` | `24762` |
| `by_agency_by_borough.EDC.QUEENS.mean` | `1914` |
| `by_agency_by_borough.EDC.QUEENS.median` | `1029` |
| `by_agency_by_borough.EDC.QUEENS.p90` | `4509` |
| `by_agency_by_borough.EDC.QUEENS.pct_within_24h` | `3.14` |
| `by_agency_by_borough.EDC.STATEN ISLAND.n` | `813` |
| `by_agency_by_borough.EDC.STATEN ISLAND.mean` | `3002` |
| `by_agency_by_borough.EDC.STATEN ISLAND.median` | `2530` |
| `by_agency_by_borough.EDC.STATEN ISLAND.p90` | `8067` |
| `by_agency_by_borough.EDC.STATEN ISLAND.pct_within_24h` | `2.09` |
| `excluding_helicopter_by_borough.BRONX.n` | `1426253` |
| `excluding_helicopter_by_borough.BRONX.mean` | `12.21` |
| `excluding_helicopter_by_borough.BRONX.median` | `1.27` |
| `excluding_helicopter_by_borough.BRONX.p90` | `12.04` |
| `excluding_helicopter_by_borough.BRONX.pct_within_24h` | `94.29` |
| `excluding_helicopter_by_borough.BROOKLYN.n` | `1185615` |
| `excluding_helicopter_by_borough.BROOKLYN.mean` | `10.7` |
| `excluding_helicopter_by_borough.BROOKLYN.median` | `0.75` |
| `excluding_helicopter_by_borough.BROOKLYN.p90` | `6.42` |
| `excluding_helicopter_by_borough.BROOKLYN.pct_within_24h` | `93.7` |
| `excluding_helicopter_by_borough.MANHATTAN.n` | `1155297` |
| `excluding_helicopter_by_borough.MANHATTAN.mean` | `12.98` |
| `excluding_helicopter_by_borough.MANHATTAN.median` | `0.63` |
| `excluding_helicopter_by_borough.MANHATTAN.p90` | `15.3` |
| `excluding_helicopter_by_borough.MANHATTAN.pct_within_24h` | `91.91` |
| `excluding_helicopter_by_borough.QUEENS.n` | `895658` |
| `excluding_helicopter_by_borough.QUEENS.mean` | `8.04` |
| `excluding_helicopter_by_borough.QUEENS.median` | `0.91` |
| `excluding_helicopter_by_borough.QUEENS.p90` | `6.74` |
| `excluding_helicopter_by_borough.QUEENS.pct_within_24h` | `95.09` |
| `excluding_helicopter_by_borough.STATEN ISLAND.n` | `104010` |
| `excluding_helicopter_by_borough.STATEN ISLAND.mean` | `12.09` |
| `excluding_helicopter_by_borough.STATEN ISLAND.median` | `0.72` |
| `excluding_helicopter_by_borough.STATEN ISLAND.p90` | `8.32` |
| `excluding_helicopter_by_borough.STATEN ISLAND.pct_within_24h` | `92.07` |
| `helicopter_share_of_total_hours_pct.BRONX` | `6.2` |
| `helicopter_share_of_total_hours_pct.BROOKLYN` | `66.4` |
| `helicopter_share_of_total_hours_pct.MANHATTAN` | `84.9` |
| `helicopter_share_of_total_hours_pct.QUEENS` | `86.8` |
| `helicopter_share_of_total_hours_pct.STATEN ISLAND` | `66` |
| `nypd_pct_over_24h_top_boards.BRONX 12` | `12` |
| `nypd_pct_over_24h_top_boards.BROOKLYN 15` | `1.4` |
| `nypd_pct_over_24h_top_boards.QUEENS 10` | `1.4` |
| `nypd_pct_over_24h_top_boards.Unspecified QUEENS` | `1.3` |
| `nypd_pct_over_24h_top_boards.Unspecified BRONX` | `1.2` |
| `bronx_nypd_pct_over_24h_by_year.2020` | `4.4` |
| `bronx_nypd_pct_over_24h_by_year.2021` | `7.1` |
| `bronx_nypd_pct_over_24h_by_year.2022` | `9.2` |
| `bronx_nypd_pct_over_24h_by_year.2023` | `0.8` |
| `bronx_nypd_pct_over_24h_by_year.2024` | `2.2` |
| `bronx_nypd_pct_over_24h_by_year.2025` | `2.2` |
| `bronx_nypd_pct_over_24h_by_year.2026` | `0.2` |
| `bronx_nypd_tail_concentration.n_over_24h` | `59561` |
| `bronx_nypd_tail_concentration.share_in_cb12_pct` | `92.7` |
| `bronx_nypd_tail_concentration.top5_months` | `['2022-05', '2022-02', '2021-07', '2021-08', '2025-01']` |
| `bronx_nypd_tail_concentration.share_in_top5_months_pct` | `57.3` |
| `note` | Kitagawa decomposition, Bronx minus Manhattan. 'composition' is the part of t… |


![fig3_borough_trajectories](../../artifacts/figures/figure-3-borough-trajectories.png)


---

*Auto-generated by `jellycell export tearsheet notebooks/03_equity_and_inequality.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
