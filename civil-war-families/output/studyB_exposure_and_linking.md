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
