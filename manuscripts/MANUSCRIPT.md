# How Fast Does NYC Close Noise Complaints, Borough by Borough?

**By [Blaise Albis-Burdige](https://blaiseab.com)** | independent researcher, Ubik Studio
*December 2026*

---

## Abstract

New York City's 311 system logged about 760,000 noise complaints a year between 2020 and mid-2026. We ask whether the time it takes to close one differs across the city's boroughs and community boards, and whether any gap lines up with borough demographics. Using all 4.86 million resolved noise complaints from 2020-01 to 2026-06, with hour-grain closing times from `nyc311.pipeline.bulk_fetch`, we find that the typical complaint closes in under an hour and a half everywhere (median 0.87 hours city-wide; 91.9% closed within 24 hours). Borough means differ widely (Bronx 13.0 hours, Manhattan 82.0), but that gap comes from a small set of helicopter complaints, which the Economic Development Corporation closes after a median of about five weeks; they are 4.7% of Manhattan's complaints and 85% of its total resolution hours. Without them, borough means range from 8.0 to 13.0 hours and the Bronx-Manhattan gap shrinks from 69 hours to under one. Among complaints handled by NYPD, which are 91% of the total, Bronx complaints take longer than anywhere else (median 1.22 vs 0.55 hours in Manhattan; 4.3% open longer than a day vs at most 0.3% in other boroughs), but that tail is episodic: 93% of it is in one community board and 57% falls in five months. With only five boroughs, no association between borough poverty and resolution time can be distinguished from chance. Mean resolution time is clearly clustered in space at the community-board scale (Moran's $I = 0.51$ with six nearest neighbours, $p < .001$). Everything here is descriptive.

*Keywords:* NYC 311, noise complaints, resolution time, service equity, Theil decomposition, Kitagawa decomposition, spatial autocorrelation, open data

## 1. Introduction

Residents file 311 complaints about potholes, rats, housing conditions and, most often, noise. Whether the city responds equally fast to everyone is an empirical question with a long literature behind it. Most of that literature concerns who files. Minkoff (2016) relates tract-level 311 contact in New York to neighbourhood demographics, and O'Brien et al. (2015) show that the records 311 produces carry the imprint of who chooses to report, which complicates their use as measures of underlying conditions. Wheeler (2018) links 311 calls to crime at small places in Washington, D.C., and Vo (2018) reports that gentrifying New York tracts generated more noise complaints per capita. This paper looks one step downstream: conditional on a complaint having been filed, does the time to close it differ across the city's geography?

We use every noise-related 311 complaint filed from 2020-01 through 2026-06 (78 months), compute resolution time as `closed_date` minus `created_date` in hours, and summarize it by borough, routing agency and community board. Demographic context comes from the American Community Survey 2018-2022 five-year estimates (U.S. Census Bureau, 2023) at the borough level.

We ask three questions:

1. How does resolution time differ across boroughs, and does the difference line up with borough poverty or demographic composition?
2. How much of the variation is between boroughs and how much between community boards within a borough?
3. Is resolution time spatially clustered across community boards?

## 2. Background

### 2.1 Study area

New York's five boroughs contain 59 community districts. NYC Open Data publishes one row per 311 complaint through the Socrata endpoint `erm2-nwe9`, with `created_date`, `closed_date`, `complaint_type`, `descriptor`, `borough` and a community-board code. The board code also takes values outside the 59 statutory districts: park, airport and other joint-interest-area codes, and an "Unspecified" code per borough.

### 2.2 Routing

Noise complaints route to an agency by complaint type. Every `Noise - <subtype>` type (Residential, Street/Sidewalk, Vehicle, Commercial, Park, House of Worship) goes to NYPD, except `Noise - Helicopter`, which goes to the NYC Economic Development Corporation (EDC). The bare `Noise` type, covering construction, ventilation equipment, alarms and similar sources, goes to the Department of Environmental Protection (DEP). We checked this mapping against the `agency` field in the Socrata data. The agencies close complaints in very different ways: NYPD usually closes a complaint after a patrol response within hours, DEP after an inspection within days, and EDC, which logs helicopter complaints rather than responding to them, after weeks. A borough's resolution time therefore depends heavily on its mix of complaint types.

## 3. Data and methods

### 3.1 Data

**Table 1. Data sources.**

| Source | Identifier | Vintage | Rows |
| :--- | :--- | :--- | ---: |
| NYC 311 Service Requests | Socrata `erm2-nwe9` | 2020-01-01 → 2026-06-30 | 4,945,716 |
| ACS 5-year demographics | Census S1901, S1701, DP05, S0101 | 2018-2022 | 5 boroughs |

We fetched every noise-related complaint with `nyc311.pipeline.bulk_fetch` (nyc311 $\geq$ 1.0.4, which keeps full `closed_date` timestamps). Of 4,945,716 records, 99.2% have a `closed_date`. We dropped records with a non-positive duration or one longer than 365 days, leaving 4,863,365 usable complaints.

An earlier version of this study used only complaints filed on the first day of each month (161,862 usable records). We compared that subsample with the full population (`artifacts/day1_vs_full.json`). It matches the full population on borough medians, but its monthly mean series correlates only 0.65 with the full one, and it puts the seasonal peak in December because 1 December and 1 January are unusual days. We therefore use the full population.

### 3.2 Panel

For the community-board analyses we aggregate to community board × month, keeping the cell mean, the cell median, the count and the share closed within 24 hours, and dropping cells with fewer than five complaints. Helicopter complaints are excluded from the panel: they are about 2% of complaints, they are not a neighbourhood-level service response, and in Manhattan and Queens they would dominate almost every cell mean. Table 2 and §4.2 report them in full. The panel has 5,407 cells across 75 board codes (the 59 statutory districts plus 16 park, airport and "Unspecified" codes) and 78 months, with a median of 688 complaints per cell.

### 3.3 Borough demographics

Our demographic covariates are borough-level ACS values, so they take five distinct values. Any regression of a board- or cell-level outcome on them has an effective sample of five, however many cells it uses. An earlier version of this study regressed cell means on these covariates with heteroskedasticity-robust (HC1) standard errors and reported $t$ statistics with thousands of degrees of freedom; that inference was not valid. We instead report Spearman rank correlations across the five boroughs with exact permutation $p$-values. For comparison we also show the cell-level OLS slope on standardized borough poverty with standard errors clustered by borough and a $t(4)$ reference distribution, noting that five clusters is too few for reliable cluster-robust inference. We do not fit models with several borough covariates, which would put four parameters on five data points.

### 3.4 Decompositions

We decompose the Bronx-Manhattan difference in mean resolution time, and in the share closed within 24 hours, into a composition part (different mixes of agency, or of complaint type × descriptor) and a rate part (different resolution times within the same category), using the symmetric Kitagawa (1955) decomposition.

We compute Theil's T on mean resolution time and decompose it, nested, into between-borough, between-board-within-borough and within-board (across months) components (Theil, 1967). Because the cell level mixes month-to-month variation into "within", we also decompose the 59 pooled statutory-board means, where "within borough" can only mean differences between boards. Boards are equally weighted. The formulas follow `factor_factory.engines.inequality.TheilEngine`, reproduced inline because the engine expects a count-outcome panel (see `AUDIT.md` §6).

### 3.5 Spatial analysis

We compute global Moran's $I$ on the pooled mean resolution time of each community board, using row-standardized $k$-nearest-neighbour weights for $k = 4$, 6 and 8 and 999 permutations, and classify boards into LISA categories (Anselin, 1995) with $k = 6$. Board locations are representative points from `nyc-geo-toolkit` (`centroids_from_boundaries(layer='community_district', representative=True)`), which always fall inside the polygon. Of the 75 board codes, 59 match the geometry layer; the park, airport and "Unspecified" codes drop out. A few records carry a board code from another borough (Marble Hill and Rikers Island); each board is assigned its majority borough.

### 3.6 Temporal structure

We decompose the city-wide monthly mean (helicopter complaints excluded) with STL (period 12, robust; Cleveland et al., 1990) and run PELT change-point detection on the monthly mean and on monthly volume.

## 4. Results

### 4.1 Borough distributions

**Table 2. Resolution time by borough, all complaints, 2020-01 to 2026-06.**

| Borough | Complaints | Median (h) | p90 (h) | ≤ 24 h | > 7 days | Mean (h) | Helicopter share | Mean excl. helicopter (h) | Poverty (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bronx | 1,426,989 | 1.27 | 12.1 | 94.2% | 1.59% | 13.0 | 0.05% | 12.2 | 26.4 |
| Brooklyn | 1,199,187 | 0.77 | 8.0 | 92.7% | 2.81% | 31.5 | 1.13% | 10.7 | 18.4 |
| Manhattan | 1,211,946 | 0.68 | 52.6 | 87.8% | 6.29% | 82.0 | 4.67% | 13.0 | 15.7 |
| Queens | 920,420 | 0.95 | 10.5 | 92.6% | 3.53% | 59.3 | 2.69% | 8.0 | 12.7 |
| Staten Island | 104,823 | 0.73 | 12.2 | 91.4% | 2.75% | 35.3 | 0.78% | 12.1 | 11.2 |

*Note.* Complaint-level statistics (`artifacts/borough_distribution.parquet`). Poverty from ACS 2018-2022.

The typical complaint closes quickly in every borough: medians run from 0.68 hours in Manhattan to 1.27 hours in the Bronx, and at least 87.8% of complaints in every borough close within a day. The mean is a poor summary of this distribution. City-wide, the mean (44.0 hours) is three times the 90th percentile (14.8 hours), and complaints open longer than 24 hours, 8.1% of the total, account for 96% of all resolution hours. Ranked by mean, the Bronx is fastest and Manhattan slowest; ranked by median, the order reverses.

![Figure 1 — City-wide monthly mean and median resolution time and complaint volume, 2020-2026, excluding helicopter complaints.](../artifacts/figures/figure-1-temporal.png)

### 4.2 Routing agency

**Table 3. Resolution time by routing agency and borough.**

| Borough | NYPD median (h) | NYPD p90 (h) | NYPD ≤ 24 h | DEP median (h) | Helicopter (EDC) median (h) | Helicopter share of total hours |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bronx | 1.22 | 10.2 | 95.7% | 62.3 | 983 | 6% |
| Brooklyn | 0.67 | 2.9 | 99.9% | 67.1 | 825 | 66% |
| Manhattan | 0.55 | 2.4 | 100.0% | 63.8 | 840 | 85% |
| Queens | 0.81 | 4.0 | 99.7% | 40.7 | 1,029 | 87% |
| Staten Island | 0.63 | 2.3 | 99.9% | 58.9 | 2,530 | 66% |

*Note.* `artifacts/agency_mix.json`. Helicopter share of total hours = helicopter complaints' resolution hours as a share of all resolution hours in the borough.

Helicopter complaints explain the borough means. They take a median of 34 to 105 days to close, so although they are under 5% of complaints in every borough, they make up 85% of Manhattan's total resolution hours and 87% of Queens'. Manhattan files 56,649 of them over the period; the Bronx files 736. A Kitagawa decomposition of the Bronx-Manhattan mean gap (−69.0 hours) by agency attributes 113% of it to agency mix and −13% to differences within agency; by complaint type × descriptor, 115% is composition. With helicopter complaints set aside, borough means run from 8.0 hours (Queens) to 13.0 hours (Manhattan), with the Bronx at 12.2.

Within NYPD, which handles 91% of complaints, the ordering is the reverse of the headline in the earlier version of this study. Bronx complaints have the highest median (1.22 hours vs 0.55 in Manhattan) and by far the longest tail: 4.3% stay open longer than a day, against 0.0-0.3% in the other boroughs, and the 90th percentile is 10.2 hours against 2.3-4.0 elsewhere. The tail is concentrated in place and time. Of the 59,561 Bronx NYPD complaints open more than a day, 92.7% are in community board 12, where 12.0% of NYPD noise complaints stayed open that long; no other board in the city exceeds 1.4%. And 57.3% of them fall in five months (July and August 2021, February and May 2022, January 2025), which show up as the dips in Figure 3. We have not investigated the episodes. They could reflect backlogs or precinct closing practices rather than response times on the street, and 311 closing timestamps record administrative closure, not when an officer arrived. In the 24-hour measure the two effects partly cancel: the Bronx closes 6.4 percentage points more complaints within a day than Manhattan, the composition term contributes +10.3 points (far fewer DEP and helicopter complaints), and the within-agency term contributes −3.9 points.

DEP complaints take two to three days at the median in every borough except Queens (1.7 days), with no clear pattern by borough income.

### 4.3 Borough demographics

**Table 4. Borough poverty and resolution time.**

| Statistic | Excluding helicopter | All complaints |
| :--- | ---: | ---: |
| Spearman ρ, poverty vs mean (N = 5) | +0.3 ($p = .683$) | −0.6 ($p = .350$) |
| Spearman ρ, poverty vs median (N = 5) | +0.5 ($p = .450$) | +0.5 ($p = .450$) |
| Spearman ρ, poverty vs ≤ 24 h share (N = 5) | +0.2 ($p = .783$) | +0.7 ($p = .233$) |

*Note.* Exact permutation $p$-values over all 120 orderings (`artifacts/equity_borough.json`).

None of the borough-level associations is distinguishable from chance, and with five boroughs none could be unless the ranking were perfect. The cell-level OLS slope of mean resolution time on standardized borough poverty (helicopter complaints excluded) is $\beta = -1.28$ hours per +1 SD. With HC1 standard errors it looks precise, $t(5405) = -6.17$. With standard errors clustered by borough it is $t(4) = -1.01$, $p = .369$, 95% CI [−4.80, 2.24]. The first number reflects pseudo-replication, not evidence. The borough data cannot tell us whether resolution time is related to poverty, race or age structure.

![Figure 3 — Share of complaints closed within 24 hours and mean resolution time by borough, 2020-2026, excluding helicopter complaints.](../artifacts/figures/figure-3-borough-trajectories.png)

### 4.4 Inequality decomposition

**Table 5. Theil T decomposition of mean resolution time (helicopter complaints excluded).**

| Level | Theil T | Between boroughs | Between boards, within borough | Within board, across months |
| :--- | ---: | ---: | ---: | ---: |
| Board × month cells (5,407) | 0.396 | 11.6% | 39.0% | 49.4% |
| Pooled board means (59 statutory boards) | 0.183 | 28.7% | 71.3% | — |

*Note.* `artifacts/theil.json`. Units equally weighted.

At the cell level, about half of the inequality is month-to-month variation inside a board, which says little about spatial equity. Pooling each board over the full period removes it. Across the 59 statutory boards, 28.7% of the inequality in mean resolution time lies between boroughs and 71.3% between boards in the same borough. Pooled board means range from 3.3 to 33.0 hours. Because Theil's T on means is sensitive to the long tail, these shares describe where long-running complaints concentrate more than where the typical complaint is handled.

### 4.5 Spatial structure

**Table 6. Moran's $I$ for pooled board means, $k$-nearest-neighbour weights (999 permutations).**

| $k$ | Mean neighbour distance (km) | Moran's $I$ | Expected $I$ | $z$ | $p_{\text{perm}}$ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 3.73 | +0.546 | −0.017 | 6.94 | < .001 |
| 6 | 4.25 | +0.511 | −0.017 | 8.01 | < .001 |
| 8 | 4.76 | +0.478 | −0.017 | 8.76 | < .001 |

Mean resolution time is positively autocorrelated across community boards at every $k$: boards with slow closing times sit next to other slow boards. With $k = 6$, LISA labels 9 boards high-high (7 in Manhattan, 2 in Brooklyn), 3 low-low (all in the Bronx), 1 high-low and 46 not significant at $p < .05$; 6 of the 13 local tests survive a Benjamini-Hochberg false-discovery-rate correction (Benjamini & Hochberg, 1995). An earlier version of this study reported no clustering, but it used 1, 2 and 5 km distance bands under which most boards had no neighbour at all (0.44 on average at 2 km), so that test had almost nothing to work with.

![Figure 4 — LISA classification of community boards, $k = 6$ nearest neighbours, pooled 2020-2026.](../artifacts/figures/figure-4-lisa.png)

The high-high cluster in Manhattan is consistent with the DEP share being highest there (11.0% of non-helicopter complaints, against 2.1% in the Bronx), since DEP complaints take days. We have not tested that link at board level.

### 4.6 Temporal structure

**Table 7. STL decomposition and PELT change-points, city-wide monthly mean, helicopter complaints excluded** (`artifacts/stl_summary.json`, `artifacts/changepoints.json`).

| Quantity | Value |
| :--- | ---: |
| Seasonal variance share | 3.8% |
| Trend variance share | 0.6% |
| Residual variance share | 91.1% |
| Seasonal peak-to-trough amplitude | 14.4 h |
| Seasonal peak / trough | February / July |
| PELT change-points, resolution / volume | none / none |

Month-to-month noise dominates the city-wide series; seasonality explains under 4% of its variance. PELT finds no structural break in either series, including at the COVID-19 wave-1 window (March-June 2020).

![Figure 2 — STL decomposition of city-wide monthly mean resolution hours, 2020-2026, excluding helicopter complaints.](../artifacts/figures/figure-2-stl.png)

## 5. Discussion

### 5.1 What we found

Almost every noise complaint in New York is closed within a day, and the typical one within about an hour, in every borough. The large borough differences in mean resolution time come from a few complaint types with very slow closure. Helicopter complaints alone, closed by EDC after weeks, turn Manhattan from the fastest borough at the median into the slowest on the mean. Set them aside and the boroughs look alike on average.

The one clear borough difference in ordinary police-handled complaints runs against the Bronx: NYPD noise complaints there have a longer tail than anywhere else, almost all of it in community board 12 and much of it in a handful of months, which looks more like episodic backlogs than a steady difference in service. Whether that is slower service or a difference in how complaints are closed in the record, these data cannot say.

Across boards, mean resolution time is spatially clustered, with slow boards in Manhattan and fast ones in the Bronx, probably reflecting where DEP complaints concentrate.

### 5.2 What we cannot say

We cannot say whether resolution time is related to neighbourhood poverty, race or age. Our only demographic data are five borough values, and five points cannot support that analysis. A tract- or board-level ACS join would. Closing timestamps measure administrative closure, not when a problem was addressed, and they mean different things at different agencies. No result here is causal.

### 5.3 Limitations

1. **Measurement.** `closed_date` records when the complaint was closed in the system. For NYPD that usually follows a patrol response; for EDC it does not follow any response.
2. **Aggregation.** Borough-level demographics are the binding constraint (§4.3).
3. **Geometry.** The spatial analysis covers the 59 statutory boards; park, airport and "Unspecified" codes are excluded.
4. **Helicopter exclusion.** Excluding helicopter complaints from the panel is a judgment call that changes the means substantially. Table 2 reports both versions.
5. **Multiple comparisons.** We report three Moran's $I$ specifications and 59 local LISA tests. The global results are far from any threshold at every $k$; for LISA we report how many boards survive a Benjamini-Hochberg correction.
6. **Engine coverage.** We used `factor_factory`'s STL and change-point engines and its Theil formulas; we did not use its `panel_reg` or `spatial` engines, because of the API friction documented in `AUDIT.md` §6.

## 6. Conclusion

Across 4.86 million noise complaints from 2020 to mid-2026, New York closes the typical complaint within about an hour in every borough. The large gap in borough means that motivated this study (Manhattan slow, the Bronx fast) is mostly helicopter complaints, which one agency closes after weeks. For complaints handled by NYPD, the Bronx has the longest tail, almost entirely in one community board and largely in a few months. Borough-level data cannot tell us whether resolution time tracks neighbourhood demographics; answering that needs demographic data at the board or tract level.

## References

Anselin, L. (1995). Local indicators of spatial association — LISA. *Geographical Analysis, 27*(2), 93-115.

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society: Series B, 57*(1), 289-300.

Cleveland, R. B., Cleveland, W. S., McRae, J. E., & Terpenning, I. J. (1990). STL: A seasonal-trend decomposition procedure based on loess. *Journal of Official Statistics, 6*(1), 3-73.

Kitagawa, E. M. (1955). Components of a difference between two rates. *Journal of the American Statistical Association, 50*(272), 1168-1194.

Minkoff, S. L. (2016). NYC 311: A tract-level analysis of citizen-government contacting in New York City. *Urban Affairs Review, 52*(2), 211-246.

O'Brien, D. T., Sampson, R. J., & Winship, C. (2015). Ecometrics in the age of big data: Measuring and assessing "broken windows" using large-scale administrative records. *Sociological Methodology, 45*(1), 101-147.

Theil, H. (1967). *Economics and information theory*. North-Holland.

U.S. Census Bureau. (2023). *American Community Survey 5-year estimates, 2018-2022* [Data set]. data.census.gov.

Vo, L. T. (2018, June 29). They played dominoes outside their apartment for decades. Then the white people moved in and police started showing up. *BuzzFeed News*. https://www.buzzfeednews.com/article/lamvo/gentrification-complaints-311-new-york

Wheeler, A. P. (2018). The effect of 311 calls for service on crime in D.C. at microplaces. *Crime & Delinquency, 64*(14), 1882-1903.

## Appendix A. Engine-audit cross-check

| Quantity | Primary (this manuscript) | Factor-factory cross-check |
| :--- | :--- | :--- |
| STL seasonal amplitude | 14.39 h (`statsmodels.tsa.seasonal.STL`) | — (engine expects a count-outcome Panel) |
| Theil $T$, pooled board means | 0.1831 (inline math) | Same formula as `TheilEngine` (equal-weighted units) |
| Moran's $I$, $k = 6$ | +0.511 ($p_{\text{perm}} < .001$; 999 reps; row-standardized $k$-NN) | — (engine expects per-record lat/lon) |

See `AUDIT.md` §6 for the engine and adapter inventory.
