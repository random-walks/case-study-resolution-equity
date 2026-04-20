# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 01 — Load & explore
#
# Bootstraps the panel from the vendored Jan 2024 Noise sample +
# loads ACS 2022 demographics. Subsequent notebooks consume the
# resulting `panel.parquet`. See [`data/README.md`](../data/README.md)
# for the data plan and the live-fetch escape hatch
# (`RESOLUTION_EQUITY_LIVE_FETCH=1`).

# %% tags=["jc.load", "name=panel"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd

sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel, load_demographics

panel = load_or_build_panel()
demo = load_demographics()
print(f"panel: {panel.shape[0]:,} rows × {panel.shape[1]} cols")
print(f"  districts: {panel.index.get_level_values('unit_id').nunique()}")
print(f"  periods: {panel.index.get_level_values('period').nunique()}")
print(f"demographics: {demo.shape[0]} districts")

# %% tags=["jc.step", "name=panel_summary", "deps=panel"]
import jellycell.api as jc
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel, load_demographics

panel = load_or_build_panel()
demo = load_demographics()
units = panel.index.get_level_values("unit_id")
periods = panel.index.get_level_values("period")
summary = {
    "n_units": int(units.nunique()),
    "n_periods": int(periods.nunique()),
    "n_observations": int(len(panel)),
    "period_start": str(periods.min())[:10],
    "period_end": str(periods.max())[:10],
    "total_complaints": int(panel["complaint_count"].sum()),
    "mean_complaints_per_district_month": round(float(panel["complaint_count"].mean()), 1),
    "median_resolution_days": round(float(panel["median_resolution_days"].dropna().median()), 1),
    "mean_resolution_rate": round(float(panel["resolution_rate"].mean()), 3),
    "demographics_units_matched": int(len(set(units) & set(demo.index))),
}
jc.save(summary, "artifacts/panel_summary.json", caption="Panel summary statistics")
for k, v in summary.items():
    print(f"  {k}: {v}")

# %% tags=["jc.step", "name=top_districts", "deps=panel"]
import jellycell.api as jc
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel

panel = load_or_build_panel()
unit_totals = (
    panel.groupby("unit_id")["complaint_count"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .rename(columns={"complaint_count": "total_complaints_24mo"})
)
jc.table(unit_totals, name="top_10_districts", caption="Top 10 districts by total complaint volume (24 months)")
print(unit_totals.to_string(index=False))

# %% tags=["jc.step", "name=demographics_preview", "deps=panel"]
import jellycell.api as jc
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_demographics

demo = load_demographics()
demo_preview = demo.head(10).reset_index()
jc.table(demo_preview, name="demographics_preview", caption="ACS 2022 demographics — first 10 districts")
print(demo_preview.to_string(index=False))

# %% [markdown]
# **Continue to** [`02_temporal_analysis.py`](02_temporal_analysis.py)
# — STL decomposition + anomaly detection + changepoint detection.
