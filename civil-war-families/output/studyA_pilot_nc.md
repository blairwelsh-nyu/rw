# Study A pilot: North Carolina soldiers, fates, company death rates and the 1860 link

Date: 2026-12-13. Public data only: Moore's 1882 roster (public domain) and the IPUMS 1860 1% sample.

## Headline

- **North Carolina links where Louisiana did not.** About 23% of military-age white North Carolina
  men in the 1860 sample match exactly one roster name in their county, against 4–5% under two
  placebos. That is roughly 40% of roster entries gross and about 32% net of false matches, well
  above the 15% bar.
- **Company death rates pass the census exogeneity test.** Among 363 linked men, 1860 household
  wealth, land, farm residence and age do not predict the death rate of the company a man joined,
  once county is held fixed.
- **Caveats that matter:** the test has 363 men, about one in five links is false, and Moore's roster
  is incomplete, so company "death rates" partly measure how well a company's records survived.

## What was built

Source: J. W. Moore, *Roster of North Carolina Troops in the War Between the States* (1882), four
volumes, OCR text from archive.org. Parser: `code/12_parse_moore.py`.

| | Count |
|---|---|
| Roster entries parsed | 98,242 (Moore lists 106,498 names; about 8% lost to OCR) |
| With numbered unit and lettered company | 91,133 |
| Companies | 760, of which 717 have 30 men or more (90,938 men) |

Field coverage: regiment 100% (97% a clean regiment number), company 99%, enlistment date 87%,
county 86%. Companies are local: in the median company 85% of men give the same county.

Fate: killed 4,100; died of wounds 1,299; died of disease or other causes 9,287; some other remark
and no death 35,006; no remark at all 48,550 (49%). A blank in Moore usually means nothing was
recorded, not that the man survived.

## Company death rates

`code/13_nc_company_rates.py`.

- Death rate in the analysis sample: 15.1% (5.5% killed or died of wounds).
- Across 717 companies: mean 13.3%, standard deviation 11.2 points, 10th percentile 0%, 90th 29%.
- Combat death rate: mean 4.7%, standard deviation 5.2 points.
- Share of company variance that is within regiment: 19% for all deaths, 25% for combat deaths.
- Infantry companies average 15.8%; cavalry 4.5%; artillery 2.1%; reserves near zero.
- Some companies record no deaths at all. That reflects missing records, not safe service.

## Link to the 1860 census

`code/14_nc_link_1860.py`. Rule: same surname (allowing small spelling differences), compatible
first name or initial, and the county the soldier enlisted from (his own, or his company's modal
county where his is missing).

| | Rate |
|---|---|
| North Carolina white men aged 13–45 matched to exactly one roster name | 23.1% (363 of 1,571) |
| Placebo: the same men assigned a different North Carolina county | 4.6% |
| Placebo: men living in other Confederate states, random North Carolina county | 4.2% |
| Implied false matches among unique links | about 18–20% |
| Soldier-side link rate, gross | 39.8% of roster entries |
| Soldier-side link rate, net of false matches | about 32% |

The soldier-side figure is an upper bound: in the full census, two men could match the same roster
entry, which a 1% sample cannot show. Age would resolve most such ties, and Moore does not give age.

## Exogeneity test on census traits

Outcome: leave-one-out death rate of the man's company, in standard deviations. Sample: 363
uniquely linked men in 258 companies and 81 counties. Standard errors clustered by company.
Coefficients are per one standard deviation of the trait, with county fixed effects and
enlistment-year controls (`output/studyA_nc_census_balance.csv`).

| 1860 household trait | All deaths | Combat deaths |
|---|---|---|
| Log household wealth | −0.02 (p = 0.80) | +0.06 (p = 0.45) |
| Owns land | −0.02 (p = 0.74) | +0.05 (p = 0.42) |
| Lives on a farm | +0.09 (p = 0.07) | +0.10 (p = 0.07) |
| Age | −0.01 (p = 0.79) | −0.02 (p = 0.64) |
| Joint test | F = 1.45, p = 0.22 | F = 0.84, p = 0.50 |

**Reading.** No trait is significant at 5%, and the joint tests do not reject. Farm residence is the
one to watch: men from farms joined companies with somewhat higher death rates (p = 0.07), the same
direction as the Louisiana roster result. Slaveholding and occupation have not been tested.

## Limits

- **Power.** 363 men. The test can rule out large imbalances, not modest ones.
- **False links.** About one in five. They pull every coefficient toward zero, which makes a pass
  easier to obtain.
- **Roster completeness.** Half of entries carry no remark, and completeness varies by company.
  Estimates should control for the share of a company with any remark, or use a better source
  (the modern *North Carolina Troops* roster, in print only) for deaths.
- **County, not household.** The link uses county of enlistment, which is right for most men
  (companies are 85% one county) but wrong for those who enlisted away from home.
- **Regiments are numbered consistently in Moore**, so the pooling problem seen in Louisiana does
  not arise; the arm-of-service label comes from section headings and is approximate.

## Not done

- Slaveholding (needs the 1860 slave schedule link to the full count).
- Any estimate on sons or grandsons: the 1% sample cannot be followed forward. A family panel needs
  names in the 1860 full count.
- Regiment battle histories.
