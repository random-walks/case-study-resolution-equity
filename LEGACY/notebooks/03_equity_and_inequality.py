# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 03 — Equity & inequality
#
# Three complementary tools on the same 24-month panel:
#
# 1. **Two-way fixed effects regression** (district + month FE, clustered
#    SE) — does complaint volume predict resolution time after absorbing
#    district + temporal heterogeneity?
# 2. **Theil T index** — decomposes inequality in complaint rates into
#    between- vs. within-borough components.
# 3. **Oaxaca-Blinder decomposition** — splits high- vs. low-income
#    districts; explains the resolution-time gap.

# %% tags=["jc.load", "name=joined_panel"]
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_demographics, load_or_build_panel

panel = load_or_build_panel()
demo = load_demographics()
units = panel.index.get_level_values("unit_id").unique()

panel = panel.copy()
panel["log_complaints"] = np.log1p(panel["complaint_count"])

unit_lvl = panel.index.get_level_values(0)
period_lvl = pd.DatetimeIndex(pd.to_datetime(panel.index.get_level_values(1).astype(str)))
panel.index = pd.MultiIndex.from_arrays([unit_lvl, period_lvl], names=panel.index.names)

shared = sorted(set(units) & set(demo.index))
print(f"  panel: {panel.shape[0]:,} obs across {len(units)} units")
print(f"  demographics matched: {len(shared)} / {len(units)}")

# %% tags=["jc.step", "name=panel_ols", "deps=joined_panel"]
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import jellycell.api as jc
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_demographics, load_or_build_panel

panel = load_or_build_panel()
demo = load_demographics()
units = panel.index.get_level_values("unit_id").unique()
panel = panel.copy()
panel["log_complaints"] = np.log1p(panel["complaint_count"])
unit_lvl = panel.index.get_level_values(0)
period_lvl = pd.DatetimeIndex(pd.to_datetime(panel.index.get_level_values(1).astype(str)))
panel.index = pd.MultiIndex.from_arrays([unit_lvl, period_lvl], names=panel.index.names)
shared = sorted(set(units) & set(demo.index))
panel_demo = panel[panel.index.get_level_values(0).isin(shared)].copy()
panel_demo = panel_demo.join(demo, on="unit_id", rsuffix="_demo")

from linearmodels.panel import PanelOLS
y = panel_demo["median_resolution_days"].dropna()
x = panel_demo.loc[y.index, ["log_complaints"]]
model = PanelOLS(y, x, entity_effects=True, time_effects=True)
result = model.fit(cov_type="clustered", cluster_entity=True)

ols_table = pd.DataFrame(
    {
        "coef": result.params.astype(float),
        "se": result.std_errors.astype(float),
        "t": result.tstats.astype(float),
        "p": result.pvalues.astype(float),
    }
).reset_index().rename(columns={"index": "variable"})
jc.table(
    ols_table,
    name="panel_ols_coefficients",
    caption="Two-way FE: median_resolution_days ~ log_complaints (clustered SE)",
)
print(f"\n  N={int(result.nobs)}, R² = {float(result.rsquared):.4f}")
print(ols_table.to_string(index=False))

jc.save(
    {
        "n_observations": int(result.nobs),
        "n_entities": int(result.entity_info.total),
        "n_periods": int(result.time_info.total),
        "r_squared": round(float(result.rsquared), 4),
        "log_complaints_coef": round(float(result.params["log_complaints"]), 4),
        "log_complaints_p": round(float(result.pvalues["log_complaints"]), 4),
    },
    "artifacts/panel_ols_summary.json",
    caption="Two-way FE regression summary",
)

# %% tags=["jc.step", "name=theil_index", "deps=joined_panel"]
import sys
from pathlib import Path
import jellycell.api as jc
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_demographics, load_or_build_panel
from nyc311.stats import theil_index

panel = load_or_build_panel()
demo = load_demographics()
unit_totals = panel.groupby("unit_id")["complaint_count"].sum()
unit_pop = demo["population"]
shared = sorted(set(unit_totals.index) & set(unit_pop.index))
complaint_rates = {uid: float(unit_totals[uid]) for uid in shared}
populations = {uid: max(int(unit_pop[uid]), 1) for uid in shared}
borough_map = {
    uid: " ".join(uid.split()[:-1]) if " " in uid else uid for uid in shared
}

theil = theil_index(values=complaint_rates, populations=populations, groups=borough_map)
total_nz = max(theil.total, 1e-10)
theil_summary = {
    "total_T": round(float(theil.total), 4),
    "between_group": round(float(theil.between_group), 4),
    "within_group": round(float(theil.within_group), 4),
    "between_pct": round(theil.between_group / total_nz * 100, 1),
    "within_pct": round(theil.within_group / total_nz * 100, 1),
    "n_units": int(theil.n_units),
}
jc.save(theil_summary, "artifacts/theil_summary.json", caption="Theil T inequality decomposition")
for k, v in theil_summary.items():
    print(f"  {k}: {v}")

# %% tags=["jc.step", "name=oaxaca_blinder", "deps=joined_panel"]
import sys
from pathlib import Path
import jellycell.api as jc
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_demographics, load_or_build_panel
from nyc311.stats import oaxaca_blinder_decomposition

panel = load_or_build_panel()
demo = load_demographics()
units = panel.index.get_level_values("unit_id").unique()
panel = panel.copy()
panel["log_complaints"] = np.log1p(panel["complaint_count"])
unit_lvl = panel.index.get_level_values(0)
period_lvl = pd.DatetimeIndex(pd.to_datetime(panel.index.get_level_values(1).astype(str)))
panel.index = pd.MultiIndex.from_arrays([unit_lvl, period_lvl], names=panel.index.names)
shared = sorted(set(units) & set(demo.index))
panel_demo = panel[panel.index.get_level_values(0).isin(shared)].copy()
panel_demo = panel_demo.join(demo, on="unit_id", rsuffix="_demo")

unit_means = (
    panel_demo.reset_index()
    .groupby("unit_id")
    .agg(
        median_resolution_days=("median_resolution_days", "mean"),
        log_complaints=("log_complaints", "mean"),
        pct_nonwhite=("pct_nonwhite", "first"),
        pct_renter=("pct_renter", "first"),
        log_median_income=("log_median_income", "first"),
    )
    .dropna()
)
income_median = unit_means["log_median_income"].median()
group_a = unit_means[unit_means["log_median_income"] < income_median]
group_b = unit_means[unit_means["log_median_income"] >= income_median]

if len(group_a) >= 2 and len(group_b) >= 2:
    ob = oaxaca_blinder_decomposition(
        group_a=group_a,
        group_b=group_b,
        outcome="median_resolution_days",
        regressors=("log_complaints", "pct_nonwhite", "pct_renter"),
    )
    total_nz = max(abs(ob.total_gap), 1e-10)
    ob_summary = {
        "n_low_income": int(ob.n_group_a),
        "n_high_income": int(ob.n_group_b),
        "low_income_mean_resolution_days": round(float(ob.mean_group_a), 2),
        "high_income_mean_resolution_days": round(float(ob.mean_group_b), 2),
        "total_gap": round(float(ob.total_gap), 3),
        "explained": round(float(ob.explained), 3),
        "unexplained": round(float(ob.unexplained), 3),
        "explained_pct": round(ob.explained / total_nz * 100, 1),
        "unexplained_pct": round(ob.unexplained / total_nz * 100, 1),
    }
    jc.save(ob_summary, "artifacts/oaxaca_blinder.json", caption="Oaxaca-Blinder: low-income vs high-income districts")
    for k, v in ob_summary.items():
        print(f"  {k}: {v}")
else:
    print("  insufficient groups for Oaxaca-Blinder")

# %% [markdown]
# **Continue to** [`04_spatial_analysis.py`](04_spatial_analysis.py)
# — Moran's I + LISA cluster typing.
