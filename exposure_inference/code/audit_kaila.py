"""Kaila, Nawo and Son (Economic Development and Cultural Change, forthcoming), conflict and child health in Cameroon.

Usage: python3 audit_kaila.py <mics_dhs_appended_gps_ACLED_shp.dta> <output dir>
Main table (authors' do-file): child anthropometrics in four northern regions (DHS and MICS,
excluding 2018) on fatalities within 20 km of the survey cluster in the 3 months before the survey,
with child and household controls, department (ADM2), month-of-birth cohort and survey-year fixed
effects, survey weights, standard errors clustered on department. The archive has the same
exposure for radii of 5 to 40 km and windows of 1 to 24 months, and cluster coordinates.
Diagnostic A: uniform band over the 8 x 9 grid (multiplier bootstrap on department scores; there are
few departments, so the critical value is rough). Diagnostic B: spatial-noise placebo at cluster
coordinates. The real exposure is a highly skewed count; the placebo is Gaussian.
"""
import sys, json, warnings
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag, district_b
from audit_common import ols_contrast

warnings.simplefilter('ignore')
f, out = sys.argv[1:3]
R = (5, 10, 15, 20, 25, 30, 35, 40); W = (1, 2, 3, 4, 6, 9, 10, 12, 24)
ctl = ['female', 'hhsize', 'hh_female', 'wealth_idx', 'm_age', 'm_married', 'christian', 'muslim', 'rural', 'primary', 'secondary', 'high_education']
ys = ['whz', 'wasted', 'haz', 'stunted']
xs = [f'd_{r}_fatal_{w}m' for r in R for w in W]
d = pd.read_stata(f, convert_categoricals=False, columns=['ADM1_FR', 'survey_year', 'ADM2', 'dob_cmc', 'wgt', 'clustid', 'latitude', 'longitude'] + ys + ctl + xs)
d = d[d.ADM1_FR.isin(['Adamaoua', 'Extrême-Nord', 'Nord', 'Nord-Ouest']) & (d.survey_year != 2018)].copy()
d.loc[d.m_married.isna() & (d.survey_year == 2014), 'm_married'] = d.loc[d.survey_year == 2014, 'm_married'].mean()
rng = np.random.default_rng(20261221); res = {}; grid = []
for yv in ys:
    m = d[[yv, 'ADM2', 'dob_cmc', 'survey_year', 'wgt', 'clustid', 'latitude', 'longitude'] + ctl + xs].dropna().reset_index(drop=True)
    C = np.column_stack([district_b.dummies(m.ADM2, m.dob_cmc, m.survey_year), m[ctl].to_numpy(float)])
    sw = np.sqrt(m.wgt.to_numpy(float)); cc = pd.factorize(m.ADM2)[0]; G = cc.max() + 1
    Q, Rm = np.linalg.qr(C * sw[:, None]); keep = np.abs(np.diag(Rm)) > 1e-9 * np.abs(np.diag(Rm)).max(); Q, _ = np.linalg.qr((C * sw[:, None])[:, keep])
    Mr = lambda v: v * sw - Q @ (Q.T @ (v * sw)); yt = Mr(m[yv].to_numpy(float)); n = len(m); k = keep.sum() + 1
    adj = G / (G - 1) * (n - 1) / (n - k); infl = []; rows = []
    for r in R:
        for w in W:
            xt = Mr(m[f'd_{r}_fatal_{w}m'].to_numpy(float)); b = xt @ yt / (xt @ xt)
            g = np.bincount(cc, weights=xt * (yt - b * xt), minlength=G) / (xt @ xt); se = np.sqrt(adj * (g ** 2).sum())
            rows.append(dict(outcome=yv, radius=r, window=w, est=b, se=se, t=b / se)); infl.append(g * np.sqrt(adj) / se)
    tab = pd.DataFrame(rows); grid.append(tab); crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
    p = tab[(tab.radius == 20) & (tab.window == 3)].iloc[0]
    A = dict(n=n, departments=int(G), survey_clusters=int(m.clustid.nunique()), est=float(p.est), se=float(p.se), t=float(p.t), supt_crit=float(crit),
             uniform_ci=[float(p.est - crit * p.se), float(p.est + crit * p.se)], grid_points=len(tab),
             same_sign=int((np.sign(tab.est) == np.sign(p.est)).sum()), excl_zero_pointwise=int((tab.t.abs() > 1.96).sum()),
             excl_zero_uniform=int((tab.t.abs() > crit).sum()), max_abs_t=float(tab.t.abs().max()),
             max_abs_t_at=[int(tab.loc[tab.t.abs().idxmax(), 'radius']), int(tab.loc[tab.t.abs().idxmax(), 'window'])])
    print(yv, A, flush=True)
    B = district_b.run(yv, m[yv], m.d_20_fatal_3m, C, loc=m.clustid, lat=m.latitude, lon=m.longitude, cluster=m.ADM2, weights=m.wgt,
                       coarse={'department': m.ADM2}, conley=(20, 50, 100, 200), ranges=(5, 10, 20, 40, 80, 160, 320))
    res[yv] = dict(A=A, B=B)
pd.concat(grid).to_csv(f'{out}/kaila_grid.csv', index=False)
json.dump(res, open(f'{out}/kaila_summary.json', 'w'), indent=1)
