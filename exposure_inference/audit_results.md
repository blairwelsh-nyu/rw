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
| Pengl, Roessler and Rueda (APSR 2022) | Not yet examined | | |
| Pickbourn, Caraher and Ndikumana (World Development 2022) | Not yet examined | | |

Of the ten studies examined so far, both diagnostics can be run in two, one diagnostic in three, and
neither in five. The usual obstacle is that posted archives omit survey coordinates.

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

## Not yet done

- Pengl, Roessler and Rueda; Pickbourn, Caraher and Ndikumana (listed core, archives not yet examined).
- Huang and Cao (Foreign Policy Analysis 2023): archive has distances and radii from 20 to 50 km, so
  Diagnostic A is feasible. Not in a listed journal.
- The 20 borderline and other-journal studies with an archive.
- The district and grid frame (81 archives, 23 with coordinates or shapefiles). Two grid studies and
  one county study were run in the pilot.
