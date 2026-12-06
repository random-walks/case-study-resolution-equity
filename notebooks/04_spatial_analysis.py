# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 04 — Spatial analysis
#
# Community-board resolution-time averages are aggregates of
# geotagged points. Two questions:
#
# 1. **Is the resolution-time equity gap spatially clustered?** We
#    compute global Moran's *I* on the pooled full-window mean
#    resolution time (helicopter complaints excluded, as in the panel),
#    with k-nearest-neighbour weights for k = 4, 6, 8. An earlier version
#    used 1/2/5 km distance bands; at community-board scale the 2 km band
#    left most boards with no neighbour (0.44 on average), so the test
#    had almost nothing to work with.
# 2. **Where are the local clusters?** We classify every community
#    board into LISA categories (HH / LL / HL / LH / ns) using k = 6.
#
# Engine: hand-rolled Moran's I / LISA (k-NN weights, no
# pysal dependency) — `factor_factory.engines.spatial` expects a
# per-record Panel with `(latitude, longitude)`, and our outcome is a
# CB-aggregated float, not a per-record panel (AUDIT.md §6). Community-
# board centroids come from
# `nyc_geo_toolkit.centroids_from_boundaries(..., representative=True)` —
# guaranteed-inside-polygon points, suitable for non-convex CBs along
# Brooklyn / Queens shorelines.

# %% tags=["jc.load", "name=panel_sp", "deps=panel_df"]
import jellycell.api as jc
import numpy as np
import pandas as pd

np.random.seed(42)
panel_df = pd.read_parquet("artifacts/panel.parquet")

# Pool the full window per CB: weighted mean of monthly resolutions by complaint count
# Pool by board only; a few records carry a board code from another
# borough (Marble Hill, Rikers Island), so each board gets its majority
# borough rather than appearing twice at the same centroid.
_maj = (
    panel_df.groupby(["community_board", "borough"])["n_complaints"].sum()
    .reset_index().sort_values("n_complaints").drop_duplicates("community_board", keep="last")
    .set_index("community_board")["borough"]
)
pooled = (
    panel_df.groupby("community_board")
    .apply(
        lambda g: pd.Series(
            {
                "mean_resolution_hours": (g["mean_resolution_hours"] * g["n_complaints"]).sum() / g["n_complaints"].sum(),
                "total_complaints": g["n_complaints"].sum(),
                "n_months_observed": g["year_month"].nunique(),
            }
        ),
        include_groups=False,
    )
    .reset_index()
)
pooled["borough"] = pooled["community_board"].map(_maj)
pooled.to_parquet("artifacts/pooled_cb.parquet", index=False)
jc.save(
    {
        "n_cb": int(len(pooled)),
        "mean_resolution_hours_overall": round(float(pooled["mean_resolution_hours"].mean()), 2),
        "range": [round(float(pooled["mean_resolution_hours"].min()), 2), round(float(pooled["mean_resolution_hours"].max()), 2)],
    },
    "artifacts/pooled_summary.json",
    caption="Community-board pooled resolution hours (weighted over months)",
)

# %% tags=["jc.step", "name=centroids", "deps=panel_sp"]
import jellycell.api as jc
import numpy as np
import pandas as pd
from nyc_geo_toolkit import (
    boundaries_to_dataframe,
    centroids_from_boundaries,
    load_nyc_boundaries,
)

np.random.seed(42)

# Real community-district centroids via nyc-geo-toolkit 0.4.0's
# centroids_from_boundaries(..., representative=True). The
# representative-point variant guarantees the point falls inside the
# polygon (matters for non-convex CBs with concave shorelines, e.g.
# Brooklyn 14 / Coney Island, Queens 14 / Far Rockaway). Closes the
# AUDIT.md §5 hash-placement workaround.
boundaries = load_nyc_boundaries(layer="community_district")
centroid_collection = centroids_from_boundaries(boundaries, representative=True)
centroid_df = boundaries_to_dataframe(centroid_collection)

# Canonicalize the CB label to "BOROUGH NN" on BOTH sides before merging,
# so the join is robust to either token order. (nyc-geo-toolkit emits
# "BRONX 01"; the 311 panel's `community_board` format has flipped between
# "01 BRONX" and "BRONX 01" across nyc311 releases — normalizing both ends
# the label-order fragility that silently zeroed the geocode merge.)
def _canon_cb(s: str) -> str:
    parts = s.strip().split()
    if len(parts) >= 2 and parts[0].isdigit():
        return f"{' '.join(parts[1:])} {parts[0]}"
    return s

centroid_df = centroid_df.assign(
    longitude=centroid_df["geometry"].apply(lambda g: g["coordinates"][0]),
    latitude=centroid_df["geometry"].apply(lambda g: g["coordinates"][1]),
    _cb_key=centroid_df["geography_value"].apply(_canon_cb),
)[["_cb_key", "longitude", "latitude"]]

pooled = pd.read_parquet("artifacts/pooled_cb.parquet")
pooled["_cb_key"] = pooled["community_board"].apply(_canon_cb)
pooled = pooled.merge(centroid_df, on="_cb_key", how="left").drop(columns=["_cb_key"])
n_unmatched = int(pooled["longitude"].isna().sum())
pooled = pooled.dropna(subset=["longitude", "latitude"])
# Fail loudly on a fully-broken geocode merge rather than silently
# feeding an empty frame to Moran's I (which returns NaN).
if len(pooled) == 0:
    raise ValueError(
        "CB centroid merge matched zero community boards — check the "
        "community_board label format on both sides (panel vs centroids)."
    )
pooled.to_parquet("artifacts/pooled_cb_geo.parquet", index=False)

jc.save(
    {
        "n_cb_geocoded": int(len(pooled)),
        "n_unmatched": n_unmatched,
        "method": "nyc_geo_toolkit.centroids_from_boundaries(layer='community_district', representative=True)",
        "lon_range": [float(pooled["longitude"].min()), float(pooled["longitude"].max())],
        "lat_range": [float(pooled["latitude"].min()), float(pooled["latitude"].max())],
    },
    "artifacts/centroids_summary.json",
    caption="Real CB representative-point centroids via nyc-geo-toolkit 0.4.0",
)

# %% tags=["jc.step", "name=morans_i_sweep", "deps=centroids"]
import jellycell.api as jc
import numpy as np
import pandas as pd

np.random.seed(42)
pooled = pd.read_parquet("artifacts/pooled_cb_geo.parquet")

# Haversine distance matrix (km) between centroid pairs
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))


n = len(pooled)
lats = pooled["latitude"].to_numpy()
lons = pooled["longitude"].to_numpy()
dist_km = np.zeros((n, n))
for i in range(n):
    dist_km[i] = haversine(lats[i], lons[i], lats, lons)

y = pooled["mean_resolution_hours"].to_numpy()
y_centered = y - y.mean()


def morans_i(y_c, W):
    # row-standardize
    row_sum = W.sum(axis=1, keepdims=True)
    row_sum[row_sum == 0] = 1.0
    W_std = W / row_sum
    num = float((W_std * np.outer(y_c, y_c)).sum())
    den = float((y_c ** 2).sum())
    if den == 0:
        return float("nan"), float("nan"), float("nan"), float("nan")
    I = (len(y_c) / W_std.sum()) * (num / den)
    # permutation p-value (999 perms)
    rng = np.random.default_rng(42)
    permuted_I = []
    for _ in range(999):
        p = rng.permutation(y_c)
        num_p = float((W_std * np.outer(p, p)).sum())
        den_p = float((p ** 2).sum())
        permuted_I.append((len(y_c) / W_std.sum()) * (num_p / den_p))
    permuted_I = np.array(permuted_I)
    # two-sided p
    expected = -1 / (len(y_c) - 1)
    p_val = float((np.abs(permuted_I - expected) >= abs(I - expected)).mean())
    z = (I - expected) / permuted_I.std(ddof=1) if permuted_I.std(ddof=1) > 0 else float("nan")
    return float(I), float(expected), float(z), float(p_val)


def _num_or_none(x):
    """JSON-safe: NaN/inf -> None so the appendix JSON stays valid and the
    manuscript can report a degenerate band as 'undefined' rather than 'nan'."""
    return None if (x is None or not np.isfinite(x)) else x


def knn_weights(d, k):
    W = np.zeros_like(d)
    for i in range(len(d)):
        order = np.argsort(d[i])
        nbrs = [j for j in order if j != i][:k]
        W[i, nbrs] = 1.0
    return W


sweep = []
for k in (4, 6, 8):
    W = knn_weights(dist_km, k)
    n_neighbors = float(W.sum(axis=1).mean())
    # A band with no CB pairs in range leaves Moran's I undefined; emit
    # null rather than NaN (the 1 km band is empty at CB scale).
    if W.sum() == 0:
        I = E = z = p = float("nan")
    else:
        I, E, z, p = morans_i(y_centered, W)
    sweep.append(
        {
            "k": k,
            "mean_neighbor_distance_km": round(float((dist_km * W).sum() / W.sum()), 2),
            "mean_neighbors": round(n_neighbors, 2),
            "morans_i": _num_or_none(round(I, 4) if np.isfinite(I) else I),
            "expected_I": _num_or_none(round(E, 4) if np.isfinite(E) else E),
            "z": _num_or_none(round(z, 3) if np.isfinite(z) else z),
            "p_perm_999": _num_or_none(round(p, 4) if np.isfinite(p) else p),
        }
    )

jc.save(sweep, "artifacts/morans_i_sweep.json", caption="Moran's I sensitivity across k-nearest-neighbour weights, k = 4, 6, 8 (999 permutation reps)")

# %% tags=["jc.step", "name=lisa", "deps=centroids"]
import jellycell.api as jc
import numpy as np
import pandas as pd

np.random.seed(42)
pooled = pd.read_parquet("artifacts/pooled_cb_geo.parquet")


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))


n = len(pooled)
lats = pooled["latitude"].to_numpy()
lons = pooled["longitude"].to_numpy()
dist_km = np.zeros((n, n))
for i in range(n):
    dist_km[i] = haversine(lats[i], lons[i], lats, lons)

K_LISA = 6
W = np.zeros_like(dist_km)
for i in range(n):
    order = np.argsort(dist_km[i])
    W[i, [j for j in order if j != i][:K_LISA]] = 1.0
row_sum = W.sum(axis=1, keepdims=True)
row_sum[row_sum == 0] = 1.0
W_std = W / row_sum

y = pooled["mean_resolution_hours"].to_numpy()
y_c = y - y.mean()
y_sd = y.std(ddof=1)
y_z = y_c / y_sd
lag = W_std @ y_z

# Local I per Anselin (1995)
I_local = y_z * lag

# Permutation test per obs (999 reps)
rng = np.random.default_rng(42)
perm_I = np.zeros((999, n))
for k in range(999):
    p = rng.permutation(y_z)
    perm_I[k] = p * (W_std @ p)
p_lisa = (np.abs(perm_I) >= np.abs(I_local)[None, :]).mean(axis=0)


def label(zi, lag_i, p):
    if p >= 0.05:
        return "ns"
    if zi >= 0 and lag_i >= 0:
        return "HH"
    if zi < 0 and lag_i < 0:
        return "LL"
    if zi >= 0 and lag_i < 0:
        return "HL"
    return "LH"


labels = [label(y_z[i], lag[i], p_lisa[i]) for i in range(n)]
pooled["lisa_label"] = labels
pooled["lisa_local_I"] = I_local
pooled["lisa_p"] = p_lisa
pooled.to_parquet("artifacts/lisa.parquet", index=False)

label_counts = pd.Series(labels).value_counts().to_dict()
jc.save(
    {
        "k": K_LISA,
        "n_cb": int(n),
        "n_significant_uncorrected": int((p_lisa < 0.05).sum()),
        "n_significant_bh_fdr_05": int(
            (np.sort(p_lisa) <= 0.05 * np.arange(1, n + 1) / n).nonzero()[0].max() + 1
        ) if (np.sort(p_lisa) <= 0.05 * np.arange(1, n + 1) / n).any() else 0,
        "label_counts": {k: int(v) for k, v in label_counts.items()},
        "HH_boroughs": pooled.loc[pooled["lisa_label"] == "HH", "borough"].value_counts().to_dict(),
        "LL_boroughs": pooled.loc[pooled["lisa_label"] == "LL", "borough"].value_counts().to_dict(),
    },
    "artifacts/lisa_summary.json",
    caption="Local Indicators of Spatial Association (LISA), k = 6 nearest neighbours; labels HH/LL/HL/LH/ns",
)

# %% tags=["jc.table", "name=spatial_sweep_table"]
import jellycell.api as jc
import json
import pandas as pd

sweep = json.loads(open("artifacts/morans_i_sweep.json").read())
tbl = pd.DataFrame(sweep)
tbl["p_perm_999"] = tbl["p_perm_999"].astype(str)
jc.table(
    tbl,
    name="spatial_sweep_table",
    caption="Table 6. Moran's I sensitivity to k-nearest-neighbour weights (k = 4, 6, 8); 999-permutation p-values.",
    notes="Row-standardized k-NN weights on community-board representative points. Expected I under null = -1/(N-1).",
)

# %% tags=["jc.figure", "name=fig4_lisa_map"]
import jellycell.api as jc
import matplotlib.pyplot as plt
import pandas as pd

pooled = pd.read_parquet("artifacts/lisa.parquet")
palette = {
    "HH": "#d62728",  # hot-spot (slow resolution clustered with slow)
    "LL": "#1f77b4",  # cold-spot (fast clustered with fast)
    "HL": "#ff7f0e",
    "LH": "#9467bd",
    "ns": "#cccccc",
}
fig, ax = plt.subplots(figsize=(7.5, 7.5))
for lbl, g in pooled.groupby("lisa_label"):
    ax.scatter(
        g["longitude"],
        g["latitude"],
        c=palette.get(lbl, "gray"),
        s=60,
        alpha=0.85,
        label=f"{lbl} (n={len(g)})",
        edgecolor="black",
        linewidth=0.4,
    )
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.set_title("LISA classification (k = 6 neighbours) — NYC community boards, pooled 2020–2026")
ax.legend(loc="lower right", fontsize=9, title="Cluster type")
ax.set_aspect(1.3)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("artifacts/figures/figure-4-lisa.png", dpi=140)
plt.close(fig)

from IPython.display import Image

Image("artifacts/figures/figure-4-lisa.png")
