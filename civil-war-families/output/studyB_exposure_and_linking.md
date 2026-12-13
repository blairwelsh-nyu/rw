# Study B: exposure data and linking

Date: 2026-12-13. Exposure sources inventoried and one counted; no census linking done.

## Headline

- **Named victims in public transcriptions: about 690 counted, perhaps 1,000 in all.** None could be
  linked to the 1870 census, because census names are not public. Linked counts are therefore zero
  so far, and expected counts are below the "few hundred" threshold unless more registers are
  transcribed.
- **The South Carolina federal-intervention boundary is verified from the proclamation texts.**
  Linked sample sizes there are untested.
- **None of the three designs deals with targeting on its own.** See the last section.

## Exposure sources

| Source | Coverage | Named? | County? | Usable now? |
|---|---|---|---|---|
| freedmensbureau.com transcriptions of Bureau "murders and outrages" records | 1865–68; 65 pages for Alabama, Georgia, Louisiana, North Carolina, South Carolina, Tennessee, Texas, Virginia | Yes | Mostly | Downloaded and counted (below). Site licence unverified; pages not committed |
| National Archives originals (RG 105) | 16 jurisdictions, 1865–68 mainly | Yes | Varies | Images only. One secondary count gives 3,972 incidents |
| Smithsonian / NMAAHC transcriptions | Several state registers | Yes | In text | Bulk export unverified; images are FamilySearch copyright |
| Chyn, Haggag and Stuart county outrage counts | 1865–68; about 700 counties; no Arkansas, Mississippi, Florida | No | Yes | Not posted; request |
| Equal Justice Initiative, *Reconstruction in America* | 1865–76; about 2,000 victims | Narrative | No file | No dataset; reuse needs permission |
| Klan hearings, 13 volumes (1872) | NC, SC, GA, AL, MS, FL; 586 witnesses | Yes | In text | Public domain, OCR on archive.org; no coded dataset exists |
| South Carolina Klan trial proceedings (1871–72) | Defendants | Yes | In text | Public domain scan |
| Texas 1868 convention violence report; Louisiana 1869 legislative report | State | Partly | Partly | Public domain scans |
| Mapping Occupation troop posts | 1865–80 | n/a | Post locations | Downloadable |

## Count of the public Bureau transcriptions

`code/03_fb_outrages_count.py`. First-pass counts from the 17 pages laid out as labelled records:

| State | Pages | Incident records | With a named injured person | With county or place |
|---|---|---|---|---|
| Georgia | 9 | 320 | 276 | 229 |
| North Carolina | 2 | 212 | 199 | 210 |
| Tennessee | 1 | 90 | 73 | 90 |
| South Carolina | 1 | 69 | 64 | 9 |
| Texas | 1 | 64 | 38 | 62 |
| Virginia | 3 | 60 | 40 | 60 |
| **Total** | **17** | **815** | **690** | **660** |

A further 48 pages are lists, tables or letters without field labels (Louisiana about 140 table
rows and 100 list items; Texas, Tennessee and Alabama several hundred paragraphs). A reasonable
total is 1,200–1,400 incidents and about 1,000 named people.

Caveats on the count:
- It includes white victims and incidents with Black offenders; race is not yet coded.
- It is a small part of the full registers (about 4,000 incidents).
- Coverage stops in 1868, before the Klan peak of 1869–71.

## Linking prospects

- **Names are required and are not public.** Linking victims or witnesses to 1870 households needs
  the IPUMS restricted licence.
- **Murdered victims are not in the 1870 census.** For them the link has to be to surviving family,
  which the registers rarely name. Assault victims and hearing witnesses are the linkable group.
- **Expected yield.** Records give name and county, rarely age. Published rates for Black men are
  17–20% per decade (Althoff and Reichardt; Gabriel and others), and about 10% of 1870 families
  reach 1940. On about 1,000 named people that is 100–200 found in 1870 and far fewer followed to
  1940. Reaching "a few hundred" needs the full Bureau registers and the 586 hearing witnesses.
- **Forward links are public.** Census Linking Project crosswalks from 1870 are open and include
  Black men. Link rates and balance by race could not be computed here without IPUMS extracts.

## The three designs

**1. Named victims against neighbours.** Feasible only with the restricted licence and new
transcription. Sub-county geography (to define neighbours) is also restricted. Best case is a few
hundred linked households.

**2. South Carolina habeas corpus boundary.** Verified from the texts of Proclamations 200, 201,
203 and 204 (American Presidency Project):
- 12 October 1871: warning, nine counties.
- 17 October: writ suspended in Spartanburg, York, Marion, Chester, Laurens, Newberry, Fairfield,
  Lancaster and Chesterfield.
- 3 November: suspension revoked for Marion; Union warned.
- 10 November: writ suspended in Union.
- Final treated set: Spartanburg, York, Union, Chester, Laurens, Newberry, Fairfield, Lancaster,
  Chesterfield. Marion was treated for 17 days by mistake, which makes it a natural placebo.
- Adjacent untreated counties on 1870 boundaries (from memory, not yet checked against a map):
  Greenville, Abbeville, Edgefield, Lexington, Richland, Kershaw, Darlington, Marlboro, possibly
  Anderson.
- This uses county of residence only, so it needs no names: 1870 Black households in these counties
  can be followed with the public crosswalks. It is the most feasible design on public data.

**3. Neighbouring-county pairs.** Feasible for 1865–68 with the Bureau counts, subject to the
reporting problem below.

## Main threat: does any design handle targeting?

- **Design 1** compares victims with neighbours. It removes place-level targeting but not
  person-level targeting: victims were chosen for political activity, land or success. It does not
  handle the threat without a further comparison group, such as people threatened but not attacked
  (the approach Condra, Jones and Walsh take with averted lynchings).
- **Design 2** compares places where federal force suppressed the Klan with adjacent places. The
  nine counties were chosen because violence there was worst, so it identifies the effect of
  intervention given high violence, not the effect of violence. It handles targeting only partly;
  the Marion error is the one piece of as-good-as-random variation.
- **Design 3** does not handle it. Bureau counts also rise where agents were present, a bias Chyn,
  Haggag and Stuart acknowledge.

## South Carolina boundary: link rates and first estimates (added after census access)

`code/08_studyB_sc_links.py`, `code/09_studyB_sc_outcomes.py`. Public data only: 1870, 1880 and 1900
full counts without names, and Census Linking Project crosswalks.

| 1870 county group | Black males | Linked to 1880 | Linked to 1900 |
|---|---|---|---|
| Nine suspension counties | 46,064 | 9,076 (19.7%) | 5,142 (11.2%) |
| Adjacent counties | 55,476 | 9,822 (17.7%) | 6,043 (10.9%) |
| Marion | 5,218 | 1,100 (21.1%) | 631 (12.1%) |
| Rest of South Carolina | 94,585 | 15,401 (16.3%) | 9,613 (10.2%) |

- **Balance in 1870** (`studyB_sc_balance.csv`): no significant treated-minus-adjacent difference in
  literacy, schooling, farm residence, household land or occupational score. Linked men are three
  years younger than unlinked men and slightly more likely to live in a land-owning household.
- **Link quality.** 16% of 1880 links and 26% of 1900 links are to a record not marked Black and
  were dropped. Among the rest, 45% appear to have changed county by 1880, which is too high to be
  real; false links remain and attenuate estimates. The race-matched crosswalk variant should be
  used next.
- **First estimates** (`studyB_sc_estimates.csv`, `studyB_sc_coefplot.png`), treated minus adjacent,
  controlling for age and 1870 household land and farm status, clustered on 18 counties:
  - Men aged 18–40 in 1870: literacy −5.0 points in 1880 (p = 0.003) and −5.9 in 1900 (p = 0.006);
    occupational score −0.5 in 1900 (p = 0.04); left 1870 county by 1900 −8.3 points (p = 0.03).
  - Boys aged 0–17 in 1870: literacy −4.7 points in 1880 (p = 0.04), 0.0 in 1900; left South
    Carolina by 1880 +1.9 points (p = 0.04); on a farm in 1880 −5.7 points (p = 0.02); household
    owns home in 1900 −2.5 points (p = 0.05).
  - All other outcomes are indistinguishable from zero.
- **Reading.** Small, descriptive differences, not corrected for 22 tests and resting on 18
  clusters. They cannot separate the effect of Klan violence from the effect of federal
  intervention or from pre-existing differences between upcountry and neighbouring counties.

## Klan violence versus federal intervention (added)

`code/10_klan_hearings_sc.py`, `code/11_studyB_contrasts.py`.

- **Hearing transcripts do not rank counties.** In the three South Carolina volumes, 138 testimony
  blocks were detected (the OCR misses many headers) and 61 contain a first-person attack report.
  Of the 41 that could be placed in a county, 35 are from Spartanburg, where the committee sat.
- **Contrasts run instead**, on Black males aged 0–40 in 1870 with valid links:

| Contrast | Literate 1880 | Literate 1900 | Occupational score 1900 | Owns home 1900 |
|---|---|---|---|---|
| Core Klan counties (Spartanburg, York, Union) vs adjacent | −6.0 pts (p = 0.006) | −1.2 (p = 0.42) | −0.1 (p = 0.53) | −0.8 pts (p = 0.75) |
| Other six suspension counties vs adjacent | −3.8 (p = 0.03) | −2.6 (p = 0.06) | −0.35 (p = 0.006) | −3.6 (p = 0.001) |
| Marion vs its neighbours | +2.1 (p = 0.31) | +3.4 | −0.6 | −3.7 (p = 0.12) |

- **Pre-period check** (`studyB_sc_literacy_check.csv`): among the same men aged 10 or more in 1870,
  recorded 1870 literacy was not lower in the Klan counties (core +7 points, other six +4, both far
  from significant). Among children under 10 in 1870, the 1880 gap is −7.1 points in the core
  counties (p = 0.01), −4.2 in the other six (p = 0.17) and −0.5 in Marion.
- **Reading.** The 1880 literacy gap scales with how bad Klan violence was and is absent in Marion,
  which is what a schooling-disruption story predicts. Economic outcomes in 1900 do not follow that
  ordering. Marion is a single county, so its standard errors are not reliable.

## Six states, followed to 1940 (added)

`code/15_klan_hearings_index.py`, `code/16_build_south_panel.py`, `code/17_studyB_south_estimates.py`.
Outputs: `studyB_south_sample.csv`, `studyB_south_estimates.csv`, `studyB_south_coefplot.png`.

- **Exposure.** For each 1870 county in Alabama, Florida, Georgia, Mississippi, North Carolina and
  South Carolina, the number of times the county is named near a word for violence in the 1872
  Klan hearing volumes, per 1,000 Black males, logged and standardised within state. "Heavy" is the
  top tenth of counties within each state (45 counties). 419 of 422 counties matched.
- **Sample.** 1,150,951 Black males in 1870. Valid links (Black at destination): 163,454 to 1880
  and 88,933 to 1900. In the 1900 households of linked heads there are 118,964 Black sons; 11,868
  of them are found as Black men in 1940 (10,300 fathers). Of those sons, 1,672 come from
  heavy-Klan counties.
- **1870 balance.** Within state, heavy counties do not differ on recorded 1870 literacy
  (−1.0 point, p = 0.60), land ownership (−0.6, p = 0.34) or farm residence (−4.5, p = 0.27).
  The link rate to 1880 is 0.7 points higher (p = 0.07).
- **Estimates** (heavy vs other counties in the same state; ages 0–40 in 1870; 1870 individual and
  county controls; standard errors clustered on county):

| Outcome | Mean | Heavy county | p | N |
|---|---|---|---|---|
| Literate, 1880 | 0.276 | −0.010 | 0.18 | 145,057 |
| Left 1870 county by 1880 | 0.493 | −0.024 | 0.09 | 147,324 |
| Occupational score, 1880 | 13.3 | −0.31 | 0.001 | 127,375 |
| Literate, 1900 | 0.447 | −0.004 | 0.52 | 85,307 |
| Occupational score, 1900 | 15.8 | −0.20 | 0.02 | 80,062 |
| Owns home, 1900 | 0.256 | −0.013 | 0.07 | 84,284 |
| Left the South by 1900 | 0.033 | −0.003 | 0.11 | 85,326 |
| Sons: years of schooling, 1940 | 5.0 | −0.01 | 0.91 | 11,441 |
| Sons: completed grade 8, 1940 | 0.095 | +0.006 | 0.43 | 11,441 |
| Sons: log wage income, 1940 | 6.06 | −0.015 | 0.71 | 6,689 |
| Sons: owns home, 1940 | 0.292 | −0.014 | 0.16 | 11,575 |
| Sons: left the South by 1940 | 0.251 | +0.006 | 0.66 | 11,868 |

  With the continuous index, occupational score in 1880 falls 0.15 per SD (p < 0.001) and home
  ownership in 1900 falls 0.8 points per SD (p = 0.01); the other outcomes are not significant.
- **Reading.** Men from heavy-Klan counties held slightly lower-ranked occupations in 1880 and
  1900, about 2% of the mean, and were slightly less likely to own a home in 1900. Their sons show
  no detectable difference in 1940. The 1940 confidence intervals rule out effects larger than
  about 0.2 years of schooling or 8% of wages in either direction.
- **The South Carolina literacy result does not generalise.** The 6-point literacy gap in 1880 at
  the South Carolina boundary is 1 point and insignificant across six states.
- **Limits.**
  - The index measures where the committee took testimony as much as where violence happened.
    It also misses spelling variants: Spartanburg scores 6 mentions because the OCR reads
    "Spartanburgh".
  - Links are noisy. Half of linked men appear to have changed county by 1880, which is too many,
    and noise pulls every estimate toward zero.
  - The 1940 sample is selected twice: the father must link 1870–1900 with a son at home, and the
    son must link 1900–1940. It is 1% of the starting population.
  - Twelve outcomes and two exposure measures were tested without correction.
  - Not causal: no design separates Klan violence from whatever made a county a Klan county.
