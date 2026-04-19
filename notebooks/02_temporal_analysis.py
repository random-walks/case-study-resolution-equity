# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 02 — Temporal: STL + anomalies + changepoints
#
# City-wide seasonal decomposition (Cleveland et al. 1990) and
# anomaly detection on STL residuals (z > 2σ). Changepoint detection
# via PELT (Killick et al. 2012).

# %% tags=["jc.load", "name=city_monthly"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel

panel = load_or_build_panel()
city_monthly = panel.groupby("period")["complaint_count"].sum()
city_monthly.index = pd.to_datetime(city_monthly.index)
city_monthly = city_monthly.sort_index()
print(f"  {len(city_monthly)} monthly observations, {city_monthly.iloc[0]:,} → {city_monthly.iloc[-1]:,}")

# %% tags=["jc.step", "name=stl_decomp", "deps=city_monthly"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.stats import seasonal_decompose

panel = load_or_build_panel()
city_monthly = panel.groupby("period")["complaint_count"].sum()
city_monthly.index = pd.to_datetime(city_monthly.index)
city_monthly = city_monthly.sort_index()

stl = seasonal_decompose(city_monthly, period=12)
stl_summary = {
    "trend_min": round(float(stl.trend.min()), 1),
    "trend_max": round(float(stl.trend.max()), 1),
    "seasonal_amplitude": round(float(stl.seasonal.max() - stl.seasonal.min()), 1),
    "residual_std": round(float(stl.residual.std()), 2),
    "peak_month": str(stl.seasonal.idxmax())[:10],
    "trough_month": str(stl.seasonal.idxmin())[:10],
}
jc.save(stl_summary, "artifacts/stl_summary.json", caption="City-wide STL decomposition summary")
for k, v in stl_summary.items():
    print(f"  {k}: {v}")

# %% tags=["jc.figure", "name=stl_decomposition"]
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.stats import seasonal_decompose

panel = load_or_build_panel()
city_monthly = panel.groupby("period")["complaint_count"].sum()
city_monthly.index = pd.to_datetime(city_monthly.index)
city_monthly = city_monthly.sort_index()
stl = seasonal_decompose(city_monthly, period=12)

fig, axes = plt.subplots(4, 1, figsize=(11, 8), sharex=True)
city_monthly.plot(ax=axes[0], title="Observed", color="#1f77b4")
stl.trend.plot(ax=axes[1], title="Trend", color="#ff7f0e")
stl.seasonal.plot(ax=axes[2], title="Seasonal", color="#2ca02c")
stl.residual.plot(ax=axes[3], title="Residual", color="#d62728")
for ax in axes:
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("artifacts/stl_decomposition.png", dpi=110, bbox_inches="tight")
plt.show()

# %% tags=["jc.step", "name=anomalies", "deps=city_monthly"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.stats import detect_stl_anomalies

panel = load_or_build_panel()
city_monthly = panel.groupby("period")["complaint_count"].sum()
city_monthly.index = pd.to_datetime(city_monthly.index)
city_monthly = city_monthly.sort_index()

anomalies = detect_stl_anomalies(city_monthly, period=12, threshold=2.0)
anomaly_records = [
    {"date": str(d)[:10], "z_score": round(float(z), 2)}
    for d, z in zip(anomalies.anomaly_dates, anomalies.anomaly_scores)
]
jc.save(
    {
        "n_anomalies": int(anomalies.n_anomalies),
        "threshold_sigma": float(anomalies.threshold),
        "residual_mean": round(float(anomalies.residual_mean), 2),
        "residual_std": round(float(anomalies.residual_std), 2),
        "anomalies": anomaly_records,
    },
    "artifacts/anomalies.json",
    caption=f"STL anomaly detection — {anomalies.n_anomalies} flagged at |z|>2σ",
)
print(f"  {anomalies.n_anomalies} anomalies (threshold ±{anomalies.threshold}σ)")
for rec in anomaly_records[:5]:
    print(f"    {rec['date']}: z = {rec['z_score']:+.2f}")

# %% tags=["jc.step", "name=changepoints", "deps=city_monthly"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.stats import detect_changepoints

panel = load_or_build_panel()
city_monthly = panel.groupby("period")["complaint_count"].sum()
city_monthly.index = pd.to_datetime(city_monthly.index)
city_monthly = city_monthly.sort_index()

cp = detect_changepoints(city_monthly, method="pelt")
cp_summary = {
    "n_breakpoints": len(cp.breakpoints),
    "n_segments": int(cp.n_segments),
    "penalty": float(cp.penalty) if cp.penalty is not None else None,
    "breakpoint_dates": [str(d)[:10] for d in cp.breakpoint_dates],
}
jc.save(cp_summary, "artifacts/changepoints.json", caption="PELT changepoint detection")
print(f"  {len(cp.breakpoints)} structural breaks; {cp.n_segments} segments")
for d in cp.breakpoint_dates:
    print(f"    break: {str(d)[:10]}")

# %% [markdown]
# **Continue to** [`03_equity_and_inequality.py`](03_equity_and_inequality.py)
# — two-way fixed effects, Theil index, Oaxaca-Blinder.
