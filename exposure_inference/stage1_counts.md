# Stage 1. Size of the target literature

Written 14 December 2026. Counts are produced by `code/build_audit_frame.py` from the search outputs in
`raw_search/`. Files: `audit_frame.csv` (survey-exposure frame, conflict and non-conflict) and
`frame_spatial_noise.csv` (cross-sectional district, homeland and grid designs).

## Read this first

- This is a candidate frame, not a census. Sage, Oxford, Elsevier and Chicago journal sites refuse
  automated requests, so most rows were confirmed from abstracts, search snippets, working-paper versions
  or replication code. The `verification` column records which.
- "Archive" means an archive was located (Harvard Dataverse, the JPR replication page, Zenodo). Where none
  was located the row says "not located", because journal data-availability statements could not be read.
- `headline_reproduces` is "not attempted" for every row. Reproduction belongs to the Stage 2 pilot.
- "Borderline" rows are those where the buffer or distance measure is a control or moderator, is not a
  km buffer, or was not confirmed.

## Survey-exposure frame (`audit_frame.csv`, 137 rows)

| Group | Studies | Core scope | Archive located | Archive appears to include coordinates | Verified at full text or code |
|---|---|---|---|---|---|
| Conflict, listed journals | 20 | 11 | 9 | 3 | 8 |
| Conflict, other journals | 13 | 13 | 5 | 0 | 4 |
| Non-conflict, listed journals | 74 | 57 | 16 | 3 | 4 |
| Non-conflict, other journals | 30 | 30 | 2 | 1 | 0 |
| **All, listed journals** | **94** | **68** | **25** | **6** | **12** |

Listed journals, core scope, archive located: **12** (conflict 3, non-conflict 9). Of these, **5** appear to
include respondent or cluster coordinates.

By journal (listed, all scopes): World Development 44, JDE 23, AJPS 5, JPR 4, APSR 3, JOP 3, BJPS 2,
Demography 2, IO 2, ISQ 2, JCR 1, CMPS 1, PSRM 1, World Politics 1.

By design (listed, all scopes): repeated cross-section 38, cross-section 24, panel 12, natural experiment
6, not established 14.

## Cross-sectional district and grid frame (`frame_spatial_noise.csv`, 113 rows)

103 in listed journals, 10 prominent others. Historical legacies 61, ethnic geography 17, geography,
climate and resources 14, state capacity and terrain 12, subnational voting and attitudes 9. Archive
located for 81; coordinates or shapefiles appear in 23, unit identifiers only in 21. Two listed-journal
studies have already had a spatial-noise check. Verification: full text 8, abstract 35, snippet 70.

## Decision point 1

PI direction (14 December 2026): the survey-exposure frame and the district and grid frame are one
article, not a main paper and a fallback, unless that proves infeasible.

On that reading the population is every listed-journal study in either frame: 94 survey-exposure and 103
district or grid candidates, with 25 and 80 located archives. That is well above the brief's threshold
for a Research Article (more than 15 with usable replication files), before verification.

How the two diagnostics map onto one article:

- The spatial noise placebo (Diagnostic B) applies to every study in both frames. It is the common spine.
- The uniform band (Diagnostic A) applies where the researcher chose a radius and window, which is the
  survey-exposure frame. Its counterpart in the other frame is the choice of unit or cell size, already
  treated by Lee, Rogers and Soifer (2025) and Suzuki (2022).

Constraints that remain:

- Conflict-only survey-exposure studies with an archive in the listed journals: 3 core. Conflict cannot
  carry the survey-exposure part alone; non-conflict exposures are needed.
- Both diagnostics need coordinates. Archives that appear to include them: 6 of 25 (survey-exposure) and
  23 of 80 (district and grid). The rest need restricted Afrobarometer or DHS coordinates, or shapefiles
  matched to unit identifiers.
- Both frames are candidate lists. Verified at full text or code: 12 of 94 and 8 of 103.

## Listed-journal World Development and JDE rows with no radius recorded

Ekhator-Mobayode et al. (WD 2022); Valente (JDE 2014); Heath and Mobarak (JDE 2015); Wilson (JDE 2015);
Okoye, Pongou and Yokossi (JDE 2019); Bazillier and Girard (JDE 2020); Anti (JDE 2021); Tsuda (JDE 2022);
Grogan (JDE 2023); Zhao and Qu (JDE 2024); Di Falco and Han (JDE 2025); Kreibaum (WD 2016); Glover and
Jones (WD 2019); Knutsen and Kotsadam (WD 2020); Lay, Nolte and Sipangule (WD 2021); Chapel (WD 2022);
Pickbourn, Caraher and Ndikumana (WD 2022); Wegenast et al. (WD 2022); Kadigo and Maystadt (WD 2023);
Castet (WD 2024); Coulibaly et al. (WD 2024); Fielding and Regasa (WD 2024); Khadjavi, Sipangule and
Thiele (WD 2024); Frost et al. (WD 2025); Han (WD 2026); Haugseth, Tollefsen and Dyrstad (WD 2026).
