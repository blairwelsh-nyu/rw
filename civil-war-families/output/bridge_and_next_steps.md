# Bridge test in six states, two full-population checks, and what could give a sharper test

Scripts: `code/19_cohort_literacy.py`, `code/20_bridge_missing_men.py`, `code/21_black_population_change.py`.

## 1. Bridge test, six states

**Loss measure.** Rosters with fates are public for North Carolina only among the six hearing
states. Losses are therefore measured from the 1860 and 1870 full counts as "missing men": the fall
in the male-to-female ratio of whites who were of military age in 1861–65, by county.

- The cohort's sex ratio fell from 1.014 men per woman in 1860 to 0.825 in 1870. For children too
  young to serve it moved from 1.048 to 1.007.
- In North Carolina the measure correlates 0.43 with the roster's all-cause death rate (85
  counties) and 0.16 with the roster's record quality. It is a usable loss measure.
- 368 counties after dropping very small ones and large boundary changes.

**Result.** No relationship between missing men and Klan violence across the six states.

| Exposure (per SD, within state) | Any violent mention | Log(1 + mentions) | Poisson count |
|---|---|---|---|
| Missing men, military-age cohort | −0.003 (p = 0.92) | +0.001 (p = 0.99) | +0.23 (p = 0.13) |
| Missing boys, children (placebo) | −0.003 (p = 0.89) | −0.003 (p = 0.95) | −0.02 (p = 0.86) |

State fixed effects; controls for log white population 1860, log Black males 1870, Black share.

**The states disagree in sign.** Log mentions per SD of missing men: North Carolina +0.33
(p = 0.01), South Carolina +0.71 (p = 0.04), Mississippi +0.25 (p = 0.21), Florida +0.31
(p = 0.37), Georgia −0.26 (p = 0.02), Alabama −0.67 (p = 0.003).

**Reading.** Missing men are concentrated in white-majority upcountry counties (one SD goes with a
7.5-point lower Black share, p < 0.001). The Klan was an upcountry movement in the Carolinas and
partly a Black Belt movement in Alabama. The state coefficients most likely reflect that geography,
not wartime losses. The North Carolina sign here is positive and significant where the roster
measure was not, so even within one state the answer depends on the measure. The county-level
bridge is not supported.

## 2. Cohort literacy, full populations

Linked samples keep about 15% of men and carry false links. This check uses everyone enumerated in
1880 in the six states (1.93 million Black and 2.09 million white people aged 10–59) and compares
cohorts within county.

- Black cohorts of school age in 1868–71 (aged 15–24 in 1880), heavy-Klan vs other counties,
  relative to those aged 30–59: +0.4 points (SE 1.1) and +0.3 points (SE 0.8).
- Nothing for men or women separately, for whites, or for Black minus white.
- The 95% interval rules out a literacy loss larger than about 2 points for the exposed cohorts.
- One wrinkle: in the 1870 census itself, Black 15–19-year-olds in higher-index counties were
  0.9 points less literate per SD (p = 0.03). The 1870 census was taken during the Klan years.

**Reading.** A precise null. The 6-point literacy gap at the South Carolina boundary is not a
general feature of heavy-Klan counties as this index defines them.

## 3. Black population change, 1870–80

Change in log Black population aged 10–59 in heavy-Klan counties relative to others in the state:
−2.9 points (p = 0.32); relative to whites in the same county, −1.7 points (p = 0.59). No sign
that Black families left heavy-Klan counties in aggregate.

## 4. What the pattern says

Five tests now use the hearing-mention index as exposure: linked outcomes to 1900, sons in 1940,
cohort literacy, population change, and the bridge. Only the occupational-score gap of about 2% is
distinguishable from zero. Either the long-run effects of Klan violence at county level are small,
or the index does not measure violence well. The second is likely enough that the first cannot be
concluded: the index records where the committee took testimony, covers six states, and has zero
for two thirds of counties.

## 5. Options for a sharper test

A design cannot be picked for the size of the effect it returns. What can be improved is
measurement, power, and how close the outcome sits to what the Klan was trying to do. In order of
expected value:

1. **Political outcomes.** The Klan's purpose was to stop Black men voting Republican. County
   returns for 1868, 1872 and 1876, Black officeholders, and 1867 registration are the outcomes
   where an effect should be largest and soonest. Long-run versions: disfranchisement-era turnout
   and Black registration around 1960. County returns are in ICPSR study 1, which needs a login.
2. **A real incident measure.** Replace text mentions with counted events: the Equal Justice
   Initiative's Reconstruction-era county counts (1865–76), the Freedmen's Bureau outrage reports
   that Chyn, Haggag and Stuart are digitising, or federal Enforcement Act prosecutions by district.
   This is the single change most likely to move every result above. Availability unverified.
3. **Persistence of violence.** 1868–71 Klan activity as a predictor of lynching after 1882 and of
   1920s Klan chapters. Both outcomes are public at county level (the VCU chapter file; lynching
   inventories), neither needs linking, and it is the natural "violence and history" question.
   Whether it has been done systematically for the Reconstruction Klan is unverified.
4. **The South Carolina boundary, done properly.** It remains the only comparison with a
   quasi-experimental element and the only place a clear effect appeared. Worth verifying the
   adjacent-county list, adding political outcomes, and extending to sons in 1940.
5. **Better links.** Race-matched crosswalks or the Census Tree would cut false links and add
   women. This raises power for every linked estimate but cannot fix a weak exposure measure.
6. **Named victims.** Linking victims and witnesses to their 1870 households compares families
   within a county. It needs census names, hence the restricted licence.

For Study A the equivalent step is unchanged: the family-level test needs names (restricted
licence) and a Klan roster (Ang and Chinoy, or the public chapter file at county level).
