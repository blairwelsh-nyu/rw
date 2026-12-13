# Stage 0: prior work and access

Date: 2026-12-13. Status: desk review only; nothing built yet.

## Headline

- **Study A is partly done.** A town-level version exists (Masera, Rosenberg and Walker, "The Civil
  War and Racial Hate in the US South"). No household-level version was found: nobody appears to have
  linked individual Confederate soldiers to 1860 households, used company death rates as the shock, or
  followed sons and grandsons into Klan records. Their full text must be read before committing,
  because the abstract says identity was transmitted "within families".
- **Study B was not found as specified.** The closest paper (Condra, Jones and Walsh, NBER w34523,
  2025) applies essentially the same design to lynchings 1880–1940. Nobody was found following Black
  households exposed to 1865–76 violence from the 1870 census.
- **Census-to-census links are public; names are not.** Linking rosters or named victims to the 1860
  and 1870 full counts needs an IPUMS restricted licence or NBER affiliation. This is the binding
  constraint on both studies.

## How far to trust this note

The session's network blocked most publisher, NBER, IPUMS and archive sites. Each claim carries one of
three grades:

- **[P]** read on the page or in a downloaded file (Harvard Dataverse, RePEc, PubMed Central).
- **[S]** seen only in a search-result summary of the cited page. Provisional.
- **[U]** unverified.

Job-market lists and APSA/EHA programmes were not opened directly; coverage of those is whatever
general searches surfaced. Absence in search is not proof of absence.

## 1. Papers named in the brief

| Paper | Status and what it does | Unit | Data posted |
|---|---|---|---|
| Dupraz and Ferrara, "Fatherless" | JHR 60(4), 2025 [P]. Links 2.2 million Union soldiers to 1860, follows sons to 1880 and 1900; father's death instrumented with regiment mortality [P]. About 22% of soldiers linked to 1860 [S]. Union only. | Sons | openICPSR 183863 exists [S]; contents unread (site returned 403) [U] |
| Hall, Huff and Kuriwaki | APSR 113(3), 2019. 1850 census joined to slave schedule and "Confederate Rosters" by soundex and geography [P]. | 1850 household | Dataverse doi:10.7910/DVN/RRBPUD [P]. Names anonymised, census identifiers removed, no fate variable, no soldier-level file. Cannot be re-linked. Not redistributable. |
| Byun and Kwon, "Black Troops, White Rage" | APSR 2025 [P]. Counties near Black garrisons and later lynching [S]. War deaths enter only as a control, proxied by the 1860–1880 sex-ratio change [P]. | County | Dataverse doi:10.7910/DVN/PZCXQZ [P] |
| Chyn, Haggag and Stuart, NBER w32314 | "Inequality and Racial Backlash: Evidence from the Reconstruction Era and the Freedmen's Bureau" [P]. **Not a violence-series paper**: treatment is Bureau field offices; violence is an outcome. County counts of Bureau-reported outrages 1865–68; Arkansas, Mississippi, Florida excluded [S]. They note agents may record more violence where offices existed [S]. | County | No posting found [U]; request needed |
| Bazzi, Ferrara, Fiszbein, Pearson and Testa | NBER w31331 [P]. Southern white out-migrants; outcomes include UDC chapters, Klan, lynching, Confederate naming of children [S]. No soldier records or war deaths found [S]. | Destination county | Not found |
| Ang and Chinoy, "Pure Americanism" | Working paper, June 2026 [S]. Over 120,000 Klan roster names, about 80,000 census matches; WWI draft lottery as instrument [S]. | Registrant | Roster sharing and Southern coverage [U] |
| Barceló, Jensen, Peisakhin and Zhai | PNAS 2024 [S]. Census-based excess mortality, 698,000 deaths nationally [P]. | State | Dataverse doi:10.7910/DVN/RK7UG3 [P]; state aggregates only |
| Althoff and Reichardt | QJE 139(4), 2024 [S]. Links Black families 1850–1940; men only. "About 10% of 1870 families reach 1940" is supported but the exact sentence and denominator need checking [S]. | Family line | Dataverse holds README only [P]; data on a SharePoint folder; full-count extracts withheld |

## 2. Other work found: Study A

**Closest existing work**

- **Masera, Rosenberg and Walker, "The Civil War and Racial Hate in the US South"** (SSRN 4718942)
  [S]. Universe of Confederate soldiers with pre-war town of residence and deployment. Shock is
  town-level battle exposure weighted by battle casualties. Outcomes: support for segregation,
  violence against Black Americans, memorial organisations, monuments, naming. Reported as
  conditionally accepted at the AER [U]. Soldier source, per-soldier deaths, and data posting [U].
- **Larsen, "The Strange Career of Jim Crow" / "Confederate Deaths and the Development of the American
  South"** (CU Boulder WP 15-02 and dissertation) [S]. County death rates built from company rosters
  for eight states. Higher death rates give *fewer* lynchings 1866–1900, via labour scarcity.
- **Barceló, Jensen and Peisakhin, Confederate memorialisation** (R&R at APSR) [S]. County war
  mortality has no association with later monuments.
- **Masera, Rosenberg and Walker, "The Power of Narratives"** [S]. County sex-ratio proxy for deaths;
  outcomes include lynching.

The two county results that use deaths directly point away from "more deaths, more violence or
memory"; the battle-exposure result points toward it.

**Company or regiment casualty rates as a shock (all Union)**

- Weaver, APSR 2022: within-regiment company variation in combat deaths, treated as as-if random [S].
  The closest precedent for the Study A exogeneity argument.
- Costa and Kahn (Union Army sample; public data) [S]; Ferrara, Dippel and Heblich, NBER w34057 [S];
  Arnsbarger, Ferrara and Montrose, NBER w35287 [S].
- No Confederate-side paper using company death rates at individual level was found.

**Klan 1868–72 and Confederate service**

- Proctor, "Whip, Pistol, and Hood" (UNC dissertation) [S]: identifies Carolina Klansmen from federal
  records and censuses; about one-third were too young to have served. Not a causal design; no data.
- No quantitative linkage of hearing-named Klansmen to service records was found.

**Remaining gap for Study A.** The within-family, intergenerational mechanism: bereaved against
non-bereaved households in the same community, a company-level shock, and individual Klan and naming
outcomes.

## 3. Other work found: Study B

- **Condra, Jones and Walsh, "The Economic Legacy of Racial Trauma in the American South"**, NBER
  w34523 (2025) [S]. Lynching victims 1880–1940 matched to full-count censuses; children living near
  the victim followed to 1940 with Census Tree links; averted lynchings and placebos as
  counterfactuals. **Main scooping risk and design template.**
- **Gabriel, Haws, Bailey and Price**, Demography 2023 [S]. Lynch victims' families 1882–1929;
  out-migration about 10 points higher than neighbours. Link rates 1880→1900 of 18–20%.
- **Jones and Schmick**, AEJ: Policy 2025 [S]. Linked sample; exposure is Freedmen's teachers.
- County-level Reconstruction work with no household follow-up: Logan, "Whitelashing"; Stewart and
  Kitchens (CPS 2021); Frieden, Grossman and Lowery (EHR 2026); Testa and Williams (QJE 2026) [S].
- No paper using the 1871 South Carolina habeas corpus suspension as a design was found.

## 4. Access

### Census-to-census links

| Source | Coverage | Access | Terms |
|---|---|---|---|
| Census Linking Project | Every pair 1850–1950; men only; Black men from 1870 (free Black men only before) [P] | Direct download from Harvard Dataverse, no login. 1860–1870 doi:10.7910/DVN/TXNANS; 1870–1880 doi:10.7910/DVN/OCWCFR; 1870–1900 doi:10.7910/DVN/8WMSZ7. Files 340–690 MB each [P] | CC0 with citation terms [P] |
| IPUMS MLP | 1850–1950, includes women [P/S] | IPUMS login [S] | No redistribution of linked full-count data [S] |
| Census Tree | Over 700 million links, 41.5 million for Black Americans, includes women [S] | openICPSR login, one project per pair (master 193187) [S] | Reported CC BY 4.0 [S] |

All three use IPUMS `histid` and must be merged to IPUMS full-count extracts. Race-specific link rates
were not found for the public crosswalks and must be computed after download.

### Names

- Public IPUMS full-count files carry **no names and no sub-county geography** [P, IPUMS 1850–1880
  data article, PMC12629631].
- Route to names: IPUMS restricted full-count programme. Three licence types: institutional 100%
  licence, a 20% licence, or a virtual enclave [S]. A fee applies; amount, duration and turnaround [U].
  Contact ipumsres@umn.edu. The NBER route is for NBER affiliates only [S].
- **Public substitute for a first look:** IPUMS 1% samples for 1860 and 1870 reportedly include
  surname and first-name strings [S]. Enough to estimate roster-to-census link rates; not enough for a
  family panel.
- 1860 slave schedule: public full count; slaveholder names restricted, but the public file links
  slaveholders to their free-population records by `histid` (80% coverage) [P, PMC13166968]. So
  household slaveholding is measurable without names.
- FamilySearch and Ancestry terms prohibit bulk download [S].

### What may be stored in the repository

| Source | Commit |
|---|---|
| Census Linking Project crosswalks | Code and aggregates. Redistributable (CC0) but too large; fetch by script |
| IPUMS public full count, MLP, slave schedule, 1% samples | Code and aggregates only. No extracts |
| IPUMS restricted (names) | Code only |
| Census Tree | Code and aggregates |
| Hall, Huff and Kuriwaki files | Code and aggregates only; not the data |
| Public-domain federal documents (Klan hearings, Bureau records, proclamations) | Extracts allowed |
| Smithsonian / FamilySearch Bureau transcriptions | Images are FamilySearch copyright [S]; do not commit |
| EJI report | No reproduction without written permission [S] |

### Sources that need a request or licence

| Source | What it would add |
|---|---|
| IPUMS restricted licence (names) | The soldier-to-1860 and victim-to-1870 links. Required for the main design of both studies |
| Chyn, Haggag and Stuart county outrage counts | County exposure 1865–68 without re-transcribing Bureau registers |
| Masera, Rosenberg and Walker soldier file | Universe of Confederate soldiers with residence; possibly fate |
| Larsen county death rates | County-level benchmark for eight states |
| Ang and Chinoy Klan rosters | 1920s grandson outcome |
| openICPSR login (Dupraz–Ferrara, Census Tree) | Template code; links for women and more Black links |

## 5. Corrections to the brief

- Chyn, Haggag and Stuart is about Freedmen's Bureau offices, with outrage counts for 1865–68, not a
  violence series for 1865–78.
- The South Carolina habeas corpus suspension [S]: 12 October 1871 warning; 17 October suspension in
  Spartanburg, York, Marion, Chester, Laurens, Newberry, Fairfield, Lancaster and Chesterfield;
  3 November revoked for Marion and Union warned; 10 November suspended in Union. Final treated set
  has Union in place of Marion. Adjacent counties on 1870 boundaries are still [U].
- The Census Linking Project is hosted on Harvard Dataverse.

## 6. To check with page access

1. Masera, Rosenberg and Walker full text: any linked-family analysis, soldier source, data posting.
2. Dupraz–Ferrara package README (needs openICPSR login).
3. IPUMS: confirm 1% samples for 1860 and 1870 carry names; restricted licence fee and turnaround.
4. Texts of Proclamations 200, 201, 203, 204 and an 1870 South Carolina county map.
5. Condra, Jones and Walsh: confirm no Reconstruction-era extension.
