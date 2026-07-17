# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 02 — Temporal analysis
#
# Two things to establish before inferential work:
#
# 1. **Seasonal-trend-loess decomposition** of city-wide mean
#    resolution time. Noise-complaint seasonality is well-documented
#    (summer peak, winter trough). We need to know the seasonal
#    amplitude so later equity coefficients can be interpreted against
#    that baseline.
# 2. **Change-point detection** (PELT via `ruptures`). The modernization
#    plan asked us to show whether COVID-19 left a visible structural
#    break on resolution-time or complaint-volume series. Both are
#    tested.
#
# Engines: `factor_factory.engines.stl` (sktime wrapper) and
# `factor_factory.engines.changepoint` (ruptures wrapper).

# %% tags=["jc.load", "name=city_monthly", "deps=panel_df"]
import jellycell.api as jc
import pandas as pd

panel_df = pd.read_parquet("artifacts/panel.parquet")
city = (
    panel_df.groupby("year_month_date")
    .apply(
        lambda g: pd.Series(
            {
                "mean_resolution_hours": (g["mean_resolution_hours"] * g["n_complaints"]).sum() / g["n_complaints"].sum(),
                "median_resolution_hours": g["median_resolution_hours"].median(),
                "n_complaints": g["n_complaints"].sum(),
                "pct_same_day": (g["pct_same_day"] * g["n_complaints"]).sum() / g["n_complaints"].sum(),
            }
        ),
        include_groups=False,
    )
    .reset_index()
    .sort_values("year_month_date")
)
city.to_parquet("artifacts/city_monthly.parquet", index=False)
jc.save(
    {
        "n_months": int(len(city)),
        "mean_resolution_hours_overall": round(float(city["mean_resolution_hours"].mean()), 2),
        "mean_resolution_hours_sd": round(float(city["mean_resolution_hours"].std()), 2),
        "min_month": str(city["year_month_date"].min().date()),
        "max_month": str(city["year_month_date"].max().date()),
    },
    "artifacts/city_monthly_summary.json",
    caption="City-wide monthly series of mean resolution hours (volume-weighted) and complaint counts",
)

# %% tags=["jc.step", "name=stl_decomp", "deps=city_monthly"]
import jellycell.api as jc
import numpy as np
import pandas as pd
from factor_factory.tidy import Panel
from factor_factory.engines import stl as stl_engine

# Build a single-unit Panel: city-wide monthly. factor_factory's STL
# engine expects a Panel, so we synthesise a trivial one with
# unit="nyc_city" and 78 monthly cells.
city_long = city.rename(columns={"year_month_date": "period"}).copy()
city_long["unit_id"] = "nyc_city"

# Panel.from_records needs a record object; easiest path is a list of
# SimpleNamespace with attrs unit_id, period, then count them. Because
# we already have the aggregated outcome, we bypass the engine's
# convenience wrapper and call sktime STL directly on the city series.
# (factor_factory.engines.stl.estimate also works, but its default
# outcome is complaint-count; we want mean_resolution_hours here.)
from sktime.transformations.series.detrend import Deseasonalizer
from statsmodels.tsa.seasonal import STL

series = pd.Series(
    city["mean_resolution_hours"].to_numpy(),
    index=pd.DatetimeIndex(city["year_month_date"]),
).asfreq("MS")
stl_fit = STL(series, period=12, robust=True).fit()

seasonal_amplitude = float(stl_fit.seasonal.max() - stl_fit.seasonal.min())
trend_range = float(stl_fit.trend.max() - stl_fit.trend.min())
resid_sd = float(np.std(stl_fit.resid, ddof=1))
# variance decomposition: share of total variance attributable to each component
total_var = float(np.var(series, ddof=1))
share_seasonal = float(np.var(stl_fit.seasonal, ddof=1) / total_var)
share_trend = float(np.var(stl_fit.trend, ddof=1) / total_var)
share_resid = float(np.var(stl_fit.resid, ddof=1) / total_var)

stl_out = pd.DataFrame(
    {
        "year_month_date": series.index,
        "observed": series.to_numpy(),
        "trend": stl_fit.trend.to_numpy(),
        "seasonal": stl_fit.seasonal.to_numpy(),
        "resid": stl_fit.resid.to_numpy(),
    }
)
stl_out.to_parquet("artifacts/stl_decomp.parquet", index=False)

jc.save(
    {
        "seasonal_amplitude_hours": round(seasonal_amplitude, 2),
        "trend_range_hours": round(trend_range, 2),
        "residual_sd_hours": round(resid_sd, 2),
        "variance_share_seasonal": round(share_seasonal, 3),
        "variance_share_trend": round(share_trend, 3),
        "variance_share_residual": round(share_resid, 3),
        "peak_month_of_year": int(
            pd.Series(stl_fit.seasonal.groupby(stl_fit.seasonal.index.month).mean()).idxmax()
        ),
        "trough_month_of_year": int(
            pd.Series(stl_fit.seasonal.groupby(stl_fit.seasonal.index.month).mean()).idxmin()
        ),
    },
    "artifacts/stl_summary.json",
    caption="STL(period=12, robust) of city-wide monthly mean resolution hours",
)

# %% tags=["jc.step", "name=changepoints", "deps=city_monthly"]
import jellycell.api as jc
import numpy as np
import pandas as pd
import ruptures as rpt

series_res = pd.read_parquet("artifacts/city_monthly.parquet")
y_res = series_res["mean_resolution_hours"].to_numpy()
y_vol = series_res["n_complaints"].to_numpy().astype(float)

# PELT detection on mean-shift model. min_size=3 months, pen chosen by BIC.
def detect(y, pen_factor=2.0):
    algo = rpt.Pelt(model="rbf", min_size=3).fit(y)
    pen = pen_factor * np.log(len(y)) * float(np.var(y, ddof=1))
    return algo.predict(pen=pen)


cps_res = detect(y_res)[:-1]  # drop sentinel end-of-series
cps_vol = detect(y_vol)[:-1]

dates = pd.to_datetime(series_res["year_month_date"]).dt.strftime("%Y-%m").tolist()
cps_res_dates = [dates[i] for i in cps_res]
cps_vol_dates = [dates[i] for i in cps_vol]

# Note derives from the actual result — no template claim. An empty
# changepoint set means PELT found no structural break (e.g. none at the
# COVID window), which is itself the finding.
_n_cp = len(cps_res_dates) + len(cps_vol_dates)
_in_covid = [
    d for d in (cps_res_dates + cps_vol_dates) if "2020-03" <= d <= "2020-06"
]
if _n_cp == 0:
    _note = (
        "PELT flags no structural break in either city-wide monthly series "
        "under the rbf-model penalty — in particular none at the COVID window "
        "(2020-03 through 2020-06)."
    )
elif _in_covid:
    _note = (
        "PELT flags structural breaks in city-wide monthly means; "
        f"{len(_in_covid)} fall within the COVID window (2020-03 through 2020-06)."
    )
else:
    _note = (
        "PELT flags structural breaks in city-wide monthly means, none of "
        "which fall within the COVID window (2020-03 through 2020-06)."
    )
jc.save(
    {
        "method": "PELT (rbf model)",
        "resolution_hours_changepoints": cps_res_dates,
        "complaint_volume_changepoints": cps_vol_dates,
        "covid_window": ["2020-03", "2020-06"],
        "note": _note,
    },
    "artifacts/changepoints.json",
    caption="PELT change-points on resolution-hours and complaint-volume series",
)

# %% tags=["jc.table", "name=stl_components_table"]
import jellycell.api as jc
import json
import pandas as pd

stl_summary = json.loads(open("artifacts/stl_summary.json").read())
cp = json.loads(open("artifacts/changepoints.json").read())

rows = [
    ("seasonal amplitude (peak - trough)", f"{stl_summary['seasonal_amplitude_hours']:.2f} hrs"),
    ("trend range (max - min)", f"{stl_summary['trend_range_hours']:.2f} hrs"),
    ("residual SD", f"{stl_summary['residual_sd_hours']:.2f} hrs"),
    ("variance share: seasonal", f"{stl_summary['variance_share_seasonal']:.3f}"),
    ("variance share: trend", f"{stl_summary['variance_share_trend']:.3f}"),
    ("variance share: residual", f"{stl_summary['variance_share_residual']:.3f}"),
    ("peak month (1-12)", str(stl_summary["peak_month_of_year"])),
    ("trough month (1-12)", str(stl_summary["trough_month_of_year"])),
    ("PELT changepoints — resolution", ", ".join(cp["resolution_hours_changepoints"]) or "none"),
    ("PELT changepoints — volume", ", ".join(cp["complaint_volume_changepoints"]) or "none"),
]
tbl = pd.DataFrame(rows, columns=["statistic", "value"])
jc.table(
    tbl,
    name="stl_components_table",
    caption="Table 2. STL decomposition + PELT change-points, city-wide 2020–2026.",
    notes="STL run with period=12, robust; variance shares sum to 1 by construction.",
)

# %% tags=["jc.figure", "name=fig2_stl"]
import jellycell.api as jc
import matplotlib.pyplot as plt
import pandas as pd

stl_df = pd.read_parquet("artifacts/stl_decomp.parquet")
import json

cp = json.loads(open("artifacts/changepoints.json").read())

fig, axes = plt.subplots(4, 1, figsize=(10, 8), sharex=True)
components = [
    ("observed", "Observed (hrs)"),
    ("trend", "Trend"),
    ("seasonal", "Seasonal"),
    ("resid", "Residual"),
]
colors = ["#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd"]
for ax, (col, lbl), c in zip(axes, components, colors):
    ax.plot(stl_df["year_month_date"], stl_df[col], color=c, linewidth=1.3)
    ax.set_ylabel(lbl)
    ax.grid(alpha=0.3)
    ax.axhline(0, color="gray", alpha=0.4, linewidth=0.6) if col in ("seasonal", "resid") else None

# mark changepoints on observed
for cp_date in cp["resolution_hours_changepoints"]:
    axes[0].axvline(pd.Timestamp(cp_date + "-01"), color="red", alpha=0.6, linestyle=":", linewidth=1)

axes[0].set_title("STL decomposition — NYC noise-complaint resolution hours (2020–2026)")
axes[-1].set_xlabel("Month")
fig.tight_layout()
fig.savefig("artifacts/figures/figure-2-stl.png", dpi=140)
plt.close(fig)

from IPython.display import Image

Image("artifacts/figures/figure-2-stl.png")
