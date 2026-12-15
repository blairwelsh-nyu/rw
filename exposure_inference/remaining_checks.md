# Remaining checks

Written 15 December 2026. Every number is from the output files named in each section. These are
the four items listed as not done in `audit_writeup.md` (sections 1 to 4) and two further items
left open after them (sections 5 and 6).

## 1. DHS displacement (regression calibration)

Script `code/checks_unfried.py`; output `audit_output/unfried_checks.json`.

The check was possible in one study. Unfried and Kis-Katos is the only DHS study in the audit whose
archive has cluster coordinates and whose exposure can be rebuilt from a public event file (UCDP GED
17.1). Kaila, Nawo and Son post coordinates but no event file, and ACLED is not reachable from here.
Pickbourn et al. use the Uganda National Panel Survey, not DHS.

Method. For each location-year, the indicator "at least 1,000 deaths within the radius" is replaced
by its average over 40 candidate true positions drawn from the DHS displacement rule (0 to 5 km, 1 in
100 up to 10 km; every cluster in the archive is coded rural). The moderate-year control is treated
the same way. This is regression calibration in the spirit of Warren et al. (2016), not their exact
procedure: draws are not restricted to the administrative unit.

| Radius | Coefficient, rebuilt | t | Coefficient, calibrated | t | Correlation of the two exposures | Persons whose exposure changes |
|---|---|---|---|---|---|---|
| 50 km (published) | -0.118 | -2.79 | -0.116 | -2.63 | 0.995 | 2.4% |
| 25 km | -0.085 | -1.20 | -0.096 | -1.28 | 0.988 | 1.2% |

Displacement does not matter at these radii. "Rebuilt" is my reconstruction with both conflict
variables rebuilt from the event file (the archive's own variables give -0.116, t = -2.69; the
rebuilt high-intensity count equals the archive's for 99.4% of persons, the moderate-year count for
89.4%).

Radii below 10 km. No DHS headline in the audit uses one. The Kaila et al. grid includes 5 km; with
the 5 km row dropped the counts for weight-for-height are unchanged (17 cells significant one at a
time, 8 beyond the band, of 63).

## 2. Uniform band with spatial blocks

Scripts `code/checks_blocks.py`, `code/checks_unfried.py`, `code/sim_blocks.py`; outputs
`pilot_output/brazys_blocks.json`, `audit_output/pengl_blocks.json`,
`audit_output/unfried_checks.json`, `pilot_output/sim_blocks.json`.

The band is recomputed with scores summed over latitude-longitude cells or countries in place of the
published clusters. Entries are: t of the published cell; critical value; cells beyond the band.

| Study (grid) | Published clusters | 1 degree cells | 2 degree cells | 4 degree cells | Countries |
|---|---|---|---|---|---|
| Brazys and Kotsadam (10 radii) | -2.27; 2.60; 0 | -1.65; 2.56; 0 | -1.59; 2.49; 0 | -1.51; 2.46; 0 | -1.53; 2.50; 0 |
| Pengl et al. (polygon and 7 buffers) | 2.91; 2.42; 6 | 1.58; 2.33; 1 | 1.66; 2.35; 1 | 1.80; 2.32; 1 | 1.41; 2.19; 0 |
| Unfried and Kis-Katos (4 radii, rebuilt) | -2.79; 2.44; 1 | not run | -2.86; 2.43; 1 | -2.83; 2.38; 1 | -2.13; 2.42; 0 |

Reading. The critical value hardly moves with the grouping (2.2 to 2.6 throughout). What changes is
the standard error. Brazys and Kotsadam and Pengl et al. lose pointwise significance with any
spatial grouping; Unfried and Kis-Katos is unchanged with cells and falls below 1.96-plus-search
only with 31 country clusters. The published clusters in Unfried and Kis-Katos are already regions.

Simulation (400 replications, no true effect, ten radii). Share of replications in which any radius
exceeds the band:

| Outcome | Scores by survey cluster | 100 km blocks (49) | 175 km blocks (16) |
|---|---|---|---|
| Independent | 6.5% | 11.0% | 18.5% |
| Spatial, range 50 km | 42.8% | 21.5% | 22.0% |
| Spatial, range 150 km | 56.5% | 28.3% | 24.8% |

Blocks roughly halve the over-rejection under spatial correlation but do not remove it, and with few
blocks the band over-rejects even when outcomes are independent. The placebo test, at 2.5% to 4% in
the same designs, remains the only one of the procedures tried that holds its size. The paper should
not recommend the block band as a fix by itself.

## 3. Window as a second grid dimension

Script `code/checks_unfried.py`; outputs `audit_output/unfried_window_grid.csv`,
`audit_output/unfried_checks.json`.

A window grid needs dated events and coordinates. Beyond Kaila et al., only Unfried and Kis-Katos
qualifies. The Brazys and Kotsadam site file has no dates, Blair has no event file, and the other
survey archives give exposure at fixed windows.

In Unfried and Kis-Katos the window is the age range over which high-intensity years are counted.
Grid: radii 25, 50, 100, 200 km by six age ranges (in utero to 12, which is the published one; 0 to
12; in utero to 5; 0 to 5; 6 to 12; in utero to 8). Exposure rebuilt from the event file; region
clusters.

| Grid | Cells | Critical value | Significant one at a time | Beyond the band | Published cell (t = -2.79) |
|---|---|---|---|---|---|
| Radii only | 4 | 2.44 | 1 | 1 | beyond |
| Age ranges only, 50 km | 6 | 2.49 | 5 | 4 | beyond |
| Radii by age ranges | 24 | 2.91 | 6 | 3 | inside |

Reading. This repeats the pilot result with a different second dimension (the pilot crossed radii
with death thresholds and got 2.93). The published cell survives either dimension alone and not the
two together. The effect is confined to 50 km and to early ages: at 50 km the estimates for in utero
to 5, 0 to 5 and in utero to 8 have t of -3.4, -3.3 and -4.0, while ages 6 to 12 give +0.75; at 25,
100 and 200 km no cell with region clusters reaches the band. The published cell is not the largest
in the grid.

## 4. Prior-work items still to verify

Done by reading open versions; publisher sites and several repositories were not reachable. Details
are now in `stage0_prior_work.md`.

| Item | What was read | Result |
|---|---|---|
| Conley and Kelly (2025) | Abstract record only | 30 studies; placebo and synthetic-outcome tests confirmed at abstract level. Table of studies still unread. |
| Lewis and Topal | Afrobarometer Working Paper 189, full text | Confirmed: 12 buffers (25 to 250 km by 3 to 12 months) crossed with 3 outcomes, results read by counting significant cells, no joint inference. Journal version unread. |
| Schutte and Donnay (2014) | Not readable | Still unverified. |
| Linke and O'Loughlin (2015) | Abstract only | Shows conclusions change with distance and time boundaries; nothing on inference across them at abstract level. |
| Kelly (2021) | Abstract record only | Twenty studies; noise with the estimated spatial structure used as a randomisation. Details unread. |
| Pollmann | arXiv version 3 (April 2026) | Pointwise intervals, no uniform band. Reported as Econometrica 94(5), 2026, from a search listing; typeset article unread. |
| Butts | arXiv version 1; journal record | Pointwise inference and the criticism of ring "robustness" confirmed. Two statements in the notes are not in arXiv version 1 and are now attributed to the later draft only. |

Nothing read contradicts the conclusion of Stage 0 that both diagnostics are open for survey-exposure
designs.

## 5. Uniform band with coarse clusters, studies without coordinates

Script `code/checks_coarse.py`; outputs `audit_output/{kkow,wpm,pick,hc}_coarse.json`.

Four survey studies give exposure at several radii but no coordinates, so spatial cells cannot be
formed. The band is recomputed with scores summed over the administrative units in each archive.
Entries are: t of the published cell; critical value; cells beyond the band, of the grid size.

| Study, outcome (grid) | Published clusters | Districts | Regions | Countries |
|---|---|---|---|---|
| Knutsen et al., police bribes (4 radii) | 5.32; 2.45; 3 | 5.29; 2.44; 3 | 4.33; 2.43; 2 | 3.52; 2.43; 2 |
| Knutsen et al., local corruption (4) | 2.19; 2.46; 2 | 2.26; 2.46; 1 | 1.90; 2.37; 1 | 2.40; 2.42; 1 |
| Wang, Pearson and McCauley, economy bad, binary (8) | -4.64; 2.59; 8 | | -1.88; 2.45; 1 | -2.03; 2.44; 2 |
| Wang et al., economy bad, ordinal (8) | -5.26; 2.62; 8 | | -1.90; 2.50; 1 | -2.04; 2.46; 1 |
| Wang et al., economy worse in a year, binary (8) | -4.89; 2.58; 5 | | -2.13; 2.44; 3 | -2.18; 2.45; 3 |
| Wang et al., economy worse in a year, ordinal (8) | -4.08; 2.56; 5 | | -1.79; 2.46; 1 | -1.80; 2.37; 3 |
| Huang and Cao (authors' 31 radii) | 2.87; 2.58; 3 | | 3.01; 2.50; 3 | 3.19; 2.43; 3 |
| Pickbourn et al., improved water (6 radii, no single published cell) | 2.53; 5 | 2.54; 0 | | |

Group counts: Knutsen et al. 8,611 clusters, 4,127 districts, 539 regions, 33 countries; Wang et
al. about 6,200 towns, 258 to 283 regions, 20 countries; Huang and Cao 1,299 locations, 132 regions,
15 countries; Pickbourn et al. 1,930 households, 99 districts.

Reading. Knutsen et al. (police bribes) and Huang and Cao hold at every level. The four Wang,
Pearson and McCauley results hold with town clusters and at the published 50 km cell fail the band
with region or country clusters; the published cell is then not significant even one at a time in
two of four outcomes. Pickbourn et al. lose every radius under the band with district clusters. One
count differs from `audit_results.md` (8 of 8 here against 7 of 8 for the first Wang et al. outcome):
one cell sits at the critical value and the bootstrap draw differs.

Country-level groupings have 15 to 33 groups, where the simulation in section 2 shows the band
over-rejects, so failures at that level are the more informative direction.

## 6. Tuki (Terrorism and Political Violence 2024)

Script `code/audit_tuki24.py`; output `audit_output/tuki24_summary.json`. Listed in
`audit_results.md` as feasible and not run. Afrobarometer round 7, Nigeria, 1,406 respondents.
Two-stage least squares of outgroup hostility on violent incidents within 30 km, instrumented by
forest cover within the buffer and its square; default standard errors in the author's do-file. The
published table was not read, so the estimates are unverified.

| Radius | Coefficient | t, default | t, robust | t, district clusters (138) | t, state clusters (37) | First-stage F, default | First-stage F, district | First-stage F, state |
|---|---|---|---|---|---|---|---|---|
| 20 km | 0.013 | 1.30 | 1.29 | 0.92 | 0.68 | 12.8 | 2.2 | 1.5 |
| 30 km (published) | 0.025 | 3.33 | 3.38 | 2.05 | 1.48 | 22.9 | 4.6 | 2.4 |
| 40 km | 0.020 | 3.23 | 3.27 | 2.10 | 1.57 | 28.3 | 5.2 | 2.8 |

Reading. Buffers are drawn around each dwelling, so there is no sampling-cluster identifier to
rebuild (1,370 distinct buffers for 1,406 respondents); the district is the smallest usable spatial
cluster. With district clusters the 30 km estimate is at the margin (t = 2.05) and the instrument
is weak (first-stage F of 4.6). The 20 km estimate is not significant under any standard error. The
least-squares coefficient at 30 km is 0.0015, one seventeenth of the instrumented one. Sup-t
critical value over the three radii, near-individual clusters: 2.31.

This joins the clustering table in the write-up: a third study by the same author with errors that
are not clustered, and the one where clustering matters most.

## What changes in the write-up

- The recommendation stands and is sharper: placebo first, the band as an addition, and blocks or
  coarse clusters only where coordinates are missing, with the caveat that they under-correct.
- Unfried and Kis-Katos should be described as robust to radius or window alone, to spatial
  grouping and to displacement, and not robust to radius and window jointly.
- The displacement check rests on one study.
