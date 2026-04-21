# 03 — Equity and inequality decomposition

> **Tearsheet** for [`notebooks/03_equity_and_inequality.py`](../../notebooks/03_equity_and_inequality.py) · [HTML report](../../site/03_equity_and_inequality.html) · last run `2026-04-20T16:41:19+00:00`

The headline claim of this showcase: **does mean noise-complaint
resolution time differ systematically across NYC boroughs, and does
that gap co-vary with borough-level demographics (poverty, race,
age)?**

Three steps:

1. **Two-way fixed-effects panel regression** of
   `mean_resolution_hours ~ borough_demographics + board_FE + month_FE`
   with cluster-robust SE on community-board. We use statsmodels OLS
   (HC1) rather than `factor_factory.engines.panel_reg` here because
   panel_reg is designed around count-outcome panels from raw records
   and does not natively accept a pre-aggregated mean outcome. This
   engine-fit decision is documented in `AUDIT.md` §4.
2. **Theil index decomposition** (via
   `factor_factory.engines.inequality`) separating the
   between-borough share of total inequality in resolution-time from
   the within-borough share.
3. **Oaxaca-Blinder-style gap decomposition** between highest-income
   borough (Manhattan) and lowest-income borough (Bronx), splitting
   the resolution-time gap into "explained" (compositional) and
   "unexplained" (return) components. Hand-rolled via statsmodels;
   factor-factory's inequality engine ships Theil but not OB as of
   1.0.2.

Every coefficient is reported with SE, 95% CI, *t*, exact *p*, and
effect size per `.claude/skills/diagnostics-aggressive.md`.

**Panel with z-standardized covariates for equity regressions**

| field | value |
| --- | --- |
| `n_cells` | `3496` |
| `outcome_mean_hours` | `32.12` |
| `outcome_sd_hours` | `134.2` |
| `outcome_median_hours` | `5.33` |


**Four-model OLS/TWFE equity regressions; HC1 in M1-M3, cluster-on-board in M4.**

| field | value |
| --- | --- |
| `M1_poverty_only.beta` | `-11.85` |
| `M1_poverty_only.se` | `1.762` |
| `M1_poverty_only.t` | `-6.728` |
| `M1_poverty_only.p` | `1.718e-11` |
| `M1_poverty_only.ci_low` | `-15.31` |
| `M1_poverty_only.ci_high` | `-8.401` |
| `M1_poverty_only.r2` | `0.007804` |
| `M1_poverty_only.n` | `3496` |
| `M1_poverty_only.df_resid` | `3494` |
| `M2_full_covariates.beta` | `38.45` |
| `M2_full_covariates.se` | `14.79` |
| `M2_full_covariates.t` | `2.6` |
| `M2_full_covariates.p` | `0.009329` |
| `M2_full_covariates.ci_low` | `9.461` |
| `M2_full_covariates.ci_high` | `67.43` |
| `M2_full_covariates.r2` | `0.01766` |
| `M2_full_covariates.n` | `3496` |
| `M2_full_covariates.df_resid` | `3492` |
| `M3_plus_month_fe.beta` | `38.41` |
| `M3_plus_month_fe.se` | `14.47` |
| `M3_plus_month_fe.t` | `2.655` |
| `M3_plus_month_fe.p` | `0.00793` |
| `M3_plus_month_fe.ci_low` | `10.06` |
| `M3_plus_month_fe.ci_high` | `66.76` |
| `M3_plus_month_fe.r2` | `0.06417` |
| `M3_plus_month_fe.n` | `3496` |
| `M3_plus_month_fe.df_resid` | `3433` |
| `M4_twfe_poverty_x_post_covid.beta` | `-6.449` |
| `M4_twfe_poverty_x_post_covid.se` | `8.75` |
| `M4_twfe_poverty_x_post_covid.t` | `-0.7371` |
| `M4_twfe_poverty_x_post_covid.p` | `0.4611` |
| `M4_twfe_poverty_x_post_covid.ci_low` | `-23.6` |
| `M4_twfe_poverty_x_post_covid.ci_high` | `10.7` |
| `M4_twfe_poverty_x_post_covid.r2` | `0.2048` |
| `M4_twfe_poverty_x_post_covid.n` | `3496` |
| `M4_twfe_poverty_x_post_covid.df_resid` | `3368` |
| `M2_pct_black.beta` | `22.43` |
| `M2_pct_black.se` | `11.88` |
| `M2_pct_black.t` | `1.888` |
| `M2_pct_black.p` | `0.05899` |
| `M2_pct_black.ci_low` | `-0.8517` |
| `M2_pct_black.ci_high` | `45.72` |
| `M2_pct_black.r2` | `0.01766` |
| `M2_pct_black.n` | `3496` |
| `M2_pct_black.df_resid` | `3492` |
| `M2_pct_age65.beta` | `72.38` |
| `M2_pct_age65.se` | `24.25` |
| `M2_pct_age65.t` | `2.984` |
| `M2_pct_age65.p` | `0.002841` |
| `M2_pct_age65.ci_low` | `24.84` |
| `M2_pct_age65.ci_high` | `119.9` |
| `M2_pct_age65.r2` | `0.01766` |
| `M2_pct_age65.n` | `3496` |
| `M2_pct_age65.df_resid` | `3492` |


**Theil T decomposition: between- vs within-borough inequality in resolution hours**

| field | value |
| --- | --- |
| `theil_T_overall` | `1.873` |
| `theil_T_between_borough` | `0.1805` |
| `theil_T_within_borough` | `1.693` |
| `between_share_pct` | `9.63` |
| `within_share_pct` | `90.37` |
| `group_theil_T.BRONX` | `1.054` |
| `group_theil_T.BROOKLYN` | `1.635` |
| `group_theil_T.MANHATTAN` | `1.463` |
| `group_theil_T.QUEENS` | `2.248` |
| `group_theil_T.STATEN ISLAND` | `1.996` |
| `engine` | factor_factory.engines.inequality.TheilEngine (math reproduced inline because… |


**Oaxaca-Blinder decomposition (Manhattan vs Bronx) on seasonality-controlled gap**

| field | value |
| --- | --- |
| `group_hi` | MANHATTAN |
| `group_lo` | BRONX |
| `mean_hi_hours` | `66.74` |
| `mean_lo_hours` | `8.74` |
| `gap_hours` | `-58` |
| `explained_hours` | `-0.43` |
| `unexplained_hours` | `-57.56` |
| `explained_share_pct` | `0.75` |
| `unexplained_share_pct` | `99.25` |
| `n_hi` | `724` |
| `n_lo` | `721` |
| `note` | Covariates are month fixed effects only; all within-year seasonality is contr… |


![fig3_borough_trajectories](../../artifacts/figures/figure-3-borough-trajectories.png)


---

*Auto-generated by `jellycell export tearsheet notebooks/03_equity_and_inequality.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
