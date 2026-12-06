# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 03 — Equity and inequality decomposition
#
# Question: does noise-complaint resolution time differ across NYC
# boroughs, does the gap line up with borough demographics, and what
# drives it?
#
# Four steps:
#
# 1. **Borough-level association.** The only demographic covariates we
#    have are borough-level ACS aggregates, so they take five distinct
#    values. A regression on the ~5,400 community-board × month cells
#    would treat five data points as thousands (pseudo-replication). We
#    therefore aggregate to the five boroughs and report the association
#    descriptively (N = 5), and show what cell-level OLS with SEs
#    clustered on borough (G = 5, t(4) reference) gives for comparison.
# 2. **Theil index decomposition**, nested: between boroughs, between
#    community boards within a borough, and within a board across months.
#    Computed on the board-level pooled means as well, so "within
#    borough" means differences between boards and not month-to-month
#    noise.
# 3. **Agency-mix decomposition** of the Bronx-Manhattan gap. Complaints
#    route to DEP (the bare "Noise" type), EDC ("Noise - Helicopter") or
#    NYPD (every other "Noise - <subtype>" type). A Kitagawa decomposition splits the gap in the
#    mean, and in the share closed within 24 h, into a composition part
#    (different shares of agency / descriptor) and a rate part
#    (different resolution times within the same agency / descriptor).
# 4. Figure 3, borough trajectories.
#
# Every estimate is descriptive. Nothing here is causally identified.

# %% tags=["jc.load", "name=panel_df_eq", "deps=panel_df"]
import jellycell.api as jc
import numpy as np
import pandas as pd

panel_df = pd.read_parquet("artifacts/panel.parquet")
panel_df["poverty_z"] = (panel_df["pct_poverty"] - panel_df["pct_poverty"].mean()) / panel_df["pct_poverty"].std()
panel_df.to_parquet("artifacts/panel_eq.parquet", index=False)
jc.save(
    {
        "n_cells": int(len(panel_df)),
        "cell_mean_of_means_hours": round(float(panel_df["mean_resolution_hours"].mean()), 2),
        "cell_median_of_means_hours": round(float(panel_df["mean_resolution_hours"].median()), 2),
        "n_distinct_poverty_values": int(panel_df["pct_poverty"].nunique()),
    },
    "artifacts/panel_eq_summary.json",
    caption="Panel used for equity analysis; borough covariates take only five distinct values",
)

# %% tags=["jc.step", "name=borough_association", "deps=panel_df_eq"]
import jellycell.api as jc
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

dist_all = pd.read_parquet("artifacts/borough_distribution.parquet")
panel_df = pd.read_parquet("artifacts/panel_eq.parquet")

# (a) Five-borough association. With N = 5 a rank correlation can reach
# p < .05 only if the ranking is perfect, so we report Spearman rho
# with its exact permutation p-value and nothing stronger.
import itertools

assoc = {}
for scope in ("excl_helicopter", "all"):
    dist = dist_all.loc[dist_all["scope"] == scope]
    assoc[scope] = {}
    for outcome in ("mean_hours", "median_hours", "pct_within_24h"):
        x = dist["pct_poverty"].to_numpy()
        y = dist[outcome].to_numpy()
        rho = stats.spearmanr(x, y)[0]
        # exact permutation p (two-sided) over all 120 orderings
        perms = [stats.spearmanr(x, np.array(p))[0] for p in itertools.permutations(y)]
        p_exact = float(np.mean(np.abs(perms) >= abs(rho) - 1e-12))
        assoc[scope][outcome] = {"spearman_rho": round(float(rho), 3), "p_exact": round(p_exact, 3)}

# (b) Cell-level OLS, mean resolution on standardized poverty. HC1 SEs
# (what the earlier version reported) vs SEs clustered on borough with a
# t(G-1) = t(4) reference distribution. Five clusters is far too few for
# reliable cluster-robust inference; this is shown to make the point that
# the HC1 precision was illusory, not as a usable estimate.
m_hc1 = smf.ols("mean_resolution_hours ~ poverty_z", data=panel_df).fit(cov_type="HC1")
m_cl = smf.ols("mean_resolution_hours ~ poverty_z", data=panel_df).fit(
    cov_type="cluster", cov_kwds={"groups": panel_df["borough"]}, use_t=True
)
G = panel_df["borough"].nunique()
b = float(m_cl.params["poverty_z"])
se_cl = float(m_cl.bse["poverty_z"])
t_cl = b / se_cl
p_cl = float(2 * stats.t.sf(abs(t_cl), df=G - 1))
crit = float(stats.t.ppf(0.975, df=G - 1))

out = {
    "borough_level_N5": assoc,
    "cell_ols_poverty": {
        "beta_hours_per_sd": round(b, 3),
        "n_cells": int(m_hc1.nobs),
        "hc1": {
            "se": round(float(m_hc1.bse["poverty_z"]), 3),
            "t": round(float(m_hc1.tvalues["poverty_z"]), 2),
            "df": int(m_hc1.df_resid),
            "p": float(m_hc1.pvalues["poverty_z"]),
        },
        "cluster_borough": {
            "se": round(se_cl, 3),
            "t": round(t_cl, 2),
            "df": int(G - 1),
            "p": round(p_cl, 3),
            "ci_low": round(b - crit * se_cl, 2),
            "ci_high": round(b + crit * se_cl, 2),
            "n_clusters": int(G),
        },
        "r2": round(float(m_hc1.rsquared), 4),
    },
    "note": (
        "Borough covariates take five distinct values, so the effective sample for any "
        "demographic association is five boroughs. Multi-covariate models (poverty + race + age) "
        "would fit four parameters to five points and are not reported."
    ),
}
jc.save(out, "artifacts/equity_borough.json", caption="Borough-level association of resolution time with poverty (N = 5) and the cell-level OLS for comparison")

# %% tags=["jc.step", "name=theil", "deps=panel_df_eq"]
import jellycell.api as jc
import numpy as np
import pandas as pd

panel_df = pd.read_parquet("artifacts/panel_eq.parquet")


# Theil T with equal-weighted units (the form factor-factory's
# TheilEngine implements), reproduced inline because the engine's
# canonical call path expects a count-outcome Panel.
def theil_t(x):
    x = np.asarray(x, dtype=float)
    x = x[x > 0]
    mu = x.mean()
    return float((x / mu * np.log(x / mu)).mean())


def theil_between(x, g):
    x = np.asarray(x, dtype=float)
    g = np.asarray(g)
    mu = x.mean()
    out = 0.0
    for gk in np.unique(g):
        xg = x[g == gk]
        mg = xg.mean()
        out += (len(xg) / len(x)) * (mg / mu) * np.log(mg / mu)
    return float(out)


def statutory(cb):
    parts = cb.split()
    return parts[-1].isdigit() and int(parts[-1]) <= 18 and not cb.startswith("Unspecified")


# (a) Cell level (board × month), nested decomposition.
x = panel_df["mean_resolution_hours"].to_numpy()
T = theil_t(x)
B_borough = theil_between(x, panel_df["borough"])
B_board = theil_between(x, panel_df["community_board"])
cell = {
    "theil_T_overall": round(T, 4),
    "between_borough_pct": round(100 * B_borough / T, 2),
    "between_board_within_borough_pct": round(100 * (B_board - B_borough) / T, 2),
    "within_board_across_months_pct": round(100 * (T - B_board) / T, 2),
    "n_units": int(len(x)),
}

# (b) Board level: one pooled mean per statutory community board
# (complaint-weighted over months), so "within borough" is purely
# differences between boards.
# A few records carry a board code from another borough (Marble Hill is
# Manhattan but sits in Bronx CB 8; Rikers Island is Bronx but sits in
# Queens CB 1). Pool by board and assign each board its majority borough.
_maj = (
    panel_df.groupby(["community_board", "borough"])["n_complaints"].sum()
    .reset_index().sort_values("n_complaints").drop_duplicates("community_board", keep="last")
    .set_index("community_board")["borough"]
)
pooled = (
    panel_df.assign(_w=panel_df["mean_resolution_hours"] * panel_df["n_complaints"])
    .groupby("community_board", as_index=False)
    .agg(_w=("_w", "sum"), n=("n_complaints", "sum"))
)
pooled["borough"] = pooled["community_board"].map(_maj)
pooled["mean_resolution_hours"] = pooled["_w"] / pooled["n"]
pooled = pooled.loc[pooled["community_board"].map(statutory)]
xb = pooled["mean_resolution_hours"].to_numpy()
Tb = theil_t(xb)
Bb = theil_between(xb, pooled["borough"])
board = {
    "theil_T_overall": round(Tb, 4),
    "between_borough_pct": round(100 * Bb / Tb, 2),
    "within_borough_pct": round(100 * (Tb - Bb) / Tb, 2),
    "n_boards": int(len(xb)),
    "board_mean_hours_min": round(float(xb.min()), 2),
    "board_mean_hours_max": round(float(xb.max()), 2),
}

jc.save(
    {
        "cell_level": cell,
        "board_level": board,
        "note": (
            "Theil T on means of a heavy-tailed outcome is driven by the long tail. "
            "Cell-level 'within' shares include month-to-month variation inside a board; "
            "the board-level decomposition removes that."
        ),
    },
    "artifacts/theil.json",
    caption="Nested Theil T decomposition of mean resolution hours (cell level and board level)",
)

# %% tags=["jc.step", "name=agency_mix", "deps=panel_df_eq"]
import jellycell.api as jc
import numpy as np
import pandas as pd

rec = pd.read_parquet(
    "data/cache/clean_records.parquet",
    columns=["borough", "agency", "complaint_type", "descriptor", "resolution_hours"],
)
rec["le24"] = (rec["resolution_hours"] <= 24).astype(float)
rec["descriptor"] = rec["descriptor"].fillna("(none)")
rec["cat"] = rec["complaint_type"] + " | " + rec["descriptor"]

# Per-borough, per-agency summary table.
by_agency = (
    rec.groupby(["borough", "agency"])
    .agg(
        n=("resolution_hours", "size"),
        median_hours=("resolution_hours", "median"),
        mean_hours=("resolution_hours", "mean"),
        pct_within_24h=("le24", "mean"),
    )
    .reset_index()
)
by_agency["pct_within_24h"] = (100 * by_agency["pct_within_24h"]).round(1)
by_agency["median_hours"] = by_agency["median_hours"].round(2)
by_agency["mean_hours"] = by_agency["mean_hours"].round(2)
by_agency["share_of_borough_pct"] = (
    100 * by_agency["n"] / by_agency.groupby("borough")["n"].transform("sum")
).round(1)
by_agency.to_parquet("artifacts/borough_agency.parquet", index=False)


def kitagawa(a, b, key, outcome):
    """Gap (a - b) = composition + rate, Kitagawa (1955) symmetric form."""
    ga = rec.loc[rec["borough"] == a].groupby(key)[outcome].agg(["size", "mean"])
    gb = rec.loc[rec["borough"] == b].groupby(key)[outcome].agg(["size", "mean"])
    df = ga.join(gb, how="outer", lsuffix="_a", rsuffix="_b").fillna({"size_a": 0, "size_b": 0})
    df["s_a"] = df["size_a"] / df["size_a"].sum()
    df["s_b"] = df["size_b"] / df["size_b"].sum()
    # a category present in only one borough has no rate contrast; give it
    # the observed rate on both sides so its whole effect is composition
    df["mean_a"] = df["mean_a"].fillna(df["mean_b"])
    df["mean_b"] = df["mean_b"].fillna(df["mean_a"])
    gap = float((df["s_a"] * df["mean_a"]).sum() - (df["s_b"] * df["mean_b"]).sum())
    comp = float(((df["s_a"] - df["s_b"]) * (df["mean_a"] + df["mean_b"]) / 2).sum())
    rate = float(((df["mean_a"] - df["mean_b"]) * (df["s_a"] + df["s_b"]) / 2).sum())
    return {
        "gap": round(gap, 3),
        "composition": round(comp, 3),
        "rate": round(rate, 3),
        "composition_share_pct": round(100 * comp / gap, 1) if abs(gap) > 1e-9 else None,
        "n_categories": int(len(df)),
    }


decomp = {}
for key in ("agency", "cat"):
    label = "agency" if key == "agency" else "complaint_type_x_descriptor"
    decomp[label] = {
        "mean_hours": kitagawa("BRONX", "MANHATTAN", key, "resolution_hours"),
        "pct_within_24h": {
            k: (round(100 * v, 2) if isinstance(v, float) and k != "composition_share_pct" else v)
            for k, v in kitagawa("BRONX", "MANHATTAN", key, "le24").items()
        },
    }

# Per-agency resolution by borough, and borough means with helicopter
# (EDC) complaints set aside.
def _by_borough(df):
    out = df.groupby("borough")["resolution_hours"].agg(
        n="size", mean="mean", median="median", p90=lambda s: s.quantile(0.9),
        pct_within_24h=lambda s: 100 * (s <= 24).mean(),
    )
    return out.round(2).to_dict(orient="index")


per_agency = {a: _by_borough(rec.loc[rec["agency"] == a]) for a in ("NYPD", "DEP", "EDC")}
excl_heli = _by_borough(rec.loc[rec["agency"] != "EDC"])
# Where is the NYPD long tail? Share of NYPD complaints open > 24 h, by
# board (top five) and by year for the Bronx.
_n = rec.loc[rec["agency"] == "NYPD"].assign(gt24=lambda d: d["resolution_hours"] > 24)
nypd_gt24_top_boards = (
    pd.read_parquet("data/cache/clean_records.parquet", columns=["agency", "community_board", "resolution_hours"])
    .query("agency == 'NYPD'")
    .assign(gt24=lambda d: d["resolution_hours"] > 24)
    .groupby("community_board")["gt24"].mean().mul(100).round(1)
    .sort_values(ascending=False).head(5).to_dict()
)
_cd = pd.read_parquet("data/cache/clean_records.parquet", columns=["agency", "borough", "created_date", "resolution_hours"])
_cd = _cd.loc[(_cd["agency"] == "NYPD") & (_cd["borough"] == "BRONX")]
bronx_nypd_gt24_by_year = (
    (_cd["resolution_hours"] > 24).groupby(_cd["created_date"].dt.year).mean().mul(100).round(1)
)
bronx_nypd_gt24_by_year = {str(k): v for k, v in bronx_nypd_gt24_by_year.items()}
# How concentrated is the Bronx NYPD tail, by board and by month?
_bx = pd.read_parquet(
    "data/cache/clean_records.parquet", columns=["agency", "borough", "community_board", "created_date", "resolution_hours"]
).query("agency == 'NYPD' and borough == 'BRONX'")
_bx = _bx.loc[_bx["resolution_hours"] > 24]
_by_month = _bx.groupby(_bx["created_date"].dt.to_period("M")).size().sort_values(ascending=False)
bronx_tail = {
    "n_over_24h": int(len(_bx)),
    "share_in_cb12_pct": round(100 * float((_bx["community_board"] == "BRONX 12").mean()), 1),
    "top5_months": [str(m) for m in _by_month.index[:5]],
    "share_in_top5_months_pct": round(100 * float(_by_month.iloc[:5].sum() / _by_month.sum()), 1),
}
heli_hours_share = (
    rec.loc[rec["agency"] == "EDC"].groupby("borough")["resolution_hours"].sum()
    / rec.groupby("borough")["resolution_hours"].sum()
).mul(100).round(1).to_dict()

jc.save(
    {
        "bronx_minus_manhattan": decomp,
        "by_agency_by_borough": per_agency,
        "excluding_helicopter_by_borough": excl_heli,
        "helicopter_share_of_total_hours_pct": heli_hours_share,
        "nypd_pct_over_24h_top_boards": nypd_gt24_top_boards,
        "bronx_nypd_pct_over_24h_by_year": bronx_nypd_gt24_by_year,
        "bronx_nypd_tail_concentration": bronx_tail,
        "note": (
            "Kitagawa decomposition, Bronx minus Manhattan. 'composition' is the part of the gap "
            "due to different mixes of agency (or complaint type x descriptor); 'rate' is the part due to "
            "different resolution times within the same category. Descriptive, not causal."
        ),
    },
    "artifacts/agency_mix.json",
    caption="Agency- and descriptor-mix decomposition of the Bronx-Manhattan resolution-time gap",
)

# %% tags=["jc.table", "name=equity_borough_table"]
import json

import jellycell.api as jc
import pandas as pd

eq = json.loads(open("artifacts/equity_borough.json").read())
rows = [
    (f"Spearman rho, poverty vs {k} ({scope}, N = 5)", f"{v['spearman_rho']:+.2f}", f"exact p = {v['p_exact']:.3f}")
    for scope, d in eq["borough_level_N5"].items()
    for k, v in d.items()
]
c = eq["cell_ols_poverty"]
rows.append(("Cell OLS beta (hrs per +1 SD poverty), HC1", f"{c['beta_hours_per_sd']:+.2f}", f"SE {c['hc1']['se']:.2f}, t({c['hc1']['df']}) = {c['hc1']['t']:.2f}"))
rows.append(("Same beta, SE clustered on borough", f"{c['beta_hours_per_sd']:+.2f}", f"SE {c['cluster_borough']['se']:.2f}, t({c['cluster_borough']['df']}) = {c['cluster_borough']['t']:.2f}, p = {c['cluster_borough']['p']:.3f}"))
tbl = pd.DataFrame(rows, columns=["statistic", "value", "inference"])
jc.table(
    tbl,
    name="equity_borough_table",
    caption="Table 4. Borough poverty and resolution time: five boroughs, not thousands of cells.",
    notes="Borough covariates take five distinct values. The cell OLS uses the panel (helicopter complaints excluded). The HC1 row shows the pseudo-replicated inference for comparison only.",
)

# %% tags=["jc.table", "name=theil_table"]
import json

import jellycell.api as jc
import pandas as pd

th = json.loads(open("artifacts/theil.json").read())
am = json.loads(open("artifacts/agency_mix.json").read())
c, b = th["cell_level"], th["board_level"]
a = am["bronx_minus_manhattan"]
rows = [
    ("Theil T, board × month cells", f"{c['theil_T_overall']:.4f}"),
    ("  between boroughs (%)", f"{c['between_borough_pct']:.1f}"),
    ("  between boards within borough (%)", f"{c['between_board_within_borough_pct']:.1f}"),
    ("  within board, across months (%)", f"{c['within_board_across_months_pct']:.1f}"),
    (f"Theil T, {b['n_boards']} pooled board means", f"{b['theil_T_overall']:.4f}"),
    ("  between boroughs (%)", f"{b['between_borough_pct']:.1f}"),
    ("  within borough (%)", f"{b['within_borough_pct']:.1f}"),
    ("Bronx - Manhattan mean gap (hrs)", f"{a['agency']['mean_hours']['gap']:+.2f}"),
    ("  composition share, agency (%)", f"{a['agency']['mean_hours']['composition_share_pct']:.1f}"),
    ("  composition share, type × descriptor (%)", f"{a['complaint_type_x_descriptor']['mean_hours']['composition_share_pct']:.1f}"),
]
tbl = pd.DataFrame(rows, columns=["statistic", "value"])
jc.table(
    tbl,
    name="theil_table",
    caption="Table 5. Theil decomposition and agency-mix decomposition of the Bronx-Manhattan gap.",
    notes="Theil T is unitless. Composition share = part of the gap explained by different category mixes (Kitagawa symmetric form).",
)

# %% tags=["jc.figure", "name=fig3_borough_trajectories"]
import jellycell.api as jc
import matplotlib.pyplot as plt
import pandas as pd

panel_df = pd.read_parquet("artifacts/panel_eq.parquet")
panel_df["_w"] = panel_df["mean_resolution_hours"] * panel_df["n_complaints"]
panel_df["_s"] = panel_df["pct_same_day"] * panel_df["n_complaints"]
traj = panel_df.groupby(["borough", "year_month_date"], as_index=False)[["_w", "_s", "n_complaints"]].sum()
traj["mean_resolution_hours"] = traj["_w"] / traj["n_complaints"]
traj["pct_same_day"] = 100 * traj["_s"] / traj["n_complaints"]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
colors = {
    "BRONX": "#d62728",
    "BROOKLYN": "#2ca02c",
    "MANHATTAN": "#1f77b4",
    "QUEENS": "#ff7f0e",
    "STATEN ISLAND": "#9467bd",
}
for bname, g in traj.groupby("borough"):
    ax1.plot(g["year_month_date"], g["pct_same_day"], label=bname, color=colors.get(bname, "gray"), linewidth=1.3)
    ax2.plot(g["year_month_date"], g["mean_resolution_hours"], label=bname, color=colors.get(bname, "gray"), linewidth=1.3)
ax1.set_ylabel("Closed within 24 h (%)")
ax1.set_title("Noise-complaint resolution by NYC borough, 2020–2026")
ax1.legend(loc="lower left", ncols=3, fontsize=9)
ax2.set_ylabel("Mean resolution (hrs)")
ax2.set_xlabel("Month")
for ax in (ax1, ax2):
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-01"), alpha=0.15, color="red")
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("artifacts/figures/figure-3-borough-trajectories.png", dpi=140)
plt.close(fig)

from IPython.display import Image

Image("artifacts/figures/figure-3-borough-trajectories.png")
