# Stage 0. Prior work

Inference for conflict exposure in geocoded surveys. Written 14 December 2026.

## Verdicts

| Diagnostic | Verdict | Closest competitor |
|---|---|---|
| A. Exposure curve with a uniform (sup-t) band over the radius-by-window grid | **PARTLY TAKEN** | Schutte and Donnay (2014), matched wake analysis, and its `mwa` package |
| B. Spatial noise placebo | **PARTLY TAKEN** (the method is TAKEN; the application is open) | Conley and Kelly (2025) and their `spatInfer` package |

Decision point 0: the stop condition (both TAKEN for political science applications) is not met.

### Diagnostic A: what is taken and what remains

Taken:

- Estimating across a full space-by-time grid and displaying it, in conflict research (matched wake
  analysis; Linke and O'Loughlin 2015, unverified).
- Recognising multiplicity over that grid: `mwa` (version 0.5.0, September 2025) offers Holm, Bonferroni
  and similar p-value adjustments across grid cells, off by default.
- Documenting that survey-exposure results move with radius and window (Lewis and Topal 2023, unverified
  at full text; Luetke, Svallfors and Boyle 2026). Their remedy is theory plus sensitivity analysis.
- The tools: sup-t bands (Montiel Olea and Plagborg-Møller 2019), critical values valid over a searched
  tuning parameter (Armstrong and Kolesár 2018), max-statistic inference over a multiverse (Girardi et
  al. 2024).

Remaining, as far as these searches found:

- A simultaneous band for the coefficient surface over radius and window, from the joint cluster
  bootstrap, which uses the strong correlation between nested buffers (and so should be much tighter than
  Bonferroni or Holm).
- That band for the cross-sectional regression of a survey outcome on a buffer count, with the survey's
  own clustering.
- A statement of what a published "chosen cell" t statistic means after the search, and an audit of
  published estimates.

The novelty is application and evidence, not theory. A referee can fairly describe Diagnostic A as
max-t multiverse inference on a two-dimensional specification family.

### Diagnostic B: what is taken and what remains

Taken:

- The method in full. Conley and Kelly's `spatInfer` fits a Matérn covariance by maximum likelihood,
  substitutes 1,000 noise draws for the treatment, reports the placebo significance of the real
  estimate and a Moran statistic for residuals, and offers spatially robust standard errors.
- Use on single political science studies: Fouka and Voth (APSR 2023) and Homola, Pereira and Tavits
  (APSR 2024) both run a Kelly noise placebo, with assumed rather than estimated spatial parameters.
- Use on a survey-exposure design with fitted covariance: Galindo-Silva (arXiv 2026) does this for World
  Values Survey respondents and earthquake risk, as one robustness table.

Remaining:

- Any systematic audit of survey-exposure designs built from event buffers (Afrobarometer or DHS merged
  with ACLED or UCDP GED). None found, simulated or reanalytic.
- Adapting the placebo to this design: overlapping buffers, many respondents per cluster coordinate,
  zero-inflated count exposure (a Gaussian field is a poor match), pooled multi-country samples, DHS
  displacement, samples well beyond the roughly 500 observations `spatInfer` is built for, and
  comparison against the field's default of sampling-cluster standard errors.

### Consequences for the design in the brief

1. **Diagnostic B must be presented as Conley and Kelly's method applied and adapted, not as a new
   diagnostic.** The brief's "following Conley and Kelly once Stage 0 confirms their procedure" needs one
   decision: their procedure detrends on a spatial basis first and includes the basis in every refit; the
   brief refits the published specification unchanged. A referee will ask why.
2. **"Conley standard errors at two bandwidths" looks dated.** Conley and Kelly reportedly find spatial
   HAC under-corrects (secondary source) and recommend large clusters (Bester, Conley and Hansen), with
   Ibragimov-Müller and Müller-Watson SCPC also in the package. The pilot should report those alongside
   Conley.
3. **The estimand changes across the grid.** Baek et al. (2016) show that a count in a too-small buffer
   is biased away from zero when features cluster in space, because the omitted outer ring is correlated
   with the inner count. A uniform band covers the grid of pseudo-true parameters; it does not by itself
   license "robust to radius". The paper should position the band against ring and distributed-lag
   alternatives (Baek et al.; Comess, Ho and Warren 2026).
4. **The Warren et al. correction does not transfer directly.** It calibrates distance to the nearest
   resource, not a count within a buffer, and no turnkey code exists. The DHS buffer-size guidance is
   for averaging rasters, not counting events. The brief's "run the regression calibration correction"
   needs to become "adapt it", or be replaced by a re-displacement simulation.
5. **A stationary Matérn placebo may be too lenient** if exposure is close to a spatial unit root
   (Müller and Watson 2024, abstract only).

## How to read the entries

Each entry says how the source was read. "Full text" means the text was read directly. "Keyword search
of full text" means the PDF was obtained and searched for the relevant terms with the surrounding
passages read, not read end to end. "Unverified" means search-result summaries only. Many publisher
hosts were blocked from this environment, so several entries rest on working-paper versions, code or
PubMed Central copies.

## Sources named in the brief

**Butts.** Kyle Butts, "JUE Insight: Difference-in-differences with geocoded microdata," *Journal of
Urban Economics* 133 (2023), 103493, doi:10.1016/j.jue.2022.103493 (journal details from secondary
listings). Read: full text of the working-paper LaTeX source and the estimator code from the author's
public repository; the published version was not read. It replaces the inner/outer ring estimator with
a nonparametric treatment-effect curve in distance (a binscatter-type partition estimator). The bands
are pointwise: the code builds estimate ± 1.96 standard errors and does not use the uniform-band option
of the underlying software. Its "valid inference after selection" refers to data-driven bin placement,
not a researcher's search over radii, and it states that inference on an effect pooled over the
"significant" rings is not possible. It requires difference-in-differences (pre and post data, local
parallel trends), has no time-window dimension, and does not cover a cross-sectional count-in-buffer
regression. It does not take Diagnostic A. Its argument that showing alternative rings as robustness is
misleading is worth citing.

**Conley and Kelly.** Timothy G. Conley and Morgan Kelly, "The Standard Errors of Persistence," *Journal
of International Economics* 153 (2025), 104027, doi:10.1016/j.jinteco.2024.104027; working paper UCD
WP24/17 (journal details from secondary listings). Read: the paper itself was **not** read (host
blocked); the procedure below is from the full source code and tutorial of the authors' R package
`spatInfer` (github.com/morganwkelly/spatInfer), which describes itself as an extension of the paper.
Placebo: noise replaces the treatment only. The treatment is regressed on a low-dimensional spatial
basis (principal components of a B-spline tensor in longitude and latitude, chosen by BIC); a Matérn
covariance with smoothness fixed at 0.5 is fitted to the residuals, with the range by grid search and
the nugget share by maximum likelihood; 1,000 draws are generated by Cholesky factor and added back to
the fitted trend; each placebo regression includes the basis. Reported: the share of placebos with a
lower p-value than the real treatment, the share of placebos significant at 5 percent, and a Moran
statistic for residuals. Synthetic outcome: the same, replacing the outcome and keeping the real
treatment. Recommended fix: include the spatial basis and use large-cluster inference with the number of
clusters tuned so placebo rejection is near 5 percent. The package is on GitHub only and its tutorial
advises about 500 observations. **Unverified:** the list of roughly 30 studies examined. A search snippet
suggests Nunn and Wantchekon (2011), an Afrobarometer design, is among the studies in one of Kelly's
papers; this must be checked against the paper's table.

**Kelly's earlier papers.** All unverified (abstracts and search summaries). "The Standard Errors of
Persistence" (CEPR DP13783, 2019): noise-on-noise regressions give inflated t statistics; noise used an
assumed Matérn. "Understanding Persistence" (CEPR DP15246, 2020): spatial-trend checks and a spatial
kernel estimated by maximum likelihood. "Persistence, Randomization, and Spatial Noise" (CEPR DP16609,
2021): recasts the placebo as randomization inference against noise with the same estimated spatial
structure. The 2021 paper is the direct ancestor of Diagnostic B.

**PLOS ONE Monte Carlo paper.** Sebastian Schutte and Claire Kelling, "A Monte Carlo analysis of false
inference in spatial conflict event studies," *PLOS ONE* 17(4): e0266010 (2022),
doi:10.1371/journal.pone.0266010. Read: full text (PubMed Central). Simulation only, with no reanalysis
of published studies. Simulated conflict events are the outcome, aggregated to grid cells and
administrative units and regressed on population. No surveys, no buffer exposure, conflict never the
regressor, no noise placebo. Not a competitor for either diagnostic.

**MAUP in political science.** Dong Wook Lee, Melissa Rogers and Hillel David Soifer, "The Modifiable
Areal Unit Problem in Political Science," *Political Analysis* 33(4): 412-424 (2025),
doi:10.1017/pan.2025.2. Read: main text through the publisher's reader via a summarising fetch tool, not
line by line; supplement not read. It shows by simulation and two reanalyses that the scale and zoning
of areal units change regression results, and argues the best response is theoretical justification of
the unit, with robustness across units second. Areal aggregation only: no point buffers, no time
windows, no correction for searching over units, no noise placebo. No overlap with either diagnostic;
it is the natural foil, and it shows *Political Analysis* publishes on this problem.

**Uncertainty in grid data.** Akisato Suzuki, "Uncertainty in Grid Data: A Theory and Comprehensive
Robustness Test," arXiv:2202.03241 (2022); no journal version found (unverified). Read: keyword search
of full text, with the results section read. The test re-aggregates grid cells to larger sizes and
shifted origins, re-estimates, and plots point estimates and p-values across the specifications; it is
applied to Theisen, Holtermann and Buhaug (2011). Results are summarised by counting significant and
non-significant models and by reading p-values as continuous. No simultaneous band, max statistic or
multiplicity correction. Conceptually close to Diagnostic A (a family of spatial definitions) but for
grid aggregation and without search-adjusted inference.

**Luetke et al.** Maya Luetke, Signe Svallfors and Elizabeth Heger Boyle, "Measuring the Impact of Armed
Conflict on Population Health: A Guide for Researchers," *Population and Development Review* 52(3):
1092-1131 (2026), doi:10.1111/padr.70047. Read: full text (PubMed Central) for the exposure,
empirical-example and discussion sections, keyword search for the rest; appendix not read. A guide to
UCDP GED and ACLED. Its Nigeria example (2018 DHS, contraceptive use) crosses four spatial precision
levels, three windows and three operationalisations, and finds sign and significance flip, with no
consistent pattern. It proposes no inferential fix: the advice is theory-driven choice, transparency
and sensitivity analysis. No mention of multiple testing, simultaneous inference, placebos or spatial
autocorrelation. It documents the problem Diagnostic A addresses and is strong motivation.

**Warren et al. and the DHS reports.** Joshua L. Warren, Carolina Perez-Heydrich, Clara R. Burgert and
Michael E. Emch, "Influence of Demographic and Health Survey Point Displacements on Distance-Based
Analyses," *Spatial Demography* 4(2): 155-173 (2016), doi:10.1007/s40980-015-0014-0. Perez-Heydrich,
Warren, Burgert and Emch, *Guidelines on the Use of DHS GPS Data*, DHS Spatial Analysis Reports No. 8
(2013). Burgert, Colston, Roy and Zachary, *Geographic Displacement Procedure and Georeferenced Data
Release Policy for the Demographic and Health Surveys*, DHS Spatial Analysis Reports No. 7 (2013). Read:
Warren et al. full text (PubMed Central, without appendices); the relevant sections of both reports.
Displacement: urban clusters 0-2 km, rural 0-5 km, a further 1 percent of rural clusters 0-10 km,
random direction and random distance, kept within country and survey region, and for some surveys after
2008 within the second administrative unit. Regression calibration: the calibrated covariate is the
distance from a cluster to the nearest resource, under a classical measurement-error model with a
reliability ratio by urban and rural type; the error variance is estimated by re-displacing the
displaced points; standard errors by bootstrap. No turnkey code. Buffer guidance in Report 8 (5 km
around clusters; unbiased for urban 1-5 km and rural 1-20 km) is for averaging raster covariates, not
counting events. On counts within a distance, Warren et al. say only that these are also error-prone.

**Pepinsky, Goodman and Ziller.** Thomas B. Pepinsky, Sara Wallace Goodman and Conrad Ziller, "Modeling
Spatial Heterogeneity and Historical Persistence: Nazi Concentration Camps and Contemporary
Intolerance," *APSR* 118(1): 519-528 (2024), doi:10.1017/S0003055423000072. Read: full text. It
reanalyses Homola, Pereira and Tavits (2020) with state fixed effects, causal graphs on post-treatment
bias and Hausman tests. It does **not** use spatial noise, Conley errors or Moran's I. The original
authors' reply does: Homola, Pereira and Tavits, "Fixed Effects and Post-Treatment Bias in Legacy
Studies," *APSR* 118(1): 537-544 (2024), doi:10.1017/S0003055423001351 (full text and supplement section
read) replaces distance to camp with Matérn noise at assumed ranges, 1,000 refits, following Fouka and
Voth, "Collective Remembrance and Private Choice," *APSR* 117(3): 851-870 (2023) (appendix section
read). Both use the placebo to defend a result, with assumed parameters. As a framing model the
exchange shows a single-study spatial reanalysis draws a published reply.

**Lewis and Topal.** Jacob S. Lewis and Sedef A. Topal, "Proximate Exposure to Conflict and the
Spatiotemporal Correlates of Social Trust," *Political Psychology* 44(3): 667-687 (2023),
doi:10.1111/pops.12864; Afrobarometer Working Paper 189 (2021). **Unverified at full text** (the
publisher and Afrobarometer pages could not be retrieved). As reported: Afrobarometer Round 3 merged
with ACLED, 12 buffers from four radii (25 to 250 km) and three windows (3 months to 1 year), read cell
by cell. No description found mentions joint or multiplicity-adjusted inference. If the full text
confirms that, it is the best motivating example for Diagnostic A and a natural pilot study.

## Sources found by direct search

**Matched wake analysis.** Sebastian Schutte and Karsten Donnay, "Matched wake analysis: Finding causal
relationships in spatiotemporal event data," *Political Geography* 41 (2014): 1-10. Read: the `mwa`
package source and documentation in full; the article was not read. Estimates a matched
difference-in-differences effect for every combination of spatial and temporal window and shows the
grid as a contour plot. Since version 0.5.0 the plot method can adjust p-values across cells. It is
event-on-event, its corrections ignore the correlation between nested windows, and it gives no band.
The closest precedent for Diagnostic A in conflict research.

**Linke and O'Loughlin.** "Reconceptualizing, Measuring, and Evaluating Distance and Context in the
Study of Conflicts," *International Studies Review* 17(1): 107-125 (2015). Unverified. Reportedly shows
that spatial and temporal ranges change conclusions about violence exposure and attitudes in a survey
setting. The political science statement of the problem.

**Multiverse inference.** Girardi et al., "Post-selection Inference in Multiverse Analysis (PIMA),"
*Psychometrika* 89(2): 542-568 (2024), doi:10.1007/s11336-024-09973-6. Abstract only. A resampling test
across all specifications with strong family-wise error control. The closest generic statistical
competitor to Diagnostic A; it is a testing framework, not built for clustered surveys, with no spatial
application.

**Bandwidth snooping.** Armstrong and Kolesár, "A Simple Adjustment for Bandwidth Snooping," *Review of
Economic Studies* 85(2): 732-765 (2018). Abstract level. Critical values valid uniformly over a searched
bandwidth range for kernel estimators. The closest conceptual analogue; one-dimensional and tied to
kernel regression.

**Sup-t bands.** Montiel Olea and Plagborg-Møller, "Simultaneous confidence bands: Theory,
implementation, and an application to SVARs," *Journal of Applied Econometrics* 34(1): 1-17 (2019).
Secondary. The machinery Diagnostic A borrows. No application to buffers or distance bins was found.

**Buffer size in epidemiology.** Baek, Sánchez, Berrocal and Sanchez-Vaznaugh, "Distributed Lag Models:
Examining Associations between the Built Environment and Health," *Epidemiology* (2016),
doi:10.1097/EDE.0000000000000396. Read: full text. Ring-count coefficients smoothed over distance with
pointwise intervals; shows bias away from the null for too-small buffers. Comess, Ho and Warren,
"Modelling spatial heterogeneity in exposure buffers and risk: a hierarchical Bayesian approach,"
*JRSS-C* (2026), doi:10.1093/jrsssc/qlag020. Read: introduction and data section. Treats the radius as
an unknown, spatially varying parameter, applied to health facilities around Madagascar DHS clusters.
It notes that two-stage radius selection does not carry selection uncertainty forward. A model-based
alternative to Diagnostic A, with no time window and no audit of published estimates.

**Pollmann.** Michael Pollmann, "Causal Inference for Spatial Treatments," arXiv:2011.00373 (version of
April 2026); reported as *Econometrica* 94(5), 2026 (secondary). Read: keyword search of full text.
Design-based comparison of units near realised and counterfactual treatment locations, with
effect-at-distance estimates from distance bins or kernels. No simultaneous or uniform bands over
distance and no adjustment for the choice of bin were found.

**Park.** Yechan Park, "A Design-Based Approach to Testing and Inference in (Quasi-)Experiments with
Spillovers," arXiv:2607.08640 (2026). Read: keyword search of full text. Uses orthogonality conditions
to test and select the functional form and radius of an exposure measure, and handles post-selection
concerns by sample splitting. It selects a radius rather than banding over radii and requires
(quasi-)experimental assignment. Shows that the radius-choice problem is live in econometrics.

**Borusyak and Hull.** "Nonrandom Exposure to Exogenous Shocks," *Econometrica* 91(6): 2155-2185 (2023),
doi:10.3982/ECTA19367. Read: main text. Recentering and randomization inference when exposure is a
known formula of exogenous shocks. The exposure mapping is taken as given: nothing on radius choice or
multiplicity. Relevant to identification, not to Diagnostic A.

**Song and Zhang.** "Causal Inference in Metric Spaces via Distance Profiles," arXiv:2610.33491 (2026).
Read: abstract and introduction, keyword search. Its simultaneous bands over "radii" concern balls in
the space of object-valued outcomes, not geographic exposure buffers. Not a competitor.

**Galindo-Silva.** Hector Galindo-Silva, "Environmental Threat and the Nation: Earthquake Risk,
Distributive Priority, and Expressive Attachment," arXiv:2606.18087 (2026). Read: the relevant passage
and appendix table. Replaces the treatment with 1,000 Gaussian random fields under a fitted covariance
and three assumed ranges, at 494 region centroids, and reports that pure noise is rejected 12 percent
of the time at the nominal 5 percent level under region clustering. The closest existing analogue to
Diagnostic B in a survey-exposure design; one robustness table, natural-hazard exposure, region level.

**Alternatives for spatial inference.** Müller and Watson, "Spatial Correlation Robust Inference,"
*Econometrica* 90(6) (2022), and "Spatial Unit Roots and Spurious Regression," *Econometrica* 92(5)
(2024). Not read (citation and abstract). The first is implemented in `spatInfer`; the second implies
clustering and spatial HAC can fail under near unit-root spatial processes.

## Non-conflict exposures

Added after the PI widened Stage 1 to non-conflict buffer exposures (aid projects, mines and similar).
This check is thin: one targeted search plus what the other searches turned up. It found ad hoc radius
sweeps reported as robustness, data-driven radius selection in one setting (a 2021 *Land Economics*
paper on surface coal mines, unverified), and the Comess, Ho and Warren model above. It found no
search-adjusted band and no spatial noise placebo for aid or mining exposure in geocoded surveys. Treat
both diagnostics as **apparently open** there, pending the Stage 1 reading of those studies.

## Still to verify

Checked on 15 December 2026 against open versions (see `remaining_checks.md`, section 4).

1. Conley and Kelly: abstract record only (UCD working paper WP24/17). It gives 30 studies. The table of
   studies, and any statement on spatial HAC errors, remain unread.
2. Lewis and Topal: Afrobarometer Working Paper 189 read in full. Twelve buffers (25, 50, 100, 250 km by
   3, 6, 12 months) crossed with three trust outcomes, 36 models; results are summarised by counting
   significant models; no joint or multiplicity-adjusted inference. Exposure is a five-category ordinal
   of event counts, not a raw count. The journal version remains unread.
3. Schutte and Donnay: still unverified, no open copy reached. Linke and O'Loughlin: abstract only (2005
   North Caucasus survey, events in the two preceding years, "a wide range of distance and time
   boundaries"); nothing on inference across windows at abstract level.
4. Kelly (CEPR DP16609): abstract record only. Twenty studies; significance judged against synthetic
   noise with the estimated spatial structure. Details unread.
5. Pollmann: arXiv version 3 (April 2026) has pointwise intervals and no uniform band; reported as
   *Econometrica* 94(5), 2026, doi:10.3982/ECTA21571, from a search listing (typeset article unread).
   Butts: arXiv version 1 confirms pointwise inference and the criticism of ring "robustness"; published
   as *Journal of Urban Economics* 133 (2023), doi:10.1016/j.jue.2022.103493 (article unread). The two
   statements above about "valid inference after selection" and about pooling over significant rings are
   not in arXiv version 1; they come from the later draft read for this review and should not be
   attributed to the published article until it is checked.
