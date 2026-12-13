# Political outcomes of Klan violence, and persistence of violence (county level)

`code/22_politics_and_persistence.py`. Outputs: `politics_estimates.csv`, `politics_demshare_plot.png`,
`persistence_plot.png`, `data/built/aggregate/politics_county.csv`.

## Data: public, no ICPSR login needed for a first pass

Three replication files on Harvard Dataverse carry what is needed for 1872 onward:

| File | Gives |
|---|---|
| Acharya, Blackwell and Sen (doi:10.7910/DVN/CAEEG7, CC0) | Democratic share of the presidential vote by county, 1840–1964; lynchings 1882–1930 (Project HAL); 1860 controls |
| Gray and Jenkins (doi:10.7910/DVN/QIY9EM, CC0) | County turnout in presidential elections, 1872–1970 |
| Albertus and Rogowski (doi:10.7910/DVN/6ZHSUP) | Any Black officeholder during Reconstruction; Freedmen's Bureau office; federal troops |

**What is missing is 1868.** The first file holds zeros, not returns, for 1868, and the turnout file
starts in 1872. 1868 is the election the Klan fought, so it is the key year.

## Specification

422 counties in six states; 350–360 with all controls. Outcome on the Klan hearing index (per SD
within state, or top-tenth "heavy" indicator), with state fixed effects, Black share 1870 and its
square, log Black population 1870, slave share 1860, Breckinridge share 1860, log population 1860,
and Freedmen's Bureau office. Robust standard errors.

## Option 1: politics

**Turnout was lower in Klan counties in the 1870s.**

| Election | Per SD of Klan index | Heavy-Klan county | Mean turnout |
|---|---|---|---|
| 1872 | −1.7 points (p = 0.02) | −4.9 (p = 0.02) | 62% |
| 1876 | −1.2 (p = 0.05) | −3.0 (p = 0.18) | 77% |
| 1880 | 0.0 (p = 0.97) | +1.6 (p = 0.52) | 63% |
| 1884 | −1.3 (p = 0.02) | −4.8 (p = 0.007) | 58% |
| 1888 | 0.0 (p = 0.99) | −3.6 (p = 0.10) | 56% |
| 1892–1900 | +0.5 to +1.1 | −0.2 to +3.4 | 37–54% |

- This is the largest and most direct association found so far, and it sits where the Klan's
  purpose predicts: fewer votes cast in the first election after the violence.
- It has no pre-period. Without 1868 and pre-war turnout it cannot be told apart from Klan
  counties simply having lower turnout.

**Party shares do not show a clear effect.**

- Democratic share in 1872: −0.4 points per SD (p = 0.62); 1876: +0.8 (p = 0.29).
- The Democratic share then rose faster in Klan counties: +1.9 points per SD between 1872 and 1880
  (p = 0.02), and similar to 1888. It reverses in 1892 and 1900.
- Klan counties were already more Democratic before the war (1856: +2.5 points per SD, p = 0.001),
  so levels are confounded.

**Black officeholding.** Klan counties were more likely to have had a Black officeholder during
Reconstruction (+3.7 points per SD, p = 0.06). That is targeting, not an effect: the Klan struck
where Black political power existed.

**Balance.** Higher-index counties had lower slave share in 1860 and lower Black share in 1870
(both −4 points per SD, p < 0.001). They do not differ on the 1860 Breckinridge vote, Freedmen's
Bureau offices or federal troop presence.

## Option 3: persistence of violence

- **Reconstruction Klan to later lynching: no relationship.** Log(1 + lynchings 1882–1930) per SD
  of the Klan index: +0.02 (p = 0.62); heavy-Klan county: +0.12 (p = 0.24). No state shows a clear
  relationship (Florida +0.19, p = 0.07; the others near zero).
- **Wartime losses to later lynching: none either.** Per SD of missing men: +0.06 (p = 0.19).
- **Klan chapters in the 1920s: not run.** No public replication file found on Dataverse or Zenodo
  carries the county chapter list. The VCU file needs its host allowed, or the CSV uploaded.

## Reading

- The turnout result is the first that is both sizeable and in the place theory says to look. It
  is worth the 1868 data to test it properly.
- Nothing supports persistence from Reconstruction violence to lynching at county level with this
  exposure measure.
- Every result still rests on the hearing-mention index.

## ICPSR download needed

1. **ICPSR 8611** — Clubb, Flanigan and Zingale, *Electoral Data for Counties in the United States:
   Presidential and Congressional Races, 1840–1972*. Gives the 1868 presidential vote and
   congressional races for 1866–1876 by county, with vote totals so turnout can be computed for
   1868 and the pre-war years. This is the one that matters.
2. **ICPSR 1** — *United States Historical Election Returns, 1824–1968*. Optional. Adds
   gubernatorial and other state races, which would allow within-year contrasts such as Georgia's
   April and November 1868 elections. Whether each state-year is present needs checking in the
   codebook.

With 8611 the test becomes a difference-in-differences: turnout and Republican share in 1868 and
1872 against pre-war turnout, in Klan and other counties, with county fixed effects.
