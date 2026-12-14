# Stage 2. Pilot results

Written 14 December 2026. Every number below was produced by the scripts in `code/` and is stored in
`pilot_output/`. The replication data were read from a scratch directory outside the repository; no
survey data or coordinates are committed.

## Verdict

Against the brief's decision table the pilot is **mixed, and closest to "Diagnostic A matters and B does
not"**, with three studies and several departures from the brief's design (listed at the end).

| Study | A: uniform interval includes zero where the pointwise one did not | B: more than 5% of placebo draws beat the published t |
|---|---|---|
| Brazys and Kotsadam (ISQ 2020) | Yes | No (3.9% to 4.4%) |
| Unfried and Kis-Katos (JPR 2023) | No over radius alone; yes once the casualty threshold is searched too | No (2.2%) |
| Acharya, Blackwell and Sen (JOP 2016) | Not applicable | Marginally, for the headline outcome (5.6%); no for the other two (0.4% to 3.7%) |

Reasoning. The search adjustment does what was expected: critical values rise from 1.96 to between 2.4
and 2.9, and that is enough to change one headline result outright and a second under a wider search.
The placebo, used as the brief defines it, rarely overturns a published t statistic. It does show in all
three studies that the published standard errors reject pure noise too often (8% to 20% at a nominal
5%), and in the one Afrobarometer study spatial standard errors move the t statistic from -2.27 to about
-1.6. So the evidence for a spatial-inference problem is in the rejection rates and the alternative
standard errors, not in the brief's "share of placebo draws" rule. For the one-article plan this means
the common spine holds, but the headline statistic for Diagnostic B should probably be the placebo
rejection rate of the published standard error, with the placebo p-value alongside.

Nothing in the pilot suggests an error in a published study. All three headline estimates were
recovered from the posted files.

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
matches the exposure's spatial correlogram only roughly and understates its clustering at the shortest
distances (first distance bin 2.37 against 3.27), so this percentage is also likely too favourable to
the published result.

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

## What the pilot implies for the paper

1. Search adjustment matters at realistic grid sizes, and published radius sweeps are read pointwise.
2. A stationary noise field does not mimic a buffer-based exposure. For survey-exposure designs the
   placebo probably needs to re-randomise the sites or events and rebuild the buffers.
3. The placebo flags any failure of the published standard errors, not only spatial ones. Reporting it
   next to robust and spatial standard errors separates the two.
4. Researcher choices other than radius (here, a casualty threshold) belong in the same band.

## Departures from the brief

- Four pilot slots were planned; three were run. No grid-cell study was piloted: the candidate examined
  (Nemeth, Mauslein and Stapley, JOP 2014) is a multi-covariate logit of a hotspot indicator with no
  single headline exposure.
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
