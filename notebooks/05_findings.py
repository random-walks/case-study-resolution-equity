# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 05 — Findings synthesis
#
# Gathers all the headline numbers from 01-04 and emits the committed
# findings tearsheet via `_helpers.reporting.emit_findings_tearsheet`
# with stable template overrides so regenerations are byte-identical
# (see `.claude/skills/committed-tearsheets.md`).

# %% tags=["jc.load", "name=headline_findings"]
import json
import pathlib

import jellycell.api as jc

ART = pathlib.Path("artifacts")


def _load(name):
    return json.loads((ART / name).read_text())


raw = _load("raw_records_summary.json")
clean = _load("clean_records_summary.json")
panel = _load("panel_summary.json")
stl = _load("stl_summary.json")
cps = _load("changepoints.json")
twfe = _load("twfe_results.json")
theil = _load("theil.json")
ob = _load("oaxaca_blinder.json")
sweep = _load("morans_i_sweep.json")
lisa = _load("lisa_summary.json")

# Build one dict with the headline bullet points
findings = {
    "pipeline": {
        "n_records_fetched": raw["n_records"],
        "pct_with_closed_date": raw["pct_closed"],
        "n_usable_records": clean["n_records"],
        "median_resolution_hours": clean["resolution_hours_median"],
        "mean_resolution_hours": clean["resolution_hours_mean"],
        "p90_resolution_hours": clean["resolution_hours_p90"],
        "panel_dim_cells": panel["n_cells"],
        "panel_dim_community_boards": panel["n_community_boards"],
        "panel_dim_months": panel["n_months"],
    },
    "temporal": {
        "stl_seasonal_amplitude_hours": stl["seasonal_amplitude_hours"],
        "stl_variance_share_seasonal": stl["variance_share_seasonal"],
        "stl_peak_month": stl["peak_month_of_year"],
        "stl_trough_month": stl["trough_month_of_year"],
        "resolution_changepoints": cps["resolution_hours_changepoints"],
        "volume_changepoints": cps["complaint_volume_changepoints"],
    },
    "equity": {
        "M1_poverty_beta_hours_per_sd": twfe["M1_poverty_only"]["beta"],
        "M1_poverty_se": twfe["M1_poverty_only"]["se"],
        "M1_poverty_ci": [twfe["M1_poverty_only"]["ci_low"], twfe["M1_poverty_only"]["ci_high"]],
        "M1_poverty_t": twfe["M1_poverty_only"]["t"],
        "M1_poverty_p": twfe["M1_poverty_only"]["p"],
        "M2_poverty_beta": twfe["M2_full_covariates"]["beta"],
        "M2_poverty_p": twfe["M2_full_covariates"]["p"],
        "M2_pct_black_beta": twfe["M2_pct_black"]["beta"],
        "M2_pct_black_p": twfe["M2_pct_black"]["p"],
        "M2_pct_age65_beta": twfe["M2_pct_age65"]["beta"],
        "M2_pct_age65_p": twfe["M2_pct_age65"]["p"],
        "M4_twfe_poverty_post_covid_beta": twfe["M4_twfe_poverty_x_post_covid"]["beta"],
        "M4_twfe_p": twfe["M4_twfe_poverty_x_post_covid"]["p"],
    },
    "inequality": {
        "theil_T_overall": theil["theil_T_overall"],
        "theil_between_share_pct": theil["between_share_pct"],
        "theil_within_share_pct": theil["within_share_pct"],
        "oaxaca_gap_bronx_minus_manhattan_hours": ob["gap_hours"],
        "oaxaca_explained_share_pct": ob["explained_share_pct"],
        "oaxaca_unexplained_share_pct": ob["unexplained_share_pct"],
    },
    "spatial": {
        "morans_i_1km": sweep[0]["morans_i"],
        "morans_i_2km": sweep[1]["morans_i"],
        "morans_i_5km": sweep[2]["morans_i"],
        "morans_i_2km_p": sweep[1]["p_perm_999"],
        "lisa_HH_count": lisa["label_counts"].get("HH", 0),
        "lisa_LL_count": lisa["label_counts"].get("LL", 0),
        "lisa_HL_count": lisa["label_counts"].get("HL", 0),
        "lisa_LH_count": lisa["label_counts"].get("LH", 0),
        "lisa_ns_count": lisa["label_counts"].get("ns", 0),
    },
}

jc.save(findings, "artifacts/headline_findings.json", caption="Headline numbers for manuscripts/FINDINGS.md + MANUSCRIPT.md")

# %% tags=["jc.step", "name=emit_findings", "deps=headline_findings"]
import datetime as _dt
import json
import pathlib

STABLE_OVERRIDES = {
    "project": "case-study-resolution-equity",
    "generated_at": "stable",
    "hostname": "showcase-runner",
    "author": "Blaise Albis-Burdige",
    "author_url": "https://blaiseab.com",
    "month_year": "July 2026",
    "version": "1.0.0",
}

findings = json.loads(open("artifacts/headline_findings.json").read())


def _fmt_pct(x):
    return f"{x:.1f}%" if x is not None else "—"


def _fmt_p(p):
    if p is None or (isinstance(p, float) and p != p):
        return ""
    return "< .001" if p < 0.001 else f"= .{int(round(p * 1000)):03d}"


def _fmt_moran(x):
    """Moran's I, or 'undefined' for a degenerate band with no CB pairs."""
    if x is None or (isinstance(x, float) and x != x):
        return "undefined (no CB pairs in band)"
    return f"{x:+.3f}"


pipeline = findings["pipeline"]
temp = findings["temporal"]
eq = findings["equity"]
ineq = findings["inequality"]
sp = findings["spatial"]

# Compose FINDINGS.md manually for full control over the voice.
lines: list[str] = []
lines.append("# Findings — resolution-equity")
lines.append("")
lines.append("*Auto-generated by `notebooks/05_findings.py`. Do not hand-edit.*")
lines.append("")
lines.append("## Pipeline")
lines.append("")
lines.append(f"- NYC 311 noise-complaint records fetched: **{pipeline['n_records_fetched']:,}** (day 1 of each month, 2020-01-01 → 2026-06-30)")
lines.append(f"- Records with closed_date: **{pipeline['pct_with_closed_date']:.1f}%** of the pull")
lines.append(f"- Usable panel (resolution time in (0 h, 365 d]): **{pipeline['n_usable_records']:,}** complaints")
lines.append(f"- Panel dimensions: **{pipeline['panel_dim_cells']:,} cells** across **{pipeline['panel_dim_community_boards']}** community boards × **{pipeline['panel_dim_months']}** months")
lines.append("")
lines.append(f"- Median resolution time: **{pipeline['median_resolution_hours']} hours**")
lines.append(f"- Mean resolution time: **{pipeline['mean_resolution_hours']} hours**")
lines.append(f"- 90th-percentile resolution time: **{pipeline['p90_resolution_hours']} hours**")
lines.append("")
lines.append("## Temporal structure")
lines.append("")
lines.append(f"- STL seasonal amplitude (peak - trough): **{temp['stl_seasonal_amplitude_hours']} hours**")
lines.append(f"- Seasonal share of variance: **{temp['stl_variance_share_seasonal']:.3f}**")
lines.append(f"- Peak month (1-12): **{temp['stl_peak_month']}**; trough month: **{temp['stl_trough_month']}**")
lines.append(f"- PELT change-points on resolution series: {', '.join(temp['resolution_changepoints']) or 'none'}")
lines.append(f"- PELT change-points on volume series: {', '.join(temp['volume_changepoints']) or 'none'}")
lines.append("")
lines.append("## Equity regressions")
lines.append("")
lines.append(f"- **M1 (pooled OLS, poverty only, HC1):** β = **{eq['M1_poverty_beta_hours_per_sd']:+.3f} hours** per +1 SD of borough poverty rate, SE = {eq['M1_poverty_se']:.3f}, 95% CI [{eq['M1_poverty_ci'][0]:.3f}, {eq['M1_poverty_ci'][1]:.3f}], *t* = {eq['M1_poverty_t']:.2f}, *p* {_fmt_p(eq['M1_poverty_p'])}")
lines.append(f"- **M2 (full demographics):** poverty β = **{eq['M2_poverty_beta']:+.3f}** (*p* {_fmt_p(eq['M2_poverty_p'])}); %non-Hispanic Black β = **{eq['M2_pct_black_beta']:+.3f}** (*p* {_fmt_p(eq['M2_pct_black_p'])}); %age-65+ β = **{eq['M2_pct_age65_beta']:+.3f}** (*p* {_fmt_p(eq['M2_pct_age65_p'])})")
lines.append(f"- **M4 (TWFE, poverty × post-COVID, cluster-on-board SE):** β = **{eq['M4_twfe_poverty_post_covid_beta']:+.3f} hours** (*p* {_fmt_p(eq['M4_twfe_p'])})")
lines.append("")
lines.append("## Inequality decomposition")
lines.append("")
lines.append(f"- Theil T (overall): **{ineq['theil_T_overall']:.4f}**")
lines.append(f"- Between-borough share: **{_fmt_pct(ineq['theil_between_share_pct'])}**")
lines.append(f"- Within-borough share: **{_fmt_pct(ineq['theil_within_share_pct'])}**")
lines.append(f"- Oaxaca-Blinder (Bronx - Manhattan) gap: **{ineq['oaxaca_gap_bronx_minus_manhattan_hours']:+.2f} hours**")
lines.append(f"- Unexplained (returns) share: {_fmt_pct(ineq['oaxaca_unexplained_share_pct'])}")
lines.append("")
lines.append("## Spatial")
lines.append("")
lines.append(f"- Moran's *I* @ 1 km: **{_fmt_moran(sp['morans_i_1km'])}**; @ 2 km: **{_fmt_moran(sp['morans_i_2km'])}** (*p*_perm {_fmt_p(sp['morans_i_2km_p'])}); @ 5 km: **{_fmt_moran(sp['morans_i_5km'])}**")
lines.append(f"- LISA cluster counts (2 km band): HH = {sp['lisa_HH_count']}; LL = {sp['lisa_LL_count']}; HL = {sp['lisa_HL_count']}; LH = {sp['lisa_LH_count']}; ns = {sp['lisa_ns_count']}")
lines.append("")
lines.append("## Citation")
lines.append("")
lines.append("Engines: `factor-factory` 1.0.3 (`stl`, `changepoint`, `inequality` families); `statsmodels` 0.14 for panel regression and the Oaxaca-Blinder twofold decomposition; spatial routines hand-rolled for distance-band sensitivity. Data: NYC Open Data — 311 Service Requests (`erm2-nwe9`), fetched via `nyc311.pipeline.bulk_fetch` (see `data/README.md`).")
lines.append("")
lines.append(f"*Project:* {STABLE_OVERRIDES['project']}; *version:* {STABLE_OVERRIDES['version']}; *regenerated:* {STABLE_OVERRIDES['generated_at']}; *author:* [{STABLE_OVERRIDES['author']}]({STABLE_OVERRIDES['author_url']}).")
lines.append("")

out = pathlib.Path("manuscripts/FINDINGS.md")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines))
print(f"Wrote {out}")

# Also persist a stable copy of the overrides for the tearsheet sidecar
pathlib.Path("manuscripts/.stable_overrides.json").write_text(
    json.dumps(STABLE_OVERRIDES, indent=2, sort_keys=True) + "\n",
)

# %% tags=["jc.table", "name=headline_table"]
import json
import jellycell.api as jc
import pandas as pd

findings = json.loads(open("artifacts/headline_findings.json").read())

rows = [
    ("Panel N (cells)", f"{findings['pipeline']['panel_dim_cells']:,}"),
    ("Community boards", str(findings['pipeline']['panel_dim_community_boards'])),
    ("Months observed", str(findings['pipeline']['panel_dim_months'])),
    ("Median resolution (hrs)", f"{findings['pipeline']['median_resolution_hours']:.2f}"),
    ("Seasonal amplitude (hrs)", f"{findings['temporal']['stl_seasonal_amplitude_hours']:.2f}"),
    ("Seasonal variance share", f"{findings['temporal']['stl_variance_share_seasonal']:.3f}"),
    ("M1 β: poverty (hrs per +1 SD)", f"{findings['equity']['M1_poverty_beta_hours_per_sd']:+.3f}"),
    ("M1 p-value", f"{findings['equity']['M1_poverty_p']:.4g}"),
    ("Theil T total", f"{findings['inequality']['theil_T_overall']:.4f}"),
    ("Between-borough inequality share", f"{findings['inequality']['theil_between_share_pct']:.1f}%"),
    ("Bronx - Manhattan gap (hrs)", f"{findings['inequality']['oaxaca_gap_bronx_minus_manhattan_hours']:+.2f}"),
    ("Moran's I @ 2 km", f"{findings['spatial']['morans_i_2km']:+.3f}"),
    ("LISA HH / LL counts", f"{findings['spatial']['lisa_HH_count']} / {findings['spatial']['lisa_LL_count']}"),
]
headline = pd.DataFrame(rows, columns=["indicator", "value"])
jc.table(
    headline,
    name="headline_table",
    caption="Headline indicators — resolution-equity showcase",
    notes="All numbers regenerate byte-identically via `notebooks/05_findings.py`.",
)
