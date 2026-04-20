# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 05 — Equity gap factor + findings synthesis
#
# Per-district resolution-time ratio vs. citywide median; export the
# headline tables that drive `manuscripts/FINDINGS.md`.

# %% tags=["jc.load", "name=panel"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel

panel = load_or_build_panel()
print(f"  panel: {panel.shape[0]:,} obs")

# %% tags=["jc.step", "name=equity_gap", "deps=panel"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel

panel = load_or_build_panel()
city_median = float(panel["median_resolution_days"].median())
print(f"  citywide median resolution: {city_median:.2f} days")

unit_res = panel.groupby("unit_id")["median_resolution_days"].median().dropna()
egf = (unit_res / city_median).sort_values(ascending=False)
egf_df = egf.reset_index()
egf_df.columns = ["unit_id", "equity_gap_factor"]
egf_df["equity_gap_factor"] = egf_df["equity_gap_factor"].round(3)

jc.table(
    egf_df.head(10),
    name="slowest_resolving_districts",
    caption="Top 10 slowest-resolving districts (EGF > 1.0 = slower than citywide median)",
)
jc.table(
    egf_df.tail(10),
    name="fastest_resolving_districts",
    caption="Top 10 fastest-resolving districts (EGF < 1.0 = faster than citywide median)",
)
jc.save(
    {
        "citywide_median_days": round(city_median, 2),
        "n_districts": int(len(egf)),
        "max_egf": round(float(egf.max()), 3),
        "min_egf": round(float(egf.min()), 3),
        "slowest_district": str(egf.idxmax()),
        "fastest_district": str(egf.idxmin()),
    },
    "artifacts/equity_gap_summary.json",
    caption="Equity Gap Factor headline numbers",
)
print(f"  EGF range: {egf.min():.3f} ({egf.idxmin()}) → {egf.max():.3f} ({egf.idxmax()})")

# %% tags=["jc.step", "name=findings_table", "deps=equity_gap"]
import json
from pathlib import Path
import jellycell.api as jc

artifacts_dir = Path("artifacts")

def _load(name):
    p = artifacts_dir / name
    return json.loads(p.read_text()) if p.exists() else {}

panel_summary = _load("panel_summary.json")
stl_summary = _load("stl_summary.json")
anomalies = _load("anomalies.json")
ols_summary = _load("panel_ols_summary.json")
theil_summary = _load("theil_summary.json")
oaxaca = _load("oaxaca_blinder.json")
egf_summary = _load("equity_gap_summary.json")

findings = {
    "panel_dimensions": f"{panel_summary.get('n_units')} districts × {panel_summary.get('n_periods')} months",
    "total_complaints": panel_summary.get("total_complaints"),
    "stl_seasonal_amplitude": stl_summary.get("seasonal_amplitude"),
    "stl_peak_month": stl_summary.get("peak_month"),
    "n_anomalies": anomalies.get("n_anomalies"),
    "panel_ols_r_squared": ols_summary.get("r_squared"),
    "panel_ols_log_complaints_coef": ols_summary.get("log_complaints_coef"),
    "theil_T": theil_summary.get("total_T"),
    "theil_between_pct": theil_summary.get("between_pct"),
    "theil_within_pct": theil_summary.get("within_pct"),
    "oaxaca_explained_pct": oaxaca.get("explained_pct"),
    "oaxaca_unexplained_pct": oaxaca.get("unexplained_pct"),
    "egf_range": [egf_summary.get("min_egf"), egf_summary.get("max_egf")],
    "egf_slowest": egf_summary.get("slowest_district"),
    "egf_fastest": egf_summary.get("fastest_district"),
}
jc.save(findings, "artifacts/headline_findings.json", caption="Headline findings — full pipeline summary")
print("\n  Headline findings:")
for k, v in findings.items():
    print(f"    {k}: {v}")

# %% [markdown]
# Headline findings now feed `manuscripts/FINDINGS.md` (regenerated
# alongside this notebook). Methodology + reviewer notes live in
# [`manuscripts/METHODOLOGY.md`](../manuscripts/METHODOLOGY.md) and
# [`manuscripts/REVIEWER_NOTES.md`](../manuscripts/REVIEWER_NOTES.md).
