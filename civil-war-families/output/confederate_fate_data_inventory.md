# Confederate fate data: state-by-state inventory

Date: 2026-12-13. Desk review; entry formats and OCR quality of the scans have not yet been inspected.

## Headline

- **No state has a ready-made public file of soldier, company and fate.** The best public options are
  public-domain printed rosters with OCR text that must be parsed.
- **Pilot choice: Louisiana first, Georgia second.** Louisiana's Booth (1920) is a pre-1929 state
  publication covering all arms, with company, regiment and roll-by-roll status per man. Georgia's
  Henderson roster is organised by company with a narrative fate, but covers infantry only and bulk
  text may need a HathiTrust request.
- **The National Park Service index is a usable denominator, not a fate source.** It is available in
  bulk and was inspected directly.
- **A precedent exists.** Larsen (Colorado dissertation, 2015) built county death rates from company
  rosters for eight states and reports that about a quarter of soldiers cannot be classified as dead
  or alive. That is the realistic ceiling on fate coverage.

Evidence grades: **[D]** files downloaded and inspected; **[S]** search-result summary of the cited
page only; **[U]** unverified.

## Ranking

| Rank | Source | Why | Caveat |
|---|---|---|---|
| 1 | Louisiana: Booth, *Records of Louisiana Confederate Soldiers and Louisiana Confederate Commands* (1920) | Public domain; all arms; company, regiment and roll-by-roll status [S]; OCR on archive.org | Alphabetical by surname; company parsed from each entry. Derived index has over 100,000 records [S] |
| 2 | Georgia: Henderson, *Roster of the Confederate Soldiers of Georgia* (1959–64) | By regiment and company, narrative fate ("killed at Sharpsburg, Sept. 17, 1862") [S] | Infantry regiments 1–66 only; volumes 1–3 reported public domain on HathiTrust [S], volumes 4–6 [U] |
| 3 | North Carolina: Moore's *Roster* (1882) | Public domain; arranged by unit; 106,498 names; enlistment date and county; abbreviated fate [S] | About 70% coverage; noisy OCR [S] |
| 4 | Florida: *Soldiers of Florida* (1903) | Public domain; by company; HTML transcriptions exist [S] | Small state; fate column [U] |

## National sources

| Source | Fate? | Access | Grade |
|---|---|---|---|
| NPS Civil War Soldiers and Sailors System | **No.** Name, side, state, unit, company, rank in and out. No dates or enlistment place. Only 169 of 2.6 million notes mention a death | Bulk: Zenodo record 23905004 (parquet 148 MB, CC0; NPS original public domain) | [D] |
| NARA compiled service records (RG 109) | On the card images, not in any index | Fold3 (subscription); free name index on FamilySearch | [S] |
| NARA M836, Confederate casualty lists | Battle lists of killed, wounded, missing; images | Fold3, Ancestry (paid) | [S] |
| NARA M918, deaths in Northern prisons and hospitals (1912) | Deaths in federal custody only | FamilySearch (free index, no bulk) | [S] |
| Fox, *Regimental Losses* (1889) | Regiment level | Public domain; archive.org | [S] |
| Historical Data Systems / Alexander Street; Ancestry | Fate fields and Confederate coverage [U] | Licence | [S] |

Confederate index records in the NPS file [D]: 2,063,862 in total. Virginia 281,205; Georgia 244,812;
Alabama 197,427; North Carolina 197,314; Tennessee 195,805; Mississippi 173,935; Texas 159,031;
South Carolina 133,602; Louisiana 128,256; Arkansas 108,020; Florida 35,245. These are index cards
(one per name and unit), not unique men; about 90% carry a company letter. The file has 3,752
Confederate unit rows, 1,179 with a free-text history, and no structured unit-by-battle table.

## State by state

| State | Best source with individual fate | Public? | Machine-usable? |
|---|---|---|---|
| Virginia | Library of Virginia Military Dead Database: 32,751 Civil War deaths with unit and coded cause [S]. Howard regimental series has rosters | Database public (search form only); Howard series in copyright | Deaths only, no denominator, no bulk download |
| North Carolina | *North Carolina Troops: A Roster* (22 vols, the high-quality source); Moore's Roster (1882); NC Civil War Death Study | Modern roster print only, assume in copyright; Moore public domain; Death Study by request | Moore: OCR on archive.org |
| South Carolina | Kirkland, *Broken Fortunes* (18,666 dead); Rivers' Roll of the Dead at the state archives | In copyright / manuscript | No |
| Georgia | Henderson roster | Volumes 1–3 reported public domain [S] | HathiTrust scans; bulk text likely by request |
| Florida | *Soldiers of Florida* (1903); Hartman and Coles (1995, in copyright) | 1903 volume public domain | Scan plus partial HTML transcriptions |
| Alabama | State archives Civil War Service Database (card file) | Searchable online; fields incomplete; fate field [U] | No bulk; request needed |
| Mississippi | None found. State archives series 399 lists some dead | — | No |
| Louisiana | Booth (1920) | Public domain | OCR on archive.org, several copies |
| Texas | None found. State archives cards cover state troops, not units serving elsewhere | — | No |
| Arkansas | Gerdes volunteer transcriptions by company; fate [U]; compiler's copyright | Partly | HTML, possibly only via web archives |
| Tennessee | Lindsley, *Military Annals of Tennessee* (1886): memorial rolls of the dead | Public domain | Deaths only, uneven |

## Academic datasets

- **Hall, Huff and Kuriwaki**: no roster, unit or fate in the posted files [D]. Not usable.
- **Larsen**: company deaths mapped to counties for Virginia, South Carolina, Georgia, Florida,
  Alabama, Mississippi, Louisiana and Arkansas, from compiled service records and state summaries
  [S]. No public archive; request from the author.
- **Masera, Rosenberg and Walker**: universe of Confederate soldiers with town of residence [S].
  Source and fate content [U]; request.
- **Glatthaar**: 600-soldier sample of the Army of Northern Virginia; no deposit found [S].
- Nothing with Confederate fate found on ICPSR, Kaggle, GitHub, Zenodo or Dataverse.

## Needs a licence or request

| Source | Route |
|---|---|
| Historical Data Systems, Ancestry, Fold3 | Licence |
| *North Carolina Troops*, Howard Virginia series, Hartman and Coles, *Broken Fortunes* | Publisher permission or own digitisation |
| Alabama archives, Virginia Military Dead, NC Death Study | Agency data request |
| Larsen; Masera, Rosenberg and Walker; Glatthaar | Author request |
| HathiTrust bulk text (Henderson) | Dataset request |

## Battle histories

No structured regiment-by-battle table was found in the public NPS file. Options: parse the free-text
unit histories in that file (1,179 Confederate units), or use Fox (1889) for regiment-level losses.
