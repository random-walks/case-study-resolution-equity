# 01 — Load and explore

> **Tearsheet** for [`notebooks/01_load_and_explore.py`](../../notebooks/01_load_and_explore.py) · [HTML report](../../site/01_load_and_explore.html) · last run `2026-12-06T00:39:01+00:00`

Fetch NYC 311 noise complaints (2020-01-01 through 2026-06-30) via
`nyc311.pipeline.bulk_fetch` (v1.0.4+ — the first release whose CSV
cache preserves full-timestamp `closed_date` rather than truncating it
to whole days, per random-walks/nyc311#28).

**Sample**: the analysis uses the full population that `bulk_fetch`
returns (about 4.9 M noise complaints, split per borough into five
CSVs). An earlier version of this study kept only complaints filed on
day 1 of each month; the `day1_check` cell below compares that
subsample with the full population and shows why it was dropped (it
matches the full population on borough medians but distorts the
monthly series, because 1 January and 1 December are unusual days).

Output: `data/cache/noise_2020_2026.parquet` (gitignored record-level
cache) plus the committed summaries and panel under `artifacts/`.

**Loaded 4,945,716 NYC 311 noise-complaint records (full population, 2020-01 to 2026-06)**

| field | value |
| --- | --- |
| `n_records` | `4945716` |
| `date_range_start` | 2020-01-01 |
| `date_range_end` | 2026-06-30 |
| `n_boroughs` | `5` |
| `n_community_boards` | `76` |
| `n_with_closed_date` | `4907188` |
| `pct_closed` | `99.22` |
| `complaints_per_year` | `760879` |


**Resolved complaints with derived resolution_hours, bounded (0, 365 d]**

| field | value |
| --- | --- |
| `n_records` | `4863365` |
| `n_dropped` | `82351` |
| `resolution_hours_median` | `0.87` |
| `resolution_hours_mean` | `44.01` |
| `resolution_hours_p75` | `2.7` |
| `resolution_hours_p90` | `14.76` |
| `resolution_hours_p99` | `943.9` |
| `pct_within_24h` | `91.89` |
| `pct_over_7d` | `3.46` |
| `pct_of_total_hours_from_over_24h` | `95.9` |
| `pct_dep` | `6.81` |
| `pct_edc_helicopter` | `1.98` |


**Day-1-of-month subsample vs full population: resolution-time summaries**

| field | value |
| --- | --- |
| `overall.full.n` | `4863365` |
| `overall.full.median_hours` | `0.871` |
| `overall.full.mean_hours` | `44.01` |
| `overall.full.p90_hours` | `14.76` |
| `overall.full.pct_within_24h` | `91.89` |
| `overall.day1.n` | `161862` |
| `overall.day1.median_hours` | `0.861` |
| `overall.day1.mean_hours` | `39.06` |
| `overall.day1.p90_hours` | `20.43` |
| `overall.day1.pct_within_24h` | `90.88` |
| `overall.jan1_only.n` | `17981` |
| `overall.jan1_only.median_hours` | `1.144` |
| `overall.jan1_only.mean_hours` | `22.75` |
| `overall.jan1_only.p90_hours` | `33.11` |
| `overall.jan1_only.pct_within_24h` | `81.54` |
| `by_borough.BRONX.full.n` | `1426989` |
| `by_borough.BRONX.full.median_hours` | `1.275` |
| `by_borough.BRONX.full.mean_hours` | `13` |
| `by_borough.BRONX.full.p90_hours` | `12.11` |
| `by_borough.BRONX.full.pct_within_24h` | `94.24` |
| `by_borough.BRONX.day1.n` | `45559` |
| `by_borough.BRONX.day1.median_hours` | `1.278` |
| `by_borough.BRONX.day1.mean_hours` | `9.19` |
| `by_borough.BRONX.day1.p90_hours` | `24.47` |
| `by_borough.BRONX.day1.pct_within_24h` | `89.72` |
| `by_borough.BROOKLYN.full.n` | `1199187` |
| `by_borough.BROOKLYN.full.median_hours` | `0.765` |
| `by_borough.BROOKLYN.full.mean_hours` | `31.51` |
| `by_borough.BROOKLYN.full.p90_hours` | `8.03` |
| `by_borough.BROOKLYN.full.pct_within_24h` | `92.68` |
| `by_borough.BROOKLYN.day1.n` | `41090` |
| `by_borough.BROOKLYN.day1.median_hours` | `0.748` |
| `by_borough.BROOKLYN.day1.mean_hours` | `27.57` |
| `by_borough.BROOKLYN.day1.p90_hours` | `7.42` |
| `by_borough.BROOKLYN.day1.pct_within_24h` | `93.19` |
| `by_borough.MANHATTAN.full.n` | `1211946` |
| `by_borough.MANHATTAN.full.median_hours` | `0.675` |
| `by_borough.MANHATTAN.full.mean_hours` | `82` |
| `by_borough.MANHATTAN.full.p90_hours` | `52.62` |
| `by_borough.MANHATTAN.full.pct_within_24h` | `87.83` |
| `by_borough.MANHATTAN.day1.n` | `40438` |
| `by_borough.MANHATTAN.day1.median_hours` | `0.689` |
| `by_borough.MANHATTAN.day1.mean_hours` | `79.17` |
| `by_borough.MANHATTAN.day1.p90_hours` | `49.97` |
| `by_borough.MANHATTAN.day1.pct_within_24h` | `88.08` |
| `by_borough.QUEENS.full.n` | `920420` |
| `by_borough.QUEENS.full.median_hours` | `0.947` |
| `by_borough.QUEENS.full.mean_hours` | `59.33` |
| `by_borough.QUEENS.full.p90_hours` | `10.46` |
| `by_borough.QUEENS.full.pct_within_24h` | `92.62` |
| `by_borough.QUEENS.day1.n` | `31154` |
| `by_borough.QUEENS.day1.median_hours` | `0.954` |
| `by_borough.QUEENS.day1.mean_hours` | `47.76` |
| `by_borough.QUEENS.day1.p90_hours` | `9.44` |
| `by_borough.QUEENS.day1.pct_within_24h` | `92.97` |
| `by_borough.STATEN ISLAND.full.n` | `104823` |
| `by_borough.STATEN ISLAND.full.median_hours` | `0.728` |
| `by_borough.STATEN ISLAND.full.mean_hours` | `35.28` |
| `by_borough.STATEN ISLAND.full.p90_hours` | `12.2` |
| `by_borough.STATEN ISLAND.full.pct_within_24h` | `91.37` |
| `by_borough.STATEN ISLAND.day1.n` | `3621` |
| `by_borough.STATEN ISLAND.day1.median_hours` | `0.662` |
| `by_borough.STATEN ISLAND.day1.mean_hours` | `22.58` |
| `by_borough.STATEN ISLAND.day1.p90_hours` | `5.97` |
| `by_borough.STATEN ISLAND.day1.pct_within_24h` | `92.54` |
| `monthly_mean_correlation_full_vs_day1` | `0.648` |
| `peak_month_full` | `3` |
| `peak_month_day1` | `12` |
| `december_mean_full` | `54.2` |
| `december_mean_day1` | `100.5` |
| `note` | Day-1 complaints match the full population closely on borough medians, but th… |


**Community-board × month panel: 5,407 cells across 78 months**

| field | value |
| --- | --- |
| `n_cells` | `5407` |
| `n_cells_before_min5_filter` | `5718` |
| `n_community_boards` | `75` |
| `n_months` | `78` |
| `start` | 2020-01 |
| `end` | 2026-06 |
| `mean_complaints_per_cell` | `881.5` |
| `median_complaints_per_cell` | `688` |


![fig1_temporal_overview](../../artifacts/figures/figure-1-temporal.png)


---

*Auto-generated by `jellycell export tearsheet notebooks/01_load_and_explore.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
