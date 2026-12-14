# Stage 2. Pilot results

Written 14 December 2026; re-randomisation placebo and grid-cell pilot added the same day. Every number below was produced by the scripts in `code/` and is stored in
`pilot_output/`. The replication data were read from a scratch directory outside the repository; no
survey data or coordinates are committed.

## Verdict

With the re-randomisation placebo added, **both diagnostics change the conclusion in both
survey-exposure studies**, which is the brief's condition for the full article. The grid-cell slot is
filled by Pierskalla, De Juan and Montgomery, whose headline reproduces exactly and survives the
placebo.

| Study | A: uniform interval includes zero where the pointwise one did not | B: placebo draws beating the published t, noise field | B: same, sites or events re-randomised | Published standard error rejects placebo at nominal 5% |
|---|---|---|---|---|
| Brazys and Kotsadam (ISQ 2020) | Yes | 3.9% to 4.4% | 10.9% to 14.8% | 8% (noise); 16% to 20% (re-randomised) |
| Unfried and Kis-Katos (JPR 2023) | No over radius alone; yes once the casualty threshold is searched too | 2.2% | 5.2% to 6.6% | 10% (noise); 16% to 18% (re-randomised) |
| Acharya, Blackwell and Sen (JOP 2016) | Not applicable | 5.6% for the headline outcome; 0.4% to 3.7% for the other two | Not applicable | 16% to 20% |
| Pierskalla, De Juan and Montgomery (BJPS 2019), grid cells | Not applicable | 0.6% and 1.1% (two headline exposures) | Not applicable | 9% to 13% |
| Carter, Shaver and Wright (JOP 2019), grid cells | Not applicable | Not assessed: my estimate is not significant and is unverified | Not applicable | 15% to 18% |

Reasoning. The search adjustment raises critical values from 1.96 to between 2.4 and 2.9, enough to
change one headline result outright and a second under a wider search. A stationary noise field
understated the problem for buffer exposures, as suspected: once the placebo moves the actual sites or
events and rebuilds the buffers, the share of placebo draws beating the published t rises above 5% in
both survey studies, clearly for Brazys and Kotsadam and narrowly for Unfried and Kis-Katos. In all five
studies the published standard errors reject placebo exposures 8% to 20% of the time at a nominal 5%.
The one-article plan therefore holds on this evidence: the placebo is the common spine, built from a
noise field for district and grid designs and from re-randomised sites for survey-exposure designs, with
the uniform band added for the latter. The Unfried and Kis-Katos result is close to the 5% line and
rests on 500 draws, so it should not be leaned on.

Nothing in the pilot establishes an error in a published study. The four headline estimates checked
against published or posted numbers were recovered. The Carter, Shaver and Wright estimates could not be
checked against the published table.

## Simulation check

`code/sim_check.py`; 400 replications per scenario; true effect zero; 600 clusters; exposure is the log
count of clustered events within each radius; published radius 25 km; ten-radius grid.

| Scenario | Pointwise test at the fixed radius | Pointwise test at the best radius | Uniform band | Placebo test |
|---|---|---|---|---|
| Outcome independent across clusters | 4.8% | 22.8% | 6.5% | 4.0% |
| Outcome spatially correlated, range 50 km | 32.0% | 63.8% | 42.8% | 3.0% |
| Outcome spatially correlated, range 150 km | 40.8% | 70.8% | 56.5% | 2.5% |

Monte Carlo standard error is about 1.1 points at 5%.

- The uniform band controls the search when clusters are independent (6.5% against 22.8% for unadjusted
  search). It does not protect against spatial correlation in the outcome when it is built from a
  cluster-level bootstrap; a spatial block version would be needed there, as the brief anticipated.
- The placebo test holds its size in all three scenarios and is somewhat conservative under spatial
  correlation.
- Mean sup-t critical value: 2.55.

## Brazys and Kotsadam (2020), "Sunshine or Curse?"

Afrobarometer respondents, 36 countries; FDI projects within 50 km; estimand is the difference between
"active" and "inactive" project coefficients on having paid a bribe; standard errors clustered by survey
location. The archive supplies the exposure at every radius from 1 to 100 km, and the paper's own Figure
2 already sweeps all 100 radii with pointwise p-values. The design has no time window.

![Brazys and Kotsadam exposure curve](pilot_output/fig_brazys.png)

| Quantity | Value |
|---|---|
| Reproduction, Table 1 Model 1 | active 0.0099 (0.0041), inactive 0.0229 (0.0051), N = 100,688, 8,776 locations; identical to the authors' posted log |
| Difference at 50 km | -0.0131, se 0.0058, t = -2.27 |
| Pointwise 95% interval | -0.0244 to -0.0018 |
| Sup-t critical value, ten-radius grid | 2.61 (pairs cluster bootstrap, 1,999 draws); 2.58 (multiplier) |
| Search-adjusted interval at 50 km | -0.0288 to 0.0027 |
| Grid points with the published sign | 10 of 10 |
| Grid points excluding zero | 7 of 10 pointwise; 0 of 10 under the uniform band |
| Authors' full 1 to 100 km sweep | critical value 2.82; 79 of 100 exclude zero pointwise, 1 of 100 under the band |
| Moran's I of residuals (5 nearest neighbours) | 0.080, z = 12.6 |
| t with Conley standard errors | -1.61 (100 km), -1.56 (500 km) |
| t with large spatial clusters | -1.65 (1-degree cells), -1.59 (2-degree cells), -1.54 (country) |
| Placebo draws with larger absolute t | 3.9% (maximum-likelihood parameters), 4.4% (calibrated parameters) |
| Placebo rejection rate at nominal 5% | 7.6% and 8.1% |

Placebo construction. The exposure is a pair of indicators, so the placebo has two stages: a noise field
decides which locations are near any project, and a second decides which of those are "active", with
counts matched within country. Gaussian maximum likelihood on the indicators understated their spatial
clustering (Moran's I of the placebo 0.60 against 0.79 for the real "near any project" indicator), so a
second version calibrates the latent field to the exposure's correlogram. Even that reaches only 0.65: a
buffer indicator is almost perfectly correlated inside the buffer and drops sharply beyond it, a shape an
exponential field cannot reproduce. The placebo percentages are therefore likely too favourable to the
published result. Published exposure varies over survey rounds at 434 locations; the placebo is fixed by
location, and the real exposure coded the same way gives t = -2.00 (6.9% to 7.3% of placebo draws beat
that).

## Unfried and Kis-Katos (2023), "The heterogeneous effects of conflict on education"

DHS, 31 countries; years of schooling on the number of childhood years with at least 1,000 deaths within
50 km (UCDP GED); household, country-cohort and age-sex fixed effects; DHS weights; clustered by region.
The archive supplies exposure at 25, 50, 100 and 200 km and at eight casualty thresholds, and no
alternative windows. The radius grid is therefore four points, all above the 10 km floor for DHS.

![Unfried and Kis-Katos exposure curves](pilot_output/fig_unfried.png)

| Quantity | Value |
|---|---|
| Reproduction, Table 2 | all four columns match the working-paper version (IZA DP 13069) to three decimals |
| Headline, Table 3 column 4 | -0.116, se 0.043, t = -2.69, N = 480,847, 428 regions; matches the working paper |
| Pointwise 95% interval | -0.201 to -0.032 |
| Sup-t critical value, four radii | 2.42 (multiplier bootstrap over regions) |
| Search-adjusted interval, radius search | -0.221 to -0.012 |
| Radii with the published sign | 3 of 4 (25 km: -0.074; 100 km: -0.016; 200 km: +0.025) |
| Radii excluding zero | 1 of 4, pointwise and under the band (50 km only) |
| Sup-t critical value, radius by threshold (32 cells) | 2.93 |
| Search-adjusted interval, radius and threshold search | -0.243 to 0.010 |
| Cells with the published sign; excluding zero | 12 of 32; 4 of 32 pointwise, 0 of 32 under the band |
| Moran's I of residuals | 0.042, z = 9.8 |
| t with Conley standard errors | -2.71 (100 km), -2.77 (500 km) |
| t with large spatial clusters | -2.99 (1-degree cells), -2.69 (2-degree cells), -2.40 (country) |
| Placebo draws with larger absolute t | 2.2% (500 draws) |
| Placebo rejection rate at nominal 5% | 10.2% |

Placebo construction. Exposure varies by location and birth cohort, so the noise is a space-time field
(exponential in space within country, first-order autoregressive across years), thresholded to match each
country's number of high-intensity location-years, then summed over each child's ages. The calibration
matches the exposure's spatial correlogram only roughly: it understates clustering at the shortest
distances (first distance bin 2.37 against 3.27) and year-to-year persistence (0.07 against 0.21), so
this percentage is also likely too favourable to the published result.

## Acharya, Blackwell and Sen (2016), "The Political Legacy of American Slavery"

1,152 Southern counties; share of whites identifying as Democrat (and two other outcomes) on proportion
enslaved in 1860, 1860 covariates, latitude and longitude quadratics, state fixed effects; weighted by
county sample size; conventional standard errors. District design, so only Diagnostic B applies. The
estimates come from the authors' specification and data; they were **not** checked against the published
table, which could not be retrieved.

| Quantity | Democrat | Affirmative action | Racial resentment |
|---|---|---|---|
| Coefficient (se), t | -0.127 (0.043), -2.98 | -0.145 (0.036), -3.98 | 0.463 (0.139), 3.33 |
| Moran's I of residuals (z) | 0.030 (1.8) | 0.019 (1.0) | -0.015 (-0.7) |
| t, heteroskedasticity-robust | -2.50 | -3.81 | 2.76 |
| t, Conley 300 km | -2.26 | -3.58 | 2.54 |
| t, state clusters | -2.45 | -3.46 | 3.01 |
| Placebo draws with larger absolute t, noise fitted to exposure | 5.6% | 0.4% | 2.1% |
| Same, noise fitted net of controls | 5.6% | 0.8% | 3.7% |
| Placebo rejection rate, published standard errors | 19% to 20% | 16% to 17% | 20% |
| Placebo rejection rate, robust standard errors | 11.4% | 8.8% | 8.0% |
| Placebo rejection rate, Conley 300 km | 12.2% | 10.3% | 8.8% |

Here the placebo reproduces the exposure's clustering well (Moran's I 0.76 against 0.80). Residuals show
little spatial correlation, and about half of the excess placebo rejection disappears with
heteroskedasticity-robust standard errors: the top 5% of counties carry 40% of the regression weight. The
placebo is detecting a standard-error problem that is only partly spatial.

## Re-randomisation placebo (survey-exposure studies)

`code/rerand_brazys.py`, `code/rerand_unfried.py`. Each draw moves the real sites or events, rebuilds
the 50 km buffers and refits the published regression.

**Brazys and Kotsadam.** The archive's site file gives 5,953 project coordinates (647 distinct
positions) and no start dates. Buffers rebuilt from it identify exactly the published set of locations
near a project (4,181). Start years were imputed from the published exposure variables; the rebuilt
active and inactive indicators then match the published ones in every location-year, so the published
estimate is recovered exactly (t = -2.27). 1,000 draws per variant.

| Variant | Placebo draws with larger absolute t | Rejection rate at nominal 5% | Mean placebo t | Respondents coded active, inactive (real: 34%, 17%) |
|---|---|---|---|---|
| Relocate: each of 255 site agglomerations moved to a random survey location in the same country | 14.8% | 19.7% | -0.48 | 28%, 12% |
| Shift: all sites moved by one vector of 75 to 300 km | 10.9% | 16.4% | -0.49 | 11%, 6% |

Two caveats. Placebo sites often land where real sites are (74% and 56% of placebo-near locations are
also really near a project), so the placebo is not independent of the real exposure; that may be why the
placebo t statistics are centred below zero. And the imputed start years are the earliest consistent
with the published variables, not the true ones.

**Unfried and Kis-Katos.** Events come from UCDP GED 17.1 (Africa, located at least to second-order
administrative division, best estimate), the version and filter that best match the archive: the
rebuilt exposure equals the published one for 99.4% of individuals. With the rebuilt exposure the
coefficient is -0.116, as published, but t is -3.14 against -2.69, so the standard error is sensitive
to small differences in exposure coding. 500 draws per variant.

| Variant | Placebo draws with larger absolute t | Rejection rate at nominal 5% | Mean placebo t | Mean exposure (real: 0.087) |
|---|---|---|---|---|
| All events moved by one vector of 100 to 400 km | 6.6% | 16.4% | -0.11 | 0.031 |
| Each country's events moved by its own vector | 5.2% | 18.0% | -0.33 | 0.029 |

Moved events fall further from survey clusters than real ones, so placebo exposure is about a third as
common as the real exposure. A placebo that keeps events near populated places would be a better match.

## Pierskalla, De Juan and Montgomery (2019), "The Territorial Expansion of the Colonial State" (grid-cell pilot)

`code/pilot_pdm.py`. 393 grid cells of 50 km in German East Africa, 1890 to 1909 (7,074 cell-years);
logit of colonial station presence on the one-year lags of a Battle Index (exposure to nearby battles)
and a Territorial Control Value, with controls and year dummies; clustered by grid cell. Table 1
Model 1 was read from the article and **reproduces exactly**.

| Quantity | Battle Index | Control Value |
|---|---|---|
| Published coefficient (se) | 0.621 (0.170) | 2.292 (0.590) |
| Reproduced coefficient (se), t | 0.621 (0.170), 3.65 | 2.292 (0.590), 3.89 |
| Moran's I of residuals (cell means, 8 nearest cells) | -0.03, z = -1.3 | same model |
| t, Conley 100 km; 200 km; 400 km | 3.67; 3.48; 2.98 | 3.80; 3.73; 4.30 |
| t, 1-degree cells; 2-degree cells | 3.96; 3.21 | 3.85; 3.35 |
| Fitted noise: range, nugget share, year-to-year correlation | 800 km, 0, 0.35 | 300 km, 0.45, 0.95 |
| Moran's I of exposure, real against placebo | 0.90 against 0.76 | 0.19 against 0.19 |
| Placebo draws with larger absolute t | 0.6% | 1.1% |
| Placebo rejection rate at nominal 5% | 12.6% | 9.0% |

Both headline results survive: the published standard errors over-reject noise by a factor of about
two, but the t statistics are large enough that it does not matter. This gives the reanalysis table a
case where the placebo leaves a conclusion standing. The placebo for the Battle Index is less spatially
clustered than the real index (0.76 against 0.90), so 0.6% is somewhat too favourable.

Cell positions are reconstructed. The archive maps only an alternative 40 km grid, so centroids of the
50 km cells were recovered from the cell numbering, with cell size and origin chosen so the cells fall
inside the mapped colony and the 1909 station cells sit next to the mapped 1909 stations. On the 1890
stations, which were not used in the fit, all 12 station cells lie within 0.4 degrees of a mapped
station cell. Positions are approximate, by roughly a quarter of a cell.

Other candidates examined and set aside: Pierskalla and Hollenbach (APSR 2013; exposure variable
withheld from the archive) and Koren and Sarbahi (ISQ 2018; a pooled logit on more than a million
cell-years, too heavy for 1,000 refits here, and its main table could not be read).

## Carter, Shaver and Wright (2019), "Places to Hide" (grid-cell pilot)

`code/pilot_csw.py`. 64,458 PRIO-GRID cells in 183 countries, one cross-section; number of ethnic groups
in the cell on terrain, with distances to capital and border, cell area, three crop suitability measures
and country fixed effects; clustered by administrative unit (2,237). Specification from the authors'
do-file (Table 1, Models 5 and 6). **The estimates are unverified: the published table could not be
retrieved, and my estimates are not statistically significant, so either the published models are also
insignificant or my sample or specification differs from the authors'.**

| Quantity | Model 5: variance of ruggedness | Model 6: mean ruggedness |
|---|---|---|
| Coefficient (se), t | 0.025 (0.022), 1.14 | 0.002 (0.012), 0.15 |
| Moran's I of residuals (8 nearest cells) | 0.63, z = 341 | 0.63, z = 327 |
| t, heteroskedasticity-robust | 5.77 | 0.67 |
| t, Conley 250 km; 500 km | 1.78; 1.24 | 0.21; 0.15 |
| t, 5-degree cells; 10-degree cells; country | 1.48; 1.08; 1.01 | 0.18; 0.12; 0.11 |
| Fitted noise: range, nugget share | 200 km, 0.05 | 400 km, 0 |
| Placebo rejection rate, administrative-unit clusters | 15.3% | 18.1% |
| Placebo rejection rate, robust standard errors | 68.2% | 77.5% |
| Placebo rejection rate, 5-degree cells; 10-degree cells; country | 17.1%; 11.3%; 11.7% | 24.0%; 13.8%; 12.9% |

The placebo works as intended on a grid: residuals are strongly spatially correlated, unclustered
standard errors reject noise about 70% of the time, and even clustering by administrative unit or
country leaves rejection rates of 12% to 18%. Because the estimate itself is not significant here, the
"changes conclusions" rule cannot be applied. Noise was simulated within countries, with countries of more than
1,500 cells cut into 15-degree longitude bands, which understates long-range dependence.

## What the pilot implies for the paper

1. Search adjustment matters at realistic grid sizes, and published radius sweeps are read pointwise.
2. A stationary noise field does not mimic a buffer-based exposure. Re-randomising the sites or events
   roughly tripled the placebo share in both survey studies. How to move them (and how to keep placebo
   sites near populated places without landing on the real ones) is the main design choice left.
3. The placebo flags any failure of the published standard errors, not only spatial ones. Reporting it
   next to robust and spatial standard errors separates the two.
4. Researcher choices other than radius (here, a casualty threshold) belong in the same band.

## Departures from the brief

- The grid-cell slot is filled by Pierskalla, De Juan and Montgomery (verified), with Carter, Shaver
  and Wright as a second, unverified case. Both are pooled or global grids; neither is the
  single-country cross-section the brief had in mind, and the first uses reconstructed cell positions.
- The radius-by-window grid was limited to what the archives supply. Neither survey design has a
  look-back window, and Unfried and Kis-Katos has four radii. Rebuilding exposure from event data was
  not attempted.
- The uniform band uses a pairs cluster bootstrap for Brazys and Kotsadam and a multiplier bootstrap for
  Unfried and Kis-Katos. No spatial block bootstrap was run, although the residual Moran statistics and
  the simulation both indicate one is needed.
- Covariance is exponential (Matern with smoothness 0.5) with a nugget, fitted within country; Conley
  and Kelly's spatial-basis step was not used.
- The Warren et al. displacement correction was not run. Stage 0 found it does not apply to counts
  within a buffer.
- Unfried and Kis-Katos uses 500 placebo draws, not 1,000.
- Both survey archives include respondent or cluster coordinates posted by the authors. They were used
  from scratch storage only. Whether using them is consistent with the Afrobarometer and DHS access
  terms is for the PI to confirm.
