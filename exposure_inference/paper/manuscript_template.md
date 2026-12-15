---
title: "Inference for Exposure Designs: Radius Search, Spatial Correlation and a Reanalysis of Thirty Studies"
author: "[Author list and affiliations to be set by the PI]"
date: "Draft of 15 December 2026. Not for circulation."
---

## Abstract

A common design in political science links survey respondents, districts or grid cells to nearby events or sites and regresses an outcome on that exposure. Two features of the design threaten inference. The researcher chooses the radius and time window that define exposure, and both exposure and outcome are correlated across space. We apply two diagnostics to thirty published studies using their replication files: a simultaneous confidence band over the grid of exposure definitions, and a placebo that replaces the exposure with spatial noise of the same structure. Across {{N_B}} headline regressions, a placebo exposure with no effect is significant at the 5% level in a median of {{MED_REJ}} of draws. Search over the radius matters less: with nested radii the adjusted critical value is usually between 2.1 and 2.6. The most frequent avoidable problem is clustering below the level at which exposure varies. Most headline results survive. We recommend reporting the placebo rejection rate, clustering at the level of the exposure, and a uniform band when several definitions were tried.

## 1. Introduction

Much recent work on the local effects of conflict, aid, mining, investment and historical shocks rests on one design. A unit with a known location (a survey respondent, a sampling cluster, a district, a grid cell) is assigned an exposure computed from the locations of events or sites: the number of battles within 50 km in the past year, an active mine within 25 km, the share of a district's population enslaved in 1860. An outcome is then regressed on that exposure with controls and fixed effects. We call these exposure designs. They are attractive because geocoded surveys such as Afrobarometer and the Demographic and Health Surveys (DHS) and geocoded event data such as ACLED and UCDP GED can be merged at low cost, and because historical maps supply plausibly predetermined variation.

Two inference problems come with the design. The first is search. The radius and the time window that define exposure are rarely fixed by theory, several are usually tried, and the reported test statistic is read as if one had been fixed in advance. The second is spatial correlation. Exposure is smooth in space by construction, because neighbouring units share most of their buffers, and outcomes are spatially correlated for reasons unrelated to exposure. Standard errors clustered on the sampling cluster or left unclustered then understate uncertainty.

Neither problem is new. Schutte and Donnay (2014) estimate effects over a grid of spatial and temporal windows; Lewis and Topal (2023) and Luetke, Svallfors and Boyle (2026) show that survey-exposure results change with radius and window; Lee, Rogers and Soifer (2025) document the parallel problem for areal units. Kelly (2019, 2021) and Conley and Kelly (2025) show that regressions of one spatially correlated variable on another produce inflated t statistics in the economics literature on historical persistence, and propose a spatial-noise placebo. What has been missing is evidence on how much either problem matters for published political science, and a statement of what researchers using the design should report.

This article supplies both. We assembled two frames of candidate studies, 137 survey-exposure studies and 113 cross-sectional district or grid studies, and applied two diagnostics to every study whose replication archive permitted it. The first diagnostic is a uniform (sup-t) confidence band over the grid of exposure definitions, which states what the published estimate means after the search. The second is Conley and Kelly's spatial-noise placebo, applied to the published specification and standard error unchanged. Thirty studies yielded at least one result, and {{N_B}} yielded a placebo.

We report four findings.

First, published standard errors are too small on average. Across {{N_B}} headline regressions, a placebo exposure that has no effect by construction is significant at the 5% level in a median of {{MED_REJ}} of draws, with a range from {{MIN_REJ}} to {{MAX_REJ}}. The rate exceeds 10% in {{N_REJ_GT10}} of {{N_B}}.

Second, most headline results survive. In {{N_SHARE_GT5}} of {{N_B}} regressions more than 5% of placebo exposures produce a t statistic at least as large as the published one, and in {{N_ALT_FALL}} the estimate is significant with the published standard error and not with at least one spatial or coarser-cluster alternative.

Third, search over the radius matters less than is often supposed. Estimates at nested radii are highly correlated, so the critical value that accounts for the search is typically 2.1 to 2.6 and reaches 2.9 only when a second dimension is searched as well. The adjustment changes conclusions for results near the conventional threshold and where the published definition is the best of those tried.

Fourth, the most common avoidable problem is neither of these. Several studies assign exposure at the level of a location or district and report standard errors that are not clustered at that level. Clustering there changes more conclusions in our sample than the radius adjustment does.

A simulation shows why the two diagnostics are not substitutes. The uniform band restores nominal size when outcomes are independent across locations and fails when they are spatially correlated; forming the band from spatial blocks helps and does not solve the problem. The placebo test holds its size in every design we tried.

The contribution is evidence and guidance, not new theory. The band is max-t inference over a family of specifications (Montiel Olea and Plagborg-Møller 2019), and the placebo is Conley and Kelly's. We adapt both to the exposure design, measure their consequences in published work, and say which of them a researcher should lead with.

## 2. The design and its two problems

### 2.1 Setup

Let unit $i$ have location $s_i$ and outcome $y_i$. Exposure is a function of the event or site data $E$, a radius $r$ and a window $w$:

$$x_i(r,w) = g\left(\{e \in E : d(s_i, e) \le r,\ t_e \in w\}\right),$$

where $g$ is a count, an indicator or a sum of intensities. The published regression is

$$y_i = \beta(r,w)\, x_i(r,w) + z_i'\gamma + \varepsilon_i,$$

estimated at a chosen $(r^*, w^*)$, with standard errors clustered on some grouping $c(i)$, usually the survey's sampling cluster. In the district variant $x_i$ is a fixed historical or geographic attribute of the unit and there is no radius, but the regression and the inference problem are the same.

The parameter $\beta(r,w)$ changes with the definition. A count within a small buffer omits events in the surrounding ring, which are correlated with the count when events cluster in space, so the coefficient at a small radius absorbs part of the effect of the ring (Baek et al. 2016). A grid of estimates is therefore a grid of different pseudo-true parameters, and stability across the grid is not by itself evidence of robustness.

### 2.2 Search

Suppose the researcher considers definitions $j = 1, \dots, J$ and reports the one with the largest absolute t statistic, or reports one and shows the others as robustness. Under the null that every $\beta_j$ is zero, the probability that at least one $|t_j|$ exceeds 1.96 is above 5%, by an amount that depends on the correlation among the estimates. For nested buffers that correlation is high, so a Bonferroni or Holm correction, as offered in the matched wake analysis software of Schutte and Donnay, is far too conservative. The joint distribution of the estimates gives the exact adjustment.

### 2.3 Spatial correlation

Write the cluster-robust variance as a sum over clusters of squared scores. It is consistent if scores are uncorrelated across clusters. Exposure is spatially smooth: two sampling clusters 10 km apart share most of a 50 km buffer. If the regression error is also spatially correlated, because of omitted geography, economic structure or regional history, then scores are correlated across neighbouring clusters and the variance is understated. Fixed effects for large regions remove variation between regions and leave the correlation within them. Kelly (2019) showed in simulation that regressing one spatial noise series on another gives t statistics far above nominal levels, and Conley and Kelly (2025) report that few of 30 persistence studies in leading economics journals approach conventional significance once this is accounted for.

### 2.4 What exists

Two bodies of work come closest. On search, matched wake analysis (Schutte and Donnay 2014) estimates a matched difference-in-differences effect for every space-time window and displays the grid, for event-on-event designs. Suzuki (2022) re-aggregates grid cells and counts significant specifications. Butts (2023) and Pollmann (2026) estimate effects as a function of distance with pointwise intervals, in difference-in-differences and design-based settings; Butts notes that presenting alternative rings as robustness is misleading. Comess, Ho and Warren (2026) treat the radius as an unknown parameter in a hierarchical model. None gives a simultaneous band for the cross-sectional regression of a survey outcome on a buffer exposure, and none audits published estimates.

On spatial correlation, the placebo has been used to defend single results in political science (Fouka and Voth 2023; Homola, Pereira and Tavits 2024), with assumed spatial parameters, and Galindo-Silva (2026) applies a fitted version to one survey-exposure design. We found no systematic application to political science exposure designs. Lee, Rogers and Soifer (2025) treat the related problem of the choice of areal unit and recommend theoretical justification of the unit; our diagnostics concern inference once the unit is fixed.

## 3. Two diagnostics

### 3.1 Diagnostic A: a uniform band over exposure definitions

For each definition $j$ we estimate the published regression and keep the cluster scores. Let $\hat\beta_j$ be the estimate, $\hat\sigma_j$ its cluster-robust standard error and $\psi_{gj}$ the contribution of cluster $g$ to $\hat\beta_j - \beta_j$, so that $\hat\sigma_j^2 = \sum_g \psi_{gj}^2$ up to the usual degrees-of-freedom factor. The sup-t critical value $c$ is the 95th percentile of

$$\max_j \left| \sum_g \xi_g \psi_{gj} \right| / \hat\sigma_j, \qquad \xi_g \sim N(0,1) \text{ independently},$$

over 9,999 draws (a Gaussian multiplier bootstrap; Montiel Olea and Plagborg-Møller 2019). The band is $\hat\beta_j \pm c\,\hat\sigma_j$. It covers all $J$ parameters jointly with probability 95%, and $|t_j| > c$ is a test that accounts for the search over the $J$ definitions. Because the same multipliers are applied to every definition, the correlation among nested buffers is used in full. In one study we compared the multiplier band with a pairs cluster bootstrap and obtained critical values of 2.58 and 2.61.

Three points of interpretation matter. The band adjusts only for the definitions in the grid; a grid that understates what was tried gives too small a critical value. The band inherits the properties of the cluster-robust variance beneath it, so it does not correct for spatial correlation, and it is unreliable with few clusters. And the band covers a set of different parameters (Section 2.1); it licenses the statement that the estimate at $r^*$ is distinguishable from zero after the search, not that the effect is the same at every radius.

### 3.2 Diagnostic B: a spatial-noise placebo

The placebo asks how often the published test rejects when exposure is replaced by a variable that has the spatial structure of the real exposure and no relation to the outcome. For each study:

1. Regress exposure on the published controls and fixed effects and average the residual by location.
2. Fit an exponential covariance with a nugget to the location-level residuals by Gaussian maximum likelihood, within blocks (countries or regions) where the sample spans several.
3. Draw 1,000 Gaussian fields with the fitted covariance at the study's locations, scale each to the standard deviation of the residualized exposure, and use it in place of exposure.
4. Re-estimate the published specification with the published standard error for each draw.

We report two numbers. The placebo rejection rate is the share of draws significant at the 5% level; if the published standard error is right for a regressor with this spatial structure, it is 5%. The placebo share is the share of draws whose absolute t statistic is at least as large as the published one; it is a randomization p-value for the published estimate that does not rely on the standard error. We also report Moran's I of the residuals and the published t statistic recomputed with Conley (1999) standard errors at several bandwidths and with coarser clusters.

Our implementation departs from Conley and Kelly's in one respect that should be stated. Their procedure first removes a low-dimensional spatial trend from the treatment and includes that trend in every refit. We refit the published specification unchanged, because the object of the audit is the test the authors reported. Our placebo therefore answers a narrower question (is the published standard error adequate for a regressor with this spatial structure?) and not the question of what the best specification would be.

A Gaussian field is a poor match when exposure is a rare indicator or a skewed count. Where the archive allowed it we used a second placebo that keeps the real events or sites and moves them: all events are shifted by a common random vector, or agglomerations of sites are relocated to randomly drawn survey locations in the same country, and exposure is rebuilt each time. This preserves the marginal distribution and clustering of the real exposure. It was possible in two studies.

### 3.3 Simulation

Table 2 reports rejection rates under a true effect of zero in a synthetic design: 600 survey clusters in a 700 km square, events from a clustered point process, exposure equal to the log count within each of ten radii from 5 to 100 km, and an outcome that is either independent across clusters or half spatial (exponential covariance with a range of 50 or 150 km). There are 400 replications.

**Table 2. Rejection rates under a true effect of zero (nominal 5%).**

{{TABLE2}}

With independent outcomes, a cluster-robust test at a fixed radius is correctly sized ({{SIM_FIX_IND}}), choosing the best of ten radii rejects {{SIM_SEARCH_IND}} of the time, and the uniform band brings this back to {{SIM_UNI_IND}}, with a mean critical value of {{SIM_CRIT}}. With spatially correlated outcomes the fixed-radius test rejects {{SIM_FIX_SP50}} to {{SIM_FIX_SP150}} of the time before any search, and the uniform band rejects {{SIM_UNI_SP50}} to {{SIM_UNI_SP150}}. Summing scores over spatial blocks before forming the band lowers this to between {{SIM_B_SP_LO}} and {{SIM_B_SP_HI}}, and with few blocks the band over-rejects even when outcomes are independent ({{SIM_B100_IND}} with 49 blocks, {{SIM_B175_IND}} with 16). The placebo test, which rejects when the placebo share is below 5%, has a rejection rate between {{SIM_PLA_LO}} and {{SIM_PLA_HI}} in all three designs.

The two diagnostics address different problems, and only the placebo addresses the larger one.

## 4. The reanalysis

### 4.1 Frames

We built two frames by structured search of fourteen political science and development journals from 2012 to 2026, supplemented by prominent studies elsewhere. The survey-exposure frame lists 137 studies that link geocoded survey respondents to events or sites by distance: 33 on conflict exposure and 104 on other exposures (aid projects, mines, foreign investment, infrastructure). The district and grid frame lists 113 cross-sectional studies in which a spatially smooth attribute of a district, homeland or grid cell is the regressor of interest, most of them on historical legacies. Both are candidate frames and not censuses: several publishers' sites could not be read, and many entries were confirmed from abstracts, working papers or replication code. The frames and the verification status of every entry are in the replication materials.

**Table 1. Coverage.**

| Frame | Studies listed | Archive located | Results obtained | Placebo |
|---|---|---|---|---|
| Survey exposure | 137 | 32 | 12 | {{N_SURVEY_B}} |
| District and grid | 113 | 81 (23 with coordinates or a shapefile) | 18 | {{N_DIST_B}} |

### 4.2 What could be run

For each study with an archive we reproduced the headline regression from the authors' code and data and then applied whichever diagnostics the archive allowed. Diagnostic A needs exposure at several definitions, or coordinates and the event data from which to build them. Diagnostic B needs coordinates.

The binding constraint was data. Survey archives rarely include coordinates, because Afrobarometer and DHS geocodes are distributed under restricted terms; five survey-exposure studies post them. Most others give exposure at one radius, or at several radii without coordinates, which permits Diagnostic A alone. District and grid archives usually include coordinates or a shapefile. Studies were also excluded where the archive held code without data, or where the design was a regression discontinuity, a staggered difference-in-differences or a nonlinear multilevel model.

Thirty studies yielded a result: {{N_B}} with a placebo, twelve with a grid of definitions, and a further group for which only clustering could be examined. Reproduction was exact or close against a posted log, table or working paper for {{N_EXACT}} of the {{N_B}} placebo regressions. The remainder are marked unverified: they come from the authors' code and data, and we could not compare them with the printed tables. Where the published model is a logit, ordered probit or generalized additive model, we used a linear or polynomial counterpart and say so. One headline regression per study was selected for the summary tables; other specifications are in the replication materials.

## 5. Results

### 5.1 Search over the exposure definition

**Table 3. Diagnostic A: uniform band over the grid of exposure definitions.**

{{TABLE3}}

*Note:* "Significant one at a time" counts cells with $|t| > 1.96$; "under the band" counts cells with $|t|$ above the sup-t critical value. Standard errors are clustered as published.

Figure 2 shows two cases. In Brazys and Kotsadam (2020) the published contrast at 50 km has a t statistic of -2.27; seven of ten radii are significant one at a time and none is beyond the band, whose critical value is 2.61. In Huang and Cao (2023) the published estimate at 20 km remains outside the band across the authors' own sweep of 31 radii, although only three of the 31 do.

![Estimates across radii with pointwise intervals and the uniform band. The open circle marks the published radius.](figures/fig2_exposure_curves.png)

Across the table the critical value is between 2.1 and 2.6 whenever the grid is a set of nested radii. A published t statistic above about 2.7 is therefore safe from this adjustment in every case we examined. The adjustment changes the conclusion in three kinds of case: results close to the conventional threshold (Brazys and Kotsadam; the local corruption outcome in Knutsen et al.); results where the published definition is the most favourable of those available (Reny and Newman, where two of five definitions remain); and results where two dimensions were searched.

The last case is illustrated by Unfried and Kis-Katos (2023), the one study besides Kaila, Nawo and Son for which dated events and coordinates allowed a second dimension. Rebuilding exposure from UCDP GED over four radii and six age ranges gives a published-cell t statistic of {{U_T}}. The critical value is {{U_CRIT_R}} over the radii alone, {{U_CRIT_W}} over the age ranges alone, and {{U_CRIT24}} over the 24 cells. The published cell survives either dimension alone and not the two together; {{U_POINT24}} of 24 cells are significant one at a time and {{U_BEYOND24}} under the band. The estimates are concentrated at 50 km and at early ages, and the published cell is not the largest in the grid.

The Kaila, Nawo and Son grid shows a limit of the method. With 22 clusters and a highly skewed exposure, cells far from the published one reach absolute t statistics of 5 to 8 for outcomes that are not significant at the published cell. The band cannot be better than the variance estimate beneath it.

### 5.2 Spatial correlation

**Table 4. Diagnostic B: spatial-noise placebo, one headline regression per study.**

{{TABLE4}}

*Note:* "Placebo share" is the share of placebo exposures with $|t|$ at least as large as the published one. "Placebo rejection" is the share significant at the 5% level with the published standard error. For Brazys and Kotsadam and for Unfried and Kis-Katos the placebo moves the real sites or events; elsewhere it is Gaussian noise with a fitted covariance. Alternatives are Conley standard errors at several bandwidths and coarser clusters.

![Share of placebo exposures that are significant at the 5% level with the published standard error.](figures/fig1_placebo_rejection.png)

Figure 1 orders the studies by placebo rejection rate. No study is at or below the nominal 5%. In {{N_REJ_LE22}} of {{N_B}} the rate is between 7% and 22%; in the remaining {{N_REJ_GT22}} it is between 30% and 55%. Over-rejection is largest where exposure is a smooth regional gradient and controls are sparse. In Ziblatt, Hilbig and Bischof (2024) the rate is 71% without controls and 19% with controls and state effects; in Gingerich and Vogler (2021), for land inequality, it is 55%, with fitted noise that has a range of 400 km and no nugget.

Over-rejection is not always spatial in origin. In Wang (2021) the fitted noise is nearly unstructured and the placebo still rejects about 35% of the time, because 43 clusters carry province effects and fifteen cluster-level controls. The placebo detects any failure of the standard error for a regressor that varies as exposure does, which is the relevant property.

A high rejection rate does not imply that a result fails. The placebo share exceeds 5% in {{N_SHARE_GT5}} regressions: {{LIST_SHARE_GT5}}. Figure 3 compares the published t statistic with the smallest obtained under the alternatives. In {{N_ALT_FALL}} regressions the estimate is significant as published and falls below 1.96 under at least one alternative: {{LIST_ALT_FALL}}. Both conditions hold in {{N_BOTH}} ({{LIST_BOTH}}). For the large majority the published conclusion stands with a wider interval.

![Absolute t statistic with the published standard error and the smallest among Conley and coarser-cluster alternatives.](figures/fig3_alternative_se.png)

Several studies already do what the diagnostics recommend. Haffert (2022) and Bautista et al. (2023) report Conley standard errors, Harada, Ito and Smith (2024) control flexibly for location, and Pengl, Roessler and Rueda (2022) report a spatial two-stage estimate alongside the regression we examined.

### 5.3 Clustering below the level of the exposure

While reproducing the studies we found a simpler problem several times. Exposure is assigned at the level of a survey location or district, and standard errors are heteroskedasticity-robust or default errors at the level of the respondent.

**Table 5. Standard errors not clustered at the level at which exposure varies.**

{{TABLE5}}

*Note:* Linear models are used for the Tuki studies in place of ordered probit; none of the rows for those studies is a reproduction of a published table.

In Homola, Pereira and Tavits (2020), whose result has been debated in print on other grounds (Pepinsky, Goodman and Ziller 2024; Homola, Pereira and Tavits 2024), the t statistic for out-group intolerance moves from -3.88 with default errors to -1.70 when clustered on the 150 districts at which distance to a camp is measured. In Tuki (2024) the published two-stage least squares estimate has a t statistic of {{T24_T}} with default errors and {{T24_TD}} with district clusters, and the first-stage F statistic falls from {{T24_F}} to {{T24_FD}}. For Wang, Pearson and McCauley (2022) the published town clusters are the level of the exposure, and the coarser clusters in the table are a spatial robustness check of the kind in Section 5.4.

This problem requires no coordinates to detect or to fix, and in our sample it changes more conclusions than the radius adjustment.

### 5.4 Combining the diagnostics

The simulation implies that a band formed from sampling-cluster scores is too narrow when outcomes are spatially correlated. Where coordinates were available we recomputed the band with scores summed over latitude-longitude cells and countries.

**Table 6. Uniform band with scores summed over spatial blocks. Entries: t of the published cell; critical value; cells beyond the band.**

{{TABLE6}}

The critical value hardly changes with the grouping. The standard error does. Brazys and Kotsadam and Pengl, Roessler and Rueda lose significance one at a time under any spatial grouping, consistent with their placebo shares of 14.8% and 12.0%. Unfried and Kis-Katos, whose published clusters are already regions, is unchanged.

Four survey studies give exposure at several radii and no coordinates. For these the band can be formed from the administrative units in the archive.

**Table 7. Uniform band with coarse clusters, studies without coordinates. Entries: t of the published cell; critical value; cells beyond the band.**

{{TABLE7}}

Knutsen et al. (police bribes) and Huang and Cao hold at every level. The four Wang, Pearson and McCauley outcomes hold with town clusters and not with region or country clusters, and Pickbourn, Caraher and Ndikumana lose every radius with district clusters. Country groupings here have 15 to 33 groups, where the simulation shows the band over-rejects, so a failure at that level is informative and a pass is weak evidence.

### 5.5 Displacement of survey coordinates

DHS cluster coordinates are displaced by up to 2 km in urban areas and 5 km in rural areas, with 1% of rural clusters displaced by up to 10 km (Burgert et al. 2013). Warren et al. (2016) propose regression calibration for distance-based covariates. We adapted it to a buffer count in the one DHS study where exposure could be rebuilt, replacing each location-year exposure indicator by its average over 40 candidate true positions drawn from the displacement rule. In Unfried and Kis-Katos at 50 km the coefficient is {{U_NAIVE_B50}} before and {{U_CAL_B50}} after, with a t statistic of {{U_CAL_T50}} after, and the two exposure measures correlate at {{U_CORR50}}. At radii of 25 km and above, displacement is immaterial in this study. No DHS headline in our sample uses a radius below 10 km.

## 6. What researchers should report

The evidence supports an ordering.

1. **Cluster at the level at which exposure varies, or above it.** If exposure is computed for a survey location, a district or a homeland, the scores are perfectly correlated within that unit by construction. This needs no coordinates.
2. **Report the placebo rejection rate and the placebo share.** These state how often the reported test would reject for a regressor with the spatial structure of the exposure and no effect, and where the estimate falls in that distribution. Where the event or site data are available, a placebo that moves the real events is preferable to Gaussian noise, because it preserves the distribution of the exposure.
3. **Where coordinates cannot be used, report coarser clusters,** with the number of clusters, and read the result with the caution that few clusters call for.
4. **Report the estimate over every definition considered, with a uniform band.** The band is cheap, and with nested radii its cost in power is small. It is an addition to the placebo and not a replacement, because it does not correct for spatial correlation.
5. **State how the definitions relate to the estimand.** A grid of radii estimates different parameters. A claim of robustness to radius needs an argument about which of them the theory concerns.

Archives matter as much as analysis. Most survey-exposure studies could not be examined for spatial correlation because coordinates are withheld under the surveys' access terms. Two practices would permit most of what we did without releasing coordinates: posting exposure at a range of radii and windows, as Wang, Pearson and McCauley and Huang and Cao do, and posting an identifier for a coarse spatial cell. Journals could ask for both.

## 7. Limitations

The reanalysis covers the studies whose archives allowed it, and these are not a random sample of the frames. Survey-exposure studies are under-represented in the placebo results for the reason just given.

Reproduction is verified for a minority of the regressions. Unverified estimates use the authors' code and data, and differences from the printed tables cannot be excluded. In a few studies the estimator differs from the published one, as marked in the tables. We chose one headline regression per study; a different choice would change individual entries.

The Gaussian placebo fits poorly for rare or skewed exposures, and the event-moving placebo was possible in two studies. We refit the published specification without the spatial trend that Conley and Kelly remove, so our rejection rates are not comparable with theirs. A stationary covariance may be too lenient if exposure is close to a spatial unit root (Müller and Watson 2024).

The uniform band relies on the cluster-robust variance and is rough with few clusters. It adjusts for the grid we could construct, which may be smaller than the set of definitions the authors considered and is never larger than what the archive contains. The displacement check rests on one study and on an adaptation of the calibration method that ignores the administrative boundaries respected by the DHS procedure.

Nothing here establishes an error in any study. The diagnostics measure how much uncertainty the reported standard errors leave out, and for most of the studies the answer is: some, and not enough to change the conclusion.

## Data availability

Code and all output files are in the project repository. Replication archives were downloaded from the authors' public deposits. Restricted survey coordinates were read from outside the repository and are not redistributed; no file from which they could be recovered is included.

## References

Acharya, A., M. Blackwell, and M. Sen. 2016. "The Political Legacy of American Slavery." *Journal of Politics* 78 (3).

Baek, J., B. N. Sánchez, V. J. Berrocal, and E. V. Sanchez-Vaznaugh. 2016. "Distributed Lag Models: Examining Associations between the Built Environment and Health." *Epidemiology*. doi:10.1097/EDE.0000000000000396.

Bautista, M. A., F. González, L. R. Martínez, P. Muñoz, and M. Prem. 2023. "The Geography of Repression and Opposition to Autocracy." *American Journal of Political Science*. doi:10.1111/ajps.12614.

Blair, R. A. 2022. "Civil War and Citizens' Demand for the State: An Empirical Test of Hobbesian Theory." *British Journal of Political Science* 52 (4): 1748-1768. doi:10.1017/S0007123421000193.

Brazys, S., and A. Kotsadam. 2020. "Sunshine or Curse? Foreign Direct Investment, the OECD Anti-Bribery Convention, and Individual Corruption Experiences in Africa." *International Studies Quarterly*. doi:10.1093/isq/sqaa072.

Burgert, C. R., J. Colston, T. Roy, and B. Zachary. 2013. *Geographic Displacement Procedure and Georeferenced Data Release Policy for the Demographic and Health Surveys.* DHS Spatial Analysis Reports No. 7.

Butts, K. 2023. "JUE Insight: Difference-in-Differences with Geocoded Microdata." *Journal of Urban Economics* 133. doi:10.1016/j.jue.2022.103493.

Charnysh, V. 2022. "Explaining Out-Group Bias in Weak States: Religion and Legibility in the 1891/1892 Russian Famine." *World Politics*. doi:10.1017/S004388712100023X.

Comess, S., D. Ho, and J. L. Warren. 2026. "Modelling Spatial Heterogeneity in Exposure Buffers and Risk: A Hierarchical Bayesian Approach." *Journal of the Royal Statistical Society: Series C*. doi:10.1093/jrsssc/qlag020.

Conley, T. G. 1999. "GMM Estimation with Cross Sectional Dependence." *Journal of Econometrics* 92 (1): 1-45.

Conley, T. G., and M. Kelly. 2025. "The Standard Errors of Persistence." *Journal of International Economics* 153. doi:10.1016/j.jinteco.2024.104027.

De Juan, A., F. Haass, C. Koos, S. Riaz, and T. Tichelbaecker. 2024. "War and Nationalism: How WW1 Battle Deaths Fueled Civilians' Support for the Nazi Party." *American Political Science Review*. doi:10.1017/S000305542300014X.

Dower, P. C., E. Finkel, S. Gehlbach, and S. Nafziger. 2018. "Collective Action and Representation in Autocracies: Evidence from Russia's Great Reforms." *American Political Science Review*. doi:10.1017/S0003055417000454.

Fouka, V., and H.-J. Voth. 2023. "Collective Remembrance and Private Choice: German-Greek Conflict and Behavior in Times of Crisis." *American Political Science Review* 117 (3): 851-870.

Galindo-Silva, H. 2026. "Environmental Threat and the Nation: Earthquake Risk, Distributive Priority, and Expressive Attachment." arXiv:2606.18087.

Gingerich, D. W., and J. P. Vogler. 2021. "Pandemics and Political Development: The Electoral Legacy of the Black Death in Germany." *World Politics*. doi:10.1017/S0043887121000034.

Haffert, L. 2022. "The Long-Term Effects of Oppression: Prussia, Political Catholicism, and the Alternative für Deutschland." *American Political Science Review*. doi:10.1017/S0003055421001040.

Hager, A., and H. Hilbig. 2019. "Do Inheritance Customs Affect Political and Social Inequality?" *American Journal of Political Science*. doi:10.1111/ajps.12460.

Harada, M., G. Ito, and D. M. Smith. 2024. "Destruction from Above: Long-Term Legacies of the Tokyo Air Raids." *Journal of Politics*.

Homola, J., M. M. Pereira, and M. Tavits. 2020. "Legacies of the Third Reich: Concentration Camps and Out-group Intolerance." *American Political Science Review*. doi:10.1017/S0003055419000832.

Homola, J., M. M. Pereira, and M. Tavits. 2024. "Fixed Effects and Post-Treatment Bias in Legacy Studies." *American Political Science Review* 118 (1): 537-544. doi:10.1017/S0003055423001351.

Huang, Z., and X. Cao. 2023. "The Lure of Technocracy? Chinese Aid and Local Preferences for Development Leadership in Africa." *Foreign Policy Analysis*. doi:10.1093/fpa/orad010.

Kaila, H., L. Nawo, and H. H. Son. Forthcoming. "Unpacking the Links between Conflict and Child Health: Evidence from a Foreign Insurgency." *Economic Development and Cultural Change*. doi:10.1086/740156.

Kelly, M. 2019. "The Standard Errors of Persistence." CEPR Discussion Paper 13783.

Kelly, M. 2021. "Persistence, Randomization, and Spatial Noise." CEPR Discussion Paper 16609.

Knutsen, C. H., A. Kotsadam, E. H. Olsen, and T. Wig. 2017. "Mining and Local Corruption in Africa." *American Journal of Political Science*. doi:10.1111/ajps.12268.

Lankina, T., and A. Libman. 2021. "The Two-Pronged Middle Class: The Old Bourgeoisie, New State-Engineered Middle Class, and Democratic Development." *American Political Science Review*. doi:10.1017/S000305542100023X.

Lee, D. W., M. Rogers, and H. D. Soifer. 2025. "The Modifiable Areal Unit Problem in Political Science." *Political Analysis* 33 (4): 412-424. doi:10.1017/pan.2025.2.

Lewis, J. S., and S. A. Topal. 2023. "Proximate Exposure to Conflict and the Spatiotemporal Correlates of Social Trust." *Political Psychology* 44 (3): 667-687. doi:10.1111/pops.12864.

Luetke, M., S. Svallfors, and E. H. Boyle. 2026. "Measuring the Impact of Armed Conflict on Population Health: A Guide for Researchers." *Population and Development Review* 52 (3): 1092-1131. doi:10.1111/padr.70047.

Mazumder, S. 2018. "The Persistent Effect of U.S. Civil Rights Protests on Political Attitudes." *American Journal of Political Science*. doi:10.1111/ajps.12384.

Montiel Olea, J. L., and M. Plagborg-Møller. 2019. "Simultaneous Confidence Bands: Theory, Implementation, and an Application to SVARs." *Journal of Applied Econometrics* 34 (1): 1-17.

Müller, U. K., and M. W. Watson. 2024. "Spatial Unit Roots and Spurious Regression." *Econometrica* 92 (5).

Pardelli, G., and A. Kustov. 2022. "When Coethnicity Fails." *World Politics*. doi:10.1017/S0043887121000241.

Pengl, Y. I., P. Roessler, and V. Rueda. 2022. "Cash Crops, Print Technologies, and the Politicization of Ethnicity in Africa." *American Political Science Review*. doi:10.1017/S0003055421000782.

Pepinsky, T. B., S. W. Goodman, and C. Ziller. 2024. "Modeling Spatial Heterogeneity and Historical Persistence: Nazi Concentration Camps and Contemporary Intolerance." *American Political Science Review* 118 (1): 519-528. doi:10.1017/S0003055423000072.

Pickbourn, L., R. Caraher, and L. Ndikumana. 2022. "Does Project-Level Foreign Aid Increase Access to Improved Water Sources? Evidence from Household Panel Data in Uganda." *World Development*. doi:10.1016/j.worlddev.2022.105994.

Pierskalla, J., A. De Juan, and M. Montgomery. 2019. "The Territorial Expansion of the Colonial State: Evidence from German South West Africa." *British Journal of Political Science*. [Title to be checked.]

Pollmann, M. 2026. "Causal Inference for Spatial Treatments." *Econometrica* 94 (5). doi:10.3982/ECTA21571. [Publication details from a secondary listing.]

Reny, T. T., and B. J. Newman. 2018. "Protecting the Right to Discriminate: The Second Great Migration and Racial Threat in the American West." *American Political Science Review*. doi:10.1017/S0003055418000448.

Schutte, S., and K. Donnay. 2014. "Matched Wake Analysis: Finding Causal Relationships in Spatiotemporal Event Data." *Political Geography* 41: 1-10.

Suzuki, A. 2022. "Uncertainty in Grid Data: A Theory and Comprehensive Robustness Test." arXiv:2202.03241.

Tuki, D. 2024. "Violent Conflict and Hostility Towards Ethnoreligious Outgroups in Nigeria." *Terrorism and Political Violence*. doi:10.1080/09546553.2023.2285939.

Tuki, D. 2026a. "Assessing the Impact of Violent Conflict on Attitudes toward Military Rule in Nigeria." *Defence and Peace Economics*. doi:10.1080/10242694.2026.2656381.

Tuki, D. 2026b. "Under God's Protective Wings: Does Exposure to Violent Conflict Make Nigerians Value God More?" *Politics and Religion*. doi:10.1017/S1755048326100340.

Unfried, K., and K. Kis-Katos. 2023. "The Heterogeneous Effects of Conflict on Education: A Spatial Analysis in Sub-Saharan Africa." *Journal of Peace Research* 60 (6). doi:10.1177/00223433221099557.

Wang, Y. 2021. "The Political Legacy of Violence During China's Cultural Revolution." *British Journal of Political Science*. doi:10.1017/S0007123419000255.

Wang, X., M. M. Pearson, and J. F. McCauley. 2022. "Foreign Direct Investment, Unmet Expectations, and the Prospects of Political Leaders: Evidence from Chinese Investment in Africa." *Journal of Politics*. doi:10.1086/717849.

Warren, J. L., C. Perez-Heydrich, C. R. Burgert, and M. E. Emch. 2016. "Influence of Demographic and Health Survey Point Displacements on Distance-Based Analyses." *Spatial Demography* 4 (2): 155-173. doi:10.1007/s40980-015-0014-0.

Wilfahrt, M. 2018. "Precolonial Legacies and Institutional Congruence in Public Goods Delivery: Evidence from Decentralized West Africa." *World Politics*. doi:10.1017/S0043887117000363.

Ziblatt, D., H. Hilbig, and D. Bischof. 2024. "Wealth of Tongues: Why Peripheral Regions Vote for the Radical Right in Germany." *American Political Science Review*. doi:10.1017/S0003055423000862.
