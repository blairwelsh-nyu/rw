# Ransom-payment bans and ransomware attacks

`python3 analysis/ransom_ban_analysis.py` (needs pandas, numpy, scipy, matplotlib, pyfixest)
writes `output/results.txt`, `output/ransom_ban_ddd.png` and placebo estimates.

Laws coded (only outright bans in force within Jan 2018 – Aug 2025):

| State | Statute | Start used | Covered sectors in data |
|---|---|---|---|
| North Carolina | G.S. 143-800 (S.L. 2021-180, signed 18 Nov 2021) | Dec 2021 (robustness: Apr 2022) | Government, Education (local school units, community colleges) |
| Florida | F.S. 282.3186 (HB 7055, 2022) | Jul 2022 | Government only (school districts/universities not covered) |

Ohio's conditional rule (HB 96) begins Sep 2025, after the data end.
Design: triple difference (covered public sector vs private Business, within state, pre/post,
vs other states), Poisson with state×sector, state×month and sector×month fixed effects;
inference by placebo-in-space randomisation over states with comparable pre-period volume.

## Power / efficiency (`power_and_efficiency.py` → `output/results_power.txt`)

Decomposes the estimator's sampling variance, measures non-Poisson state-level shocks
across placebo states, compares DiD / triple-difference / optimally-weighted estimators,
pools NC and FL by inverse variance, and runs studentised randomisation inference
(single-state and joint).
