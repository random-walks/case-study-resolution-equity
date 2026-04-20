# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 04 — Spatial: Moran's I + LISA
#
# Real NYC community-district boundaries from `nyc_geo_toolkit` (vendored
# inside `nyc311.geographies`). Distance-based weights at multiple
# thresholds (sensitivity check — upstream hardcodes 3 km). LISA
# classifies each district into HH / HL / LH / LL clusters.

# %% tags=["jc.load", "name=values"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel

panel = load_or_build_panel()
unit_totals = panel.groupby("unit_id")["complaint_count"].sum()
print(f"  {len(unit_totals)} districts in panel")

# %% tags=["jc.step", "name=centroids", "deps=values"]
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
from shapely.geometry import shape
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.geographies import load_nyc_boundaries

panel = load_or_build_panel()
unit_totals = panel.groupby("unit_id")["complaint_count"].sum()
collection = load_nyc_boundaries(layer="community_district")
centroids: dict[str, tuple[float, float]] = {}
for f in collection.features:
    name = f.geography_value
    if name is None or f.geometry is None:
        continue
    geom = shape(f.geometry)
    c = geom.centroid
    centroids[str(name)] = (c.x, c.y)
shared = sorted(set(unit_totals.index) & set(centroids))
print(f"  geography overlap: {len(shared)} / {len(unit_totals)} units")
jc.save(
    {"n_centroids": len(centroids), "n_overlap": len(shared)},
    "artifacts/centroid_summary.json",
    caption="Centroid extraction summary",
)

# %% tags=["jc.step", "name=morans_i_sensitivity", "deps=centroids"]
import math
import sys
from pathlib import Path
import jellycell.api as jc
import pandas as pd
from shapely.geometry import shape
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.geographies import load_nyc_boundaries
from nyc311.stats import global_morans_i

panel = load_or_build_panel()
unit_totals = panel.groupby("unit_id")["complaint_count"].sum()
collection = load_nyc_boundaries(layer="community_district")
centroids: dict[str, tuple[float, float]] = {}
for f in collection.features:
    name = f.geography_value
    if name is None or f.geometry is None:
        continue
    centroids[str(name)] = (shape(f.geometry).centroid.x, shape(f.geometry).centroid.y)
shared = sorted(set(unit_totals.index) & set(centroids))
values = {uid: float(unit_totals[uid]) for uid in shared}


def _haversine_m(p1, p2):
    """Approximate distance in meters between two (lon, lat) points."""
    lon1, lat1 = math.radians(p1[0]), math.radians(p1[1])
    lon2, lat2 = math.radians(p2[0]), math.radians(p2[1])
    dlon, dlat = lon2 - lon1, lat2 - lat1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(a))


def _build_distance_weights(centroids_subset, threshold_m):
    weights: dict[str, dict[str, float]] = {}
    for ai in centroids_subset:
        row: dict[str, float] = {}
        for aj in centroids_subset:
            if ai == aj:
                continue
            if _haversine_m(centroids_subset[ai], centroids_subset[aj]) <= threshold_m:
                row[aj] = 1.0
        if row:
            total = sum(row.values())
            row = {k: v / total for k, v in row.items()}
        weights[ai] = row
    return weights


cents_subset = {uid: centroids[uid] for uid in shared}
sensitivity_rows = []
for threshold_m in (2000, 3000, 5000):
    weights = _build_distance_weights(cents_subset, threshold_m)
    moran = global_morans_i(values=values, weights=weights)
    sensitivity_rows.append(
        {
            "threshold_m": threshold_m,
            "morans_i": round(float(moran.statistic), 4),
            "z_score": round(float(moran.z_score), 3),
            "p_value": round(float(moran.p_value), 4),
            "expected_i": round(float(moran.expected), 4),
        }
    )
    print(f"  {threshold_m}m: I = {moran.statistic:+.4f} (z = {moran.z_score:+.2f}, p = {moran.p_value:.4f})")

sens_df = pd.DataFrame(sensitivity_rows)
jc.table(sens_df, name="morans_i_sensitivity", caption="Moran's I sensitivity to distance-weight threshold")

# %% tags=["jc.step", "name=lisa_clusters", "deps=morans_i_sensitivity"]
import math
import sys
from pathlib import Path
import jellycell.api as jc
from shapely.geometry import shape
sys.path.insert(0, str(Path.cwd() / "showcase-resolution-equity"))
from _helpers import load_or_build_panel
from nyc311.geographies import load_nyc_boundaries
from nyc311.stats import local_morans_i

panel = load_or_build_panel()
unit_totals = panel.groupby("unit_id")["complaint_count"].sum()
collection = load_nyc_boundaries(layer="community_district")
centroids: dict[str, tuple[float, float]] = {}
for f in collection.features:
    name = f.geography_value
    if name is None or f.geometry is None:
        continue
    centroids[str(name)] = (shape(f.geometry).centroid.x, shape(f.geometry).centroid.y)
shared = sorted(set(unit_totals.index) & set(centroids))
values = {uid: float(unit_totals[uid]) for uid in shared}


def _haversine_m(p1, p2):
    lon1, lat1 = math.radians(p1[0]), math.radians(p1[1])
    lon2, lat2 = math.radians(p2[0]), math.radians(p2[1])
    dlon, dlat = lon2 - lon1, lat2 - lat1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(a))


cents_subset = {uid: centroids[uid] for uid in shared}
weights: dict[str, dict[str, float]] = {}
for ai in cents_subset:
    row: dict[str, float] = {}
    for aj in cents_subset:
        if ai == aj:
            continue
        if _haversine_m(cents_subset[ai], cents_subset[aj]) <= 3000:
            row[aj] = 1.0
    if row:
        total = sum(row.values())
        row = {k: v / total for k, v in row.items()}
    weights[ai] = row

local = local_morans_i(values=values, weights=weights)
quad_counts = {"HH": 0, "LL": 0, "HL": 0, "LH": 0, "ns": 0}
for label, p in zip(local.cluster_labels, local.p_values):
    if p < 0.05:
        quad_counts[label] = quad_counts.get(label, 0) + 1
    else:
        quad_counts["ns"] += 1

jc.save(
    quad_counts,
    "artifacts/lisa_cluster_counts.json",
    caption="LISA cluster classification — significant at p<.05",
    notes="HH/LL = significant clustering of similar values; HL/LH = spatial outliers.",
)
print("  LISA quadrant counts:")
for q, c in quad_counts.items():
    print(f"    {q}: {c}")

# %% [markdown]
# **Continue to** [`05_findings_and_synthesis.py`](05_findings_and_synthesis.py)
# — equity gap factor + headline findings.
