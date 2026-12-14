# Full audit: results so far

Started 14 December 2026. This file is updated as studies are added. Numbers come from the scripts in
`code/` (outputs in `audit_output/` and `pilot_output/`). Replication data are read from scratch storage
outside the repository. Pilot studies are described in `pilot_results.md`.

## Status of the listed-journal core studies with an archive (12)

| Study | Reproduction | Diagnostic A (search over radius) | Diagnostic B (placebo, spatial standard errors) |
|---|---|---|---|
| Brazys and Kotsadam (ISQ 2020) | Exact, against posted log | Done: uniform interval includes zero | Done: 10.9% to 14.8% of re-randomised placebos beat the published t |
| Unfried and Kis-Katos (JPR 2023) | Matches working paper | Done: survives radius search, not radius and threshold | Done: 5.2% to 6.6% |
| Knutsen, Kotsadam, Olsen and Wig (AJPS 2017) | Runs; published table not readable from here | Done | Not possible: archive has no coordinates. Coarser clustering only |
| Wang, Pearson and McCauley (JOP 2022) | Exact, against posted log | Done | Not possible: no respondent coordinates. Coarser clustering only |
| Blair (BJPS 2022) | Runs; published table not readable from here | Not possible: one buffer definition, no event file | Done |
| Blair and Roessler (World Politics 2021) | Not run | Not possible: one radius (30 km) | Not possible: no coordinates |
| Frost et al. (World Development 2025) | Not run | Not applicable: exposure is not a buffer | Not possible: no coordinates |
| Isaksson (IO 2020) | Not possible: archive has code only | | |
| DiGiuseppe and Haer (JPR 2023) | Not possible now: the PRIO file server asks for a login | | |
| Andrabi, Daniels and Das (JDE 2026) | Data must be requested | | |
| Pengl, Roessler and Rueda (APSR 2022) | Close, against the authors' posted table (0.0128 (0.0044) against 0.013 (0.004); same N) | Done, with buffers I constructed | Done: 12.0% of placebos beat the published t |
| Pickbourn, Caraher and Ndikumana (World Development 2022) | Runs; published table not readable from here | Done | Not possible: no household coordinates. District clustering only |

Of the twelve studies, both diagnostics can be run in three, one diagnostic in four, and neither in
five. The usual obstacle is that posted archives omit survey coordinates.

## Knutsen, Kotsadam, Olsen and Wig (2017), "Mining and Local Corruption in Africa"

`code/audit_kkow.py`. Afrobarometer; active against inactive mine within 50 km; clustered by survey
cluster. The archive supplies 25, 50, 100 and 200 km. Estimates are unverified against the article.

| Outcome | Difference at 50 km, t | Sup-t critical value | Search-adjusted interval | Radii with same sign; excluding zero pointwise; under the band | t with district; region; country clusters |
|---|---|---|---|---|---|
| Paid bribe to police | 0.074, 5.32 | 2.43 | 0.040 to 0.107 | 4; 3; 3 of 4 | 5.29; 4.33; 3.52 |
| Paid bribe for permit | 0.039, 1.72 | 2.40 | -0.015 to 0.093 | 3; 1; 1 of 4 | 2.41; 2.20; 1.70 |
| Local councillors corrupt | 0.115, 2.19 | 2.41 | -0.011 to 0.241 | 4; 4; 2 of 4 | 2.26; 1.90; 2.40 |
| Police corrupt | 0.006, 0.18 | 2.47 | -0.076 to 0.089 | 4; 1; 1 of 4 | 0.14; 0.12; 0.15 |

The police-bribe result survives the search adjustment and coarser clustering. The local-councillor
result does not survive the search adjustment. At 25 km the police-bribe difference is a third of its
50 km size and not significant (t = 1.19).

## Wang, Pearson and McCauley (2022), "FDI, Unmet Expectations, and the Prospects of Political Leaders"

`code/audit_wpm.py`. Afrobarometer respondents within 50 km of a Chinese FDI project; active against
announced project; clustered by township or village. Table 1 **reproduces exactly** (column 1:
announced 0.059, active -0.019, difference -0.077, F = 21.531, N = 36,744). Exposure was rebuilt at
eight radii from 10 to 100 km from the archive's distance variables; the rebuilt 50 km exposure
returns the published estimate.

| Outcome | Difference at 50 km, t | Sup-t critical value | Search-adjusted interval | Radii with same sign; excluding zero pointwise; under the band | t with region; country clusters |
|---|---|---|---|---|---|
| Economy bad (binary) | -0.077, -4.64 | 2.61 | -0.120 to -0.034 | 8; 8; 7 of 8 | -1.89; -2.04 |
| Economy bad (ordinal) | -0.260, -5.26 | 2.58 | -0.388 to -0.132 | 8; 8; 8 of 8 | -1.90; -2.04 |
| Economy worse in a year (binary) | -0.085, -4.89 | 2.57 | -0.129 to -0.040 | 7; 5; 5 of 8 | -2.14; -2.18 |
| Economy worse in a year (ordinal) | -0.208, -4.08 | 2.59 | -0.341 to -0.076 | 7; 5; 5 of 8 | -1.79; -1.81 |

All four results survive the radius search. Clustering by region or by country (19 countries) cuts
the t statistics from between -4 and -5 to about -2, which points to dependence well beyond the
village. With 19 countries the country-clustered figure is itself imprecise. The forward-looking
outcomes change sign at 10 km.

## Blair (2022), "Civil War and Citizens' Demand for the State"

`code/audit_blair.py`. 4,771 residents of 245 Liberian communities; preference for state, local or UN
security provision on wartime violence near the community (ACLED); district fixed effects; survey
weights with communities as sampling units. Estimates are unverified against the article. Placebo:
1,000 noise fields at the community coordinates.

| Outcome and exposure | Coefficient, t | t with Conley 25; 50; 100 km | Placebo draws with larger absolute t | Placebo rejection rate at nominal 5% |
|---|---|---|---|---|
| Prefers state, number of events | 0.005, 6.04 | 5.97; 6.21; 5.81 | 0.3% | 20.1% |
| Prefers state, any event | 0.145, 4.22 | 4.99; 5.36; 5.23 | 0.1% | 8.6% |
| Prefers state, proximity | 0.038, 3.38 | 3.46; 3.44; 3.36 | 0.2% | 8.1% |
| Prefers local, number of events | -0.004, -5.60 | -6.03; -6.35; -6.46 | 0.7% | 21.5% |
| Prefers local, any event | -0.095, -2.72 | -3.26; -3.55; -3.63 | 2.9% | 10.6% |
| Prefers local, proximity | -0.030, -2.76 | -2.75; -2.47; -2.18 | 1.8% | 8.6% |
| Prefers UN, number of events | -0.000, -0.83 | -0.95; -1.07; -1.08 | 56.0% | 17.5% |
| Prefers UN, any event | -0.050, -3.93 | -4.24; -4.45; -4.55 | 0.1% | 8.1% |
| Prefers UN, proximity | -0.008, -1.49 | -1.42; -1.29; -1.30 | 18.6% | 8.7% |

Every result that is significant as estimated survives the placebo. Residuals show no spatial
correlation (Moran's I between -0.02 and 0.03). The noise matches the proximity measure reasonably
(Moran's I 0.65 against 0.82) and the other two exposures poorly (0.21 against 0.02 for the event
count; 0.03 against 0.19 for the indicator), so those placebo figures are rough.

## Pengl, Roessler and Rueda (2022), "Cash Crops, Print Technologies, and the Politicization of Ethnicity in Africa"

Afrobarometer respondents; the archive includes survey-location coordinates. The exposure is whether
the location lies in a colonial cash-crop area. Script: `code/audit_pengl.py`.

- Reproduction of the first column of the authors' posted table: 0.0128 (0.0044), t = 2.91,
  N = 126,995, 13,075 locations. Posted: 0.013 (0.004), N = 126,995.
- Diagnostic A. The published measure is a polygon. I added buffers of 5 to 100 km around the
  polygons, which is my construction and not the authors'. Critical value 2.44; uniform interval for
  the published measure 0.0021 to 0.0235. All 8 definitions have the same sign; 7 are significant
  one at a time and 6 under the band.
- Diagnostic B. Moran's I of the residuals is 0.090 (z = 17.3). The t statistic falls from 2.91 with
  location clusters to 1.55 to 1.57 with Conley standard errors (100 to 500 km), 1.58 and 1.67 with
  1 and 2 degree cells, and 1.41 with country clusters.
- Noise placebo (1,000 draws; fitted range 50 km, nugget 0.05): 12.0% of placebo exposures give a
  |t| at least as large as the published one. With location clusters the placebo rejects at the 5%
  level 30.4% of the time; with 2 degree cells 12.0%; with country clusters 9.7%.
- The authors' own posted table includes a spatial two-stage column with a smaller coefficient
  (0.003 (0.007)), so the paper does not rest on this column alone.

## Pickbourn, Caraher and Ndikumana (2022), Uganda water projects

Uganda panel households, radii of 1, 5, 10, 15, 20 and 25 km in the archive; no household
coordinates. The published table could not be read from here, so the estimates are unverified.
Script: `code/audit_pick.py`.

- Improved water source (n = 43,057; 1,930 households): significant at 5 of 6 radii one at a time
  and under the band (critical value 2.56; t from 2.96 to 3.72 for 5 to 25 km; 0.43 at 1 km). With
  district clusters (99 districts) only 2 of 6 radii are significant.
- Travel time to water: not significant at any radius.
- Waiting time: significant at 1 and 5 km one at a time, at 5 km only under the band, and the sign
  changes at 25 km.

## Huang and Cao (2023), Chinese aid and preference for experts (Foreign Policy Analysis)

Not in a listed journal. Afrobarometer, no coordinates, but the archive has distances, and the
authors report a sweep of radii from 20 to 50 km. Published table not readable from here, so the
estimates are unverified. The rebuilt exposure equals the archive variables in every row. Script:
`code/audit_hc.py`.

- At 20 km: active minus inactive 0.104 (0.036), t = 2.87 (n = 11,039; 1,299 clusters).
- Authors' sweep, 31 radii: critical value 2.58; uniform interval 0.010 to 0.198; all 31 have the
  same sign; 6 significant one at a time, 3 under the band.
- Grid of 10 to 100 km, 9 radii: critical value 2.64; uniform interval 0.008 to 0.200.
- t with region clusters 3.03; with country clusters 3.21 (15 countries).

## District and grid frame: Diagnostic B across fourteen more studies

Script for all of these: `code/district_b.py`, with one loader per study (`code/audit_dfgn.py`,
`audit_haff.py`, `audit_zhb.py`, `audit_maz.py`, `audit_char.py`, `audit_baut.py`, `audit_ll.py`,
`audit_wilf.py`, `audit_wang.py`). For each regression the table gives the estimate with the published
type of standard error, Moran's I of the residuals, the smallest |t| among the Conley and
coarser-cluster alternatives, the share of 1,000 spatial-noise placebos (500 for Haffert, Wilfahrt, Pardelli and Kustov, and Hager and Hilbig)
with |t| at least as large as the real one, and how often the placebo is significant at the 5% level
(nominal 5%). "Unverified" means the published table could not be read from here.

| Study | Regression | N / locations | Estimate (se) | t | Moran's I, residuals | Smallest alternative t | Placebo share | Placebo rejection | Reproduction |
|---|---|---|---|---|---|---|---|---|---|
| Dower et al. (APSR 2018) | OLS, representation on unrest | 362 / 362 | -3.41 (1.8) | -1.91 | 0.17 | 1.40 | 11.9% | 10.9% | unverified |
|  | reduced form, serf share | 362 / 362 | -11.6 (1.7) | -7.00 | 0.12 | 6.61 | 0.0% | 19.6% | unverified |
|  | first stage | 362 / 362 | 0.275 (0.039) | 7.05 | 0.15 | 4.66 | 0.0% | 21.8% | unverified |
| Haffert (APSR 2022) | Catholic share x Prussia (Conley 50 km published) | 8,370 / 8,370 | -0.0799 (0.021) | -3.82 | 0.42 | 2.52 | 0.2% | 12.2% | unverified |
| Ziblatt, Hilbig and Bischof (APSR 2024) | dialect distance, no controls | 399 / 399 | 0.757 (0.17) | 4.42 | 0.78 | 0.98 | 40.6% | 70.6% | unverified |
|  | dialect distance, controls and state effects | 392 / 392 | 1.17 (0.34) | 3.45 | 0.37 | 1.86 | 1.6% | 18.8% | unverified |
|  | historical measure, controls and state effects | 391 / 391 | 0.472 (0.23) | 2.08 | 0.37 | 0.81 | 19.7% | 21.9% | unverified |
| Mazumder (AJPS 2018) | racial resentment | 2,530 / 2,529 | -0.0901 (0.032) | -2.79 | 0.02 | 2.74 | 0.5% | 7.1% | unverified |
|  | affirmative action | 2,865 / 2,864 | 0.0205 (0.0087) | 2.35 | 0.02 | 1.95 | 4.2% | 8.5% | unverified |
|  | Democratic identification | 2,865 / 2,864 | 0.0277 (0.011) | 2.49 | 0.02 | 2.17 | 2.8% | 9.3% | unverified |
| Charnysh (World Politics 2022) | relief index on Muslim share | 173 / 173 | -1.73 (0.49) | -3.56 | -0.06 | 4.29 | 0.3% | 9.0% | unverified |
|  | months on relief | 188 / 188 | -5.6 (1.7) | -3.33 | -0.11 | 3.27 | 0.2% | 5.1% | unverified |
| Bautista et al. (AJPS 2023) | victims on military presence | 276 / 276 | 2.09 (0.41) | 5.13 | 0.01 | 4.68 | 0.0% | 8.6% | exact |
|  | registration on military presence | 276 / 276 | 9.25 (4.4) | 2.11 | -0.09 | 1.67 | 7.1% | 9.1% | exact |
|  | No share on military presence | 276 / 276 | 2.24 (1) | 2.21 | 0.15 | 2.81 | 6.8% | 10.7% | exact |
|  | registration on log distance to base | 276 / 276 | -2.98 (1.3) | -2.24 | -0.08 | 1.66 | 4.4% | 8.3% | exact |
|  | No share on log distance to base | 276 / 276 | -0.792 (0.31) | -2.59 | 0.15 | 2.78 | 3.3% | 9.9% | exact |
| Lankina and Libman (APSR 2021) | Vanhanen index, region dummies | 2,061 / 2,061 | 0.135 (0.039) | 3.51 | 0.06 | 2.11 | 0.3% | 8.6% | unverified |
|  | effective candidates, region dummies | 2,061 / 2,061 | 0.0152 (0.0026) | 5.74 | 0.19 | 3.03 | 0.0% | 11.5% | unverified |
| Wilfahrt (World Politics 2018) | schools 2002-09, linear model | 14,264 / 14,264 | 0.0379 (0.016) | 2.36 | 0.32 | 1.62 | 11.4% | 18.0% | not comparable (logit published) |
|  | schools 2009-12, linear model | 14,221 / 14,221 | 0.0295 (0.011) | 2.79 | 0.29 | 1.65 | 6.4% | 22.0% |  |
|  | clinics 2009-12, linear model | 10,850 / 10,850 | 0.0612 (0.024) | 2.59 | 0.52 | 2.02 | 2.6% | 9.0% |  |
| Wang (BJPS 2021) | trust in central leaders, minimum controls | 1,690 / 52 | -0.0937 (0.039) | -2.40 | -0.18 | 1.82 | 7.4% | 13.9% | close (posted log -0.0925 (0.0326)) |
|  | trust, full controls | 1,296 / 43 | -0.259 (0.037) | -6.93 | -0.05 | 7.08 | 1.2% | 35.3% | exact |
|  | lacking democracy, full controls | 1,201 / 43 | 1.13 (0.15) | 7.64 | -0.14 | 6.23 | 0.2% | 34.3% | exact |
|  | ever protested, full controls | 1,461 / 43 | -0.0131 (0.0021) | -6.36 | -0.19 | 5.01 | 1.8% | 35.4% | exact |
| Pardelli and Kustov (World Politics 2022) | Afro-descendant share on 1920 state capacity | 4,928 / 4,928 | -0.115 (0.038) | -3.06 | 0.47 | 2.27 | 6.6% | 21.6% | unverified |
|  | public goods on 1920 state capacity | 4,932 / 4,932 | 0.144 (0.025) | 5.82 | 0.34 | 5.35 | 0.0% | 18.2% | unverified |
|  | education quality on Afro-descendant share | 4,928 / 4,928 | -0.255 (0.019) | -13.38 | 0.17 | 10.75 | 0.0% | 16.8% | unverified |
| Hager and Hilbig (AJPS 2019) | women in council, no controls (HC1; authors use default lm errors) | 3,944 / 3,944 | 0.0276 (0.0034) | 8.15 | 0.15 | 2.73 | 0.0% | 54.0% | unverified |
|  | women in council, controls | 3,851 / 3,851 | 0.0111 (0.0036) | 3.04 | 0.07 | 1.85 | 11.4% | 31.0% | unverified |
|  | Rotary female share, controls | 475 / 475 | 0.0636 (0.11) | 0.57 | 0.02 | 0.30 | 60.0% | 5.0% | unverified |
| De Juan et al. (APSR 2024) | NSDAP share, pooled | 7,847 / 1,107 | 1.24 (0.51) | 2.44 | 0.32 | 1.75 | 2.4% | 8.5% | exact (posted 1.235 (0.505)) |
|  | DNVP share, pooled | 7,847 / 1,107 | 1.47 (0.57) | 2.58 | 0.32 | 1.92 | 1.7% | 7.1% | exact (posted 1.469 (0.570)) |
| Gingerich and Vogler (World Politics 2021) | land inequality on Black Death score | 397 / 397 | -0.0527 (0.015) | -3.42 | 0.41 | 3.67 | 26.8% | 54.7% | unverified |
|  | Conservative share 1871 on Black Death score | 382 / 382 | -0.141 (0.035) | -4.05 | 0.19 | 5.28 | 1.6% | 31.8% | unverified |
| Harada, Ito and Smith (JOP 2024) | managers and professionals, 2015 | 2,155 / 2,155 | -0.0397 (0.015) | -2.66 | 0.20 | 2.10 | 2.7% | 15.0% | polynomial version, not the published GAM |
|  | length of residence, 2015 | 2,155 / 2,155 | -0.0535 (0.013) | -4.02 | 0.15 | 3.26 | 0.3% | 10.3% | polynomial version, not the published GAM |
|  | years of education, 2010 | 2,158 / 2,158 | -0.00596 (0.0032) | -1.86 | 0.19 | 1.38 | 13.7% | 12.3% | polynomial version, not the published GAM |
|  | unemployment, 2015 | 2,155 / 2,155 | -0.00328 (0.017) | -0.19 | 0.06 | 0.16 | 88.0% | 7.3% | polynomial version, not the published GAM |
|  | negative control (boys aged 0-4), 2015 | 2,146 / 2,146 | -0.00117 (0.0095) | -0.12 | -0.03 | 0.13 | 90.0% | 7.0% | polynomial version, not the published GAM |

Notes on single studies.

- Dower et al.: the published headline is the instrumental-variable estimate; the ratio of my reduced
  form to first stage is -42.0. The OLS column is not significant here (t = -1.91).
- Haffert: the author already uses Conley standard errors (50 km). Column 1 (Catholic share alone) is
  not significant here (t = -0.71); the paper's argument rests on the interaction.
- Ziblatt, Hilbig and Bischof: without controls the placebo is significant 71% of the time and
  the t statistic falls from 4.42 to about 1 with state clusters or wide Conley bandwidths. With
  controls and state effects the contemporary measure survives (placebo share 1.6%); the historical
  measure does not (19.7%). County centroids were computed from the archive shapefile; one county had
  no match.
- Bautista et al.: exact reproduction of the posted Tables 2 and 3. The reduced forms on military
  presence have placebo shares of 7.1% (registration) and 6.8% (No share); on log distance 4.4% and
  3.3%. The authors report Conley standard errors as a robustness check.
- Lankina and Libman: the exposure is measured for imperial districts and shared by the rayons in
  one district. Clustering on imperial district lowers the t statistics (3.51 to 3.02; 5.74 to 4.06)
  but the results survive.
- Wilfahrt: the published models are logits; a linear probability model is used here, so this is
  not a reproduction. The archive has the exposure at 20, 25 and 30 km. Under a uniform band over
  the three radii, schools 2002-09 is significant at 1 of 3 radii (critical value 2.22), schools
  2009-12 at 3 of 3, clinics at 2 of 3.
- Wang: with full controls the sample has 43 prefectures, province fixed effects and 15
  prefecture-level controls. The placebo there is significant 34% to 42% of the time even though the
  fitted noise is almost unstructured (nugget 0.95), so the over-rejection comes from few clusters
  and many cluster-level regressors, not from spatial correlation. The real t statistics (6 to 8) are
  still beyond almost all placebo draws (shares 0.2% to 1.8%).
- Pardelli and Kustov: the first link (state capacity in 1920 to Afro-descendant share) has a placebo
  share of 6.6% and the placebo is significant 21.6% of the time; the other two links survive.
- Hager and Hilbig: with controls, 11.4% of placebos beat the real t, the placebo is significant 31%
  of the time, and the t statistic falls from 3.04 to between 1.85 and 2.38 under the alternatives.
  The paper also reports other designs, which are not examined here.
- De Juan et al.: exact reproduction of the pooled models in the posted table. Both survive (2.4%
  and 1.7%); with army-corps-district clusters the NSDAP t falls to 1.75.
- Reny and Newman (APSR 2018): no tract coordinates in the analysis file, so only the search over
  the exposure definition is adjusted for (`code/audit_rn.py`, n = 181). The archive has the exposure
  for five definitions of a black neighbourhood (98th to 80th percentile). The published 98th
  percentile gives t = 4.02; critical value 2.41; uniform interval 2.36 to 9.41; all five
  are significant one at a time and 2 under the band. With county clusters (16 counties) the t at
  the 98th percentile is 1.91.
- Gingerich and Vogler: R was installed and the data-management part of the authors' script was run
  unchanged to build the analysis file (397 districts); the regressions are then run in
  `code/audit_gv.py`. Land inequality: 26.8% of placebos beat the real t and the placebo is
  significant 54.7% of the time; the fitted noise has a 400 km range with no nugget, so within
  Germany it is close to a smooth gradient. Conservative vote share survives (1.6%). The script
  defines five versions of the exposure score; t statistics are -3.42, -3.48, -3.46, -3.40, -3.28 for land
  inequality and -4.05, -4.13, -4.13, -4.06, -3.85 for the Conservative share, all beyond the band
  (critical values 2.07 and 2.13).
- Harada, Ito and Smith: the analysis file can be read directly, so R was not needed. The authors
  already control for flexible functions of location. Their polynomial specification is used here
  (`code/audit_har.py`; 300 placebo draws), not the main GAM, so this is not a reproduction. By census
  year, t (placebo share): managers and professionals 1995: -2.94 (1.3%), 2000: -3.46 (0.3%), 2005: -3.27 (1.3%), 2010: -3.13 (0.3%), 2015: -2.66 (2.7%);
  length of residence 2000: -3.32 (0.0%), 2010: -3.74 (0.0%), 2015: -4.02 (0.3%); years of education 2000: -4.58 (0.0%), 2010: -1.86 (13.7%);
  unemployment 1995: 2.11 (6.7%), 2000: 1.13 (28.0%), 2005: 2.08 (7.7%), 2010: 0.19 (84.3%), 2015: -0.19 (88.0%). The negative control is never significant.
- Not possible: Kustov and Pardelli (APSR 2018) and Wucherpfennig, Hunziker and Cederman (AJPS 2016)
  have latitude but no longitude.

## Other survey-exposure studies with an archive (borderline and other journals)

### Kaila, Nawo and Son (Economic Development and Cultural Change, forthcoming), Cameroon

DHS and MICS children in four northern regions; fatalities within 20 km of the survey cluster in the
3 months before the survey. The archive has the exposure for 8 radii (5 to 40 km) and 9 windows
(1 to 24 months), and cluster coordinates posted by the authors, so both diagnostics run. Published
table not read, so the estimates are unverified. Script: `code/audit_kaila.py`; grid in
`audit_output/kaila_grid.csv`.

- Weight-for-height z-score, published specification: -0.00154 (0.00058), t = -2.68; n = 5,606,
  515 survey clusters, 22 departments (the clustering level).
- Diagnostic A over the 72 radius-by-window cells: critical value 2.60; uniform interval
  -0.00304 to -0.00005; 56 of 72 cells have the same sign, 17 are significant one at a
  time and 8 under the band. The largest |t| is 2.97, at 20 km and 6 months.
- Diagnostic B: Moran's I of residuals 0.02; Conley t between 2.72 and 3.00; placebo share
  1.9%; placebo rejection 7.1%.
- Wasting, height-for-age and stunting are not significant at the published specification
  (t = -0.23, -0.52, 0.15), but elsewhere in the grid they reach |t| of 8.4, 5.1 and 5.1.
  The exposure is a very skewed count (most clusters zero, maximum 341 at 20 km and 3 months) and
  there are 22 clusters, so cluster-robust t statistics in the tails of the grid are not reliable.
  The Gaussian placebo does not mimic that skew.

### Tuki (Defence and Peace Economics 2026), Nigeria

Afrobarometer rounds 9 and 10; violent incidents within 10 km of the enumeration area; the archive
also has 30 km. No coordinates. The author's standard errors are robust but not clustered, although
the exposure is shared by the respondents of an enumeration area. Linear models are used here in
place of the ordered probit, so this is not a reproduction. Script: `code/audit_tuki.py`.

- Support for military rule, 10 km: -0.066, t = -2.15 unclustered; -2.21 clustered on rebuilt
  enumeration areas (397); -1.98 on districts (179); -1.59 on states (37).
- 30 km: t = -1.76 unclustered, -1.55 on enumeration areas. Critical value over the two radii 2.24.
- Preference for democracy: not significant at either radius.

### Tuki (Politics and Religion 2026), Nigeria, World Values Survey

Importance of God on violent incidents within 30 km; the archive has 20, 30 and 40 km. No
coordinates or location identifier; standard errors are robust but not clustered. Published table
not read, so unverified. Script: `code/audit_tuki_ng.py` (n = 1,210; 195 rebuilt locations).

- 30 km: t = 6.03 unclustered, 4.66 clustered on rebuilt locations, 3.02 on states (36).
- 20 km: 5.57, 4.43, 3.01. 40 km: 5.12, 3.99, 2.78.
- Critical value over the three radii 2.15: significant at all three under the band.

### Homola, Pereira and Tavits (APSR 2020), distance to concentration camps

Listed in the district frame. EVS respondents (n = 2,075); the exposure is the distance from the
respondent's district to the nearest camp, so it is shared within district. The authors use lm()
with default standard errors. The analysis file has no coordinates, so only clustering is examined.
This study has already been reanalysed in print by others. Script: `code/audit_hom.py`.

- Intolerance: -0.0112; t = -3.88 with default errors, -1.70 clustered on rebuilt districts (150), -1.48 on states (16), -1.42 on nearest camp (10).
- Resentment: -0.1162; t = -6.78 with default errors, -2.59 clustered on rebuilt districts (150), -2.16 on states (16), -2.74 on nearest camp (10).
- Far-right support: -0.0013; t = -2.01 with default errors, -1.36 clustered on rebuilt districts (150), -1.47 on states (16), -1.59 on nearest camp (10).

### Not possible or not applicable

- Wallace, Zepeda-Millan and Jones-Correa (AJPS 2014): one radius, no coordinates.
- Bruederle and Hodler (PNAS 2019): one radius (10 km) for the timed exposure, no coordinates.
- Harding and Nwokolo (AJPS 2024): an interrupted-survey design, not a buffer.
- Newman and Hartman (BJPS 2019): continuous distance in a multilevel ordered logit; zip codes only.
- Schaub and Auer (JCR 2023): distance to a base as an instrument; one definition, no coordinates.
- Di Salvatore et al. (AJPS 2026): difference-in-differences across districts; the exposure is not a
  buffer and a time-invariant placebo is absorbed by the district effects.
- Wegenast, Khanna and Schneider (ISQ 2020): the archive holds no replication files.
- Thomas et al. (JDE 2020): a regression discontinuity at 40 m from an electricity pole, not a buffer.
- Tuki (Terrorism and Political Violence 2024): instrumental-variable models with default errors;
  radii of 20, 30 and 40 km are in the archive but the outcome has to be rebuilt from survey items.
  Not run.
- Tuki (Environment and Security 2026): one radius (10 km), no coordinates.
- Lyall, Blair and Imai (APSR 2013) and Lyall, Shiraito and Imai (JOP 2015): endorsement
  experiments estimated with multilevel Bayesian models, as I understand the design; scripts not
  opened. Not run.
- Yeandle (AJPS 2025): staggered difference-in-differences on grid cells; the archive already holds
  Conley-error results. Not a cross-sectional buffer. Not run.
- Henn (APSR 2023), Christensen (IO 2019), Mueller-Crepon (PSRM 2023): classified from the archive
  file lists only (boundary or panel designs with files of 10 to 500 MB); scripts not opened. Not run.
- Cage and Rueda (AEJ Applied 2016): deposit not located.

## Not yet done

- Borderline and other-journal survey studies: all archives have been opened or classified; see the list above for those not run.
- District and grid frame: 23 archives have coordinates or shapefiles. Three were run in the pilot
  and fourteen here. Gingerich and Vogler and Harada et al. were added after R was installed. Two lack
  longitude. Not run: Mueller-Crepon (2020; Cox
  models and a regression discontinuity); Grasse (2024; geographic regression discontinuity);
  Nemeth et al. (2014; logit for a hotspot indicator on a global grid); Hirose et al. (2017;
  count models predicting attacks). The last four are classified from their scripts or file
  lists, not from a run.
