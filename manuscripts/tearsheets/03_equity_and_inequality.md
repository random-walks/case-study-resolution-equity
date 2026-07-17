# 03 — Equity and inequality decomposition

> **Tearsheet** for [`notebooks/03_equity_and_inequality.py`](../../notebooks/03_equity_and_inequality.py) · [HTML report](../../site/03_equity_and_inequality.html) · last run `2026-07-17T14:24:50+00:00`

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
| `n_cells` | `4559` |
| `outcome_mean_hours` | `35.32` |
| `outcome_sd_hours` | `185.8` |
| `outcome_median_hours` | `5.76` |


**Four-model OLS/TWFE equity regressions; HC1 in M1-M3, cluster-on-board in M4.**

| field | value |
| --- | --- |
| `M1_poverty_only.beta` | `-12.65` |
| `M1_poverty_only.se` | `1.954` |
| `M1_poverty_only.t` | `-6.476` |
| `M1_poverty_only.p` | `9.402e-11` |
| `M1_poverty_only.ci_low` | `-16.48` |
| `M1_poverty_only.ci_high` | `-8.823` |
| `M1_poverty_only.r2` | `0.004638` |
| `M1_poverty_only.n` | `4559` |
| `M1_poverty_only.df_resid` | `4557` |
| `M2_full_covariates.beta` | `49.38` |
| `M2_full_covariates.se` | `17.28` |
| `M2_full_covariates.t` | `2.858` |
| `M2_full_covariates.p` | `0.004269` |
| `M2_full_covariates.ci_low` | `15.51` |
| `M2_full_covariates.ci_high` | `83.26` |
| `M2_full_covariates.r2` | `0.011` |
| `M2_full_covariates.n` | `4559` |
| `M2_full_covariates.df_resid` | `4555` |
| `M3_plus_month_fe.beta` | `48.55` |
| `M3_plus_month_fe.se` | `17.03` |
| `M3_plus_month_fe.t` | `2.851` |
| `M3_plus_month_fe.p` | `0.004362` |
| `M3_plus_month_fe.ci_low` | `15.17` |
| `M3_plus_month_fe.ci_high` | `81.93` |
| `M3_plus_month_fe.r2` | `0.06355` |
| `M3_plus_month_fe.n` | `4559` |
| `M3_plus_month_fe.df_resid` | `4478` |
| `M4_twfe_poverty_x_post_covid.beta` | `-7.248` |
| `M4_twfe_poverty_x_post_covid.se` | `9.092` |
| `M4_twfe_poverty_x_post_covid.t` | `-0.7972` |
| `M4_twfe_poverty_x_post_covid.p` | `0.4254` |
| `M4_twfe_poverty_x_post_covid.ci_low` | `-25.07` |
| `M4_twfe_poverty_x_post_covid.ci_high` | `10.57` |
| `M4_twfe_poverty_x_post_covid.r2` | `0.1728` |
| `M4_twfe_poverty_x_post_covid.n` | `4559` |
| `M4_twfe_poverty_x_post_covid.df_resid` | `4412` |
| `M2_pct_black.beta` | `34.62` |
| `M2_pct_black.se` | `14.69` |
| `M2_pct_black.t` | `2.356` |
| `M2_pct_black.p` | `0.01848` |
| `M2_pct_black.ci_low` | `5.818` |
| `M2_pct_black.ci_high` | `63.42` |
| `M2_pct_black.r2` | `0.011` |
| `M2_pct_black.n` | `4559` |
| `M2_pct_black.df_resid` | `4555` |
| `M2_pct_age65.beta` | `94.93` |
| `M2_pct_age65.se` | `28.82` |
| `M2_pct_age65.t` | `3.294` |
| `M2_pct_age65.p` | `0.0009868` |
| `M2_pct_age65.ci_low` | `38.45` |
| `M2_pct_age65.ci_high` | `151.4` |
| `M2_pct_age65.r2` | `0.011` |
| `M2_pct_age65.n` | `4559` |
| `M2_pct_age65.df_resid` | `4555` |


**Theil T decomposition: between- vs within-borough inequality in resolution hours**

| field | value |
| --- | --- |
| `theil_T_overall` | `2.088` |
| `theil_T_between_borough` | `0.1812` |
| `theil_T_within_borough` | `1.907` |
| `between_share_pct` | `8.68` |
| `within_share_pct` | `91.32` |
| `group_theil_T.BRONX` | `0.9693` |
| `group_theil_T.BROOKLYN` | `2.006` |
| `group_theil_T.MANHATTAN` | `1.662` |
| `group_theil_T.QUEENS` | `2.472` |
| `group_theil_T.STATEN ISLAND` | `1.808` |
| `engine` | factor_factory.engines.inequality.TheilEngine (math reproduced inline because… |


**Oaxaca-Blinder decomposition (Manhattan vs Bronx) on seasonality-controlled gap**

| field | value |
| --- | --- |
| `group_hi` | MANHATTAN |
| `group_lo` | BRONX |
| `mean_hi_hours` | `73.24` |
| `mean_lo_hours` | `8.63` |
| `gap_hours` | `-64.62` |
| `explained_hours` | `0.33` |
| `unexplained_hours` | `-64.95` |
| `explained_share_pct` | `-0.51` |
| `unexplained_share_pct` | `100.5` |
| `n_hi` | `941` |
| `n_lo` | `940` |
| `note` | Covariates are month fixed effects only; all within-year seasonality is contr… |


![fig3_borough_trajectories](../../artifacts/figures/figure-3-borough-trajectories.png)


---

*Auto-generated by `jellycell export tearsheet notebooks/03_equity_and_inequality.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
