# Bridge test: wartime losses and Klan violence, North Carolina counties

`code/18_bridge_test_nc.py`. Outputs: `bridge_nc_estimates.csv`, `bridge_nc_plot.png`,
`data/built/aggregate/nc_bridge_county.csv`.

**Question.** Do counties whose soldiers took heavier combat losses show more Klan violence in the
1871–72 hearings? This is the link that would join Study A to Study B in one paper.

**Answer.** Not on this evidence. No relationship survives controls or the removal of two counties.

## Data

- 77,617 of 91,133 roster entries with a regiment (85%) are placed in one of the 90 counties that
  existed in 1870; 88 counties have 100 or more soldiers.
- Combat death rate of a county's soldiers: mean 5.7%, SD 2.6 points.
- Regiment combat rate with the county's own men left out: mean 5.5%, SD 2.1 points. It
  correlates 0.85 with the own-soldier rate.
- Klan outcome: violent mentions of the county in the North Carolina hearing volume. 24 of 88
  counties have any; Cleveland (96) and Rutherford (85) hold half of all mentions.

## Estimates

Per one SD of the county death rate. Controls: log soldiers, log Black males in 1870, share of the
county's roster entries that carry any remark. Robust standard errors, 88 counties.

| Exposure | Any violent mention | Log(1 + mentions) | Poisson count |
|---|---|---|---|
| Own soldiers' combat death rate | −0.085 (p = 0.33) | +0.14 (p = 0.44) | +1.24 (p = 0.04) |
| Regiment combat rate, own men left out | −0.031 (p = 0.66) | +0.02 (p = 0.86) | +0.21 (p = 0.57) |
| Disease death rate | +0.048 (p = 0.53) | +0.18 (p = 0.25) | +1.22 (p = 0.05) |

- The only significant cells are the Poisson counts, which are driven by Cleveland and Rutherford.
  With those two dropped, the log coefficients are +0.05 (p = 0.77) and −0.03 (p = 0.84).
- Disease deaths "predict" Klan mentions as strongly as combat deaths do. A battle-driven effect
  would not look like that.
- The leave-out regiment rate, which is the cleaner measure, shows nothing.

## Why this test is weak

- **Recorded deaths track record quality.** One SD of the combat death rate goes with 9 points
  more entries carrying a remark (p < 0.001). Half of all entries have no remark, so the county
  death rate is largely a measure of how well the county's companies were documented.
- **The outcome is thin.** 64 of 88 counties score zero and two counties dominate.
- **88 counties.** The confidence intervals allow effects of roughly ±0.3 SD.
- **Balance.** The regiment rate is higher in counties with more Black males in 1870 (p = 0.02).

## What it means for the paper

The county-level bridge does not hold in North Carolina, and with these measures it could not have
been shown convincingly either way. It does not bear on the family-level design in Study A, where
the comparison is between men of the same county in different companies.
