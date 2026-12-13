# Study A pilot: Louisiana soldiers, fates and company death rates

Date: 2026-12-13. Built entirely from a public-domain source. Census linking not yet done.

## What was built

Source: Booth, *Records of Louisiana Confederate Soldiers and Louisiana Confederate Commands*
(1920), seven parts, OCR text from archive.org. Parser: `code/01_parse_booth.py`.

| | Count |
|---|---|
| Roster entries parsed | 84,533 |
| of which state militia (mostly name and unit only) | 14,118 |
| Volunteer-unit entries with regiment and company | 47,687 |
| Companies with at least 30 men | 442 (35,662 men) |

Fields recovered, share of all entries: regiment 97%, company 66%, enlistment date 45%, enlistment
place about 35%, residence about 25%. Birthplace, occupation, age and marital status exist for
5–9% of men (those whose records were copied from Memorial Hall).

Fate, all entries: survived with no death recorded 51,226; unknown 27,432 (32%); died of disease or
other causes 3,768; killed 1,818; died of wounds 289.

## Company death rates

- Death rate in the analysis sample: 9.7% (3.5% killed or died of wounds).
- Across the 442 companies: mean 10.3%, standard deviation 8.1 points, 10th percentile 1%, 90th
  percentile 21.5%.
- Infantry companies average 12.2%, cavalry 2.9%.
- Only 24% of the company-level variance is within regiment. Most of the variation is between
  regiments, that is, which army and theatre a regiment served in.

## Exogeneity pre-test (roster traits, not census)

The test in the brief needs 1860 census wealth and slaveholding. As a stand-in, company death rates
were regressed on the pre-war traits the roster itself records, holding enlistment place by
half-year and arm of service fixed (`code/04_roster_balance.py`, `output/studyA_roster_balance.png`).

| Company trait (1 SD) | All deaths | Killed or died of wounds | Disease and other |
|---|---|---|---|
| Share farmers or planters | +0.58 SD (p = 0.002) | 0.00 (p = 1.00) | +0.82 (p < 0.001) |
| Share foreign-born | −0.34 (p = 0.08) | +0.12 (p = 0.40) | −0.58 (p = 0.002) |
| Mean age at enlistment | −0.31 (p = 0.02) | +0.01 (p = 0.91) | −0.45 (p = 0.001) |
| Share labourers | −0.13 (p = 0.47) | +0.26 (p = 0.04) | −0.40 (p = 0.03) |
| Share married | +0.17 (p = 0.22) | +0.07 (p = 0.59) | +0.18 (p = 0.38) |
| Share resident in New Orleans | −0.11 (p = 0.22) | +0.16 (p = 0.12) | −0.29 (p < 0.001) |

Joint test of all six traits on all-cause death rates: F = 7.2, p < 0.001 (66 companies).

**Reading.** All-cause company death rates fail. Rural, farming, native-born companies died at much
higher rates, and the whole of that gap is disease deaths. Combat death rates are not predicted by
five of the six traits. The shock for Study A should therefore be the company's combat death rate,
not its overall death rate.

## Limits

- Traits are recorded for a selected minority of men; 66 to 88 companies enter most rows.
- "Enlistment place" is often a muster camp (Camp Moore, New Orleans), not the home parish, so the
  controls do not yet hold the home community fixed. Residence parish is available for about a
  quarter of men and would be filled in from the census link.
- Regiments with the same number are pooled (for example the several "1st Louisiana Infantry"
  regiments). The designation in parentheses needs to be kept.
- OCR errors lose an estimated 15–25% of entries and understate deaths; one third of fates are
  unknown. Larsen reports about a quarter unclassifiable from better sources.
- A recorded death rate of about 10% is below the 15–20% usually cited for Confederate soldiers.

## Link to the 1860 census (1% sample with names)

`code/06_link_soldiers_1860.py`, `code/07_link_with_parish.py`.

| Match rule | Louisiana men matched uniquely | Placebo | Reading |
|---|---|---|---|
| Name only | 14.6% (153 of 1,045) | 12.9% (men in other Confederate states) | About nine in ten unique matches are false |
| Name and parish (own or company home parish) | 8.9% (93 men) | 2.9% wrong parish; 5.1% shuffled parish | One in eight to over half are false |

- The name-and-parish rule links the equivalent of about 11% of roster entries, below the 15% bar.
- Only 28,616 of 84,533 entries have an own or company parish. Ages exist for 5%.
- The limit is the roster. Full-count names would not change it for Louisiana.
- Census balance: 53 name-only matches fell in companies of 30 or more. Most are false, so the
  coefficients in `studyA_census_balance.csv` carry no information.

## Not done, and why

- **Family panel and estimates on sons.** Not attempted: the link rate is too low and too noisy.
- **Regiment battle histories.** Not built; the National Park Service file has free-text unit
  histories only.
- **Next step taken.** The pilot was repeated on North Carolina (Moore 1882), which records county
  for 86% of men and links at about 32%. See `studyA_pilot_nc.md`.
