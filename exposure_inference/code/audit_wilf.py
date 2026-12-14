"""Wilfahrt (World Politics 2018), Precolonial Legacies and Institutional Congruence in Public Goods Delivery.

Usage: python3 audit_wilf.py <VillageData.dta> <output dir>
Table 1 (author's do-file) is a logit of a new school or clinic in a Senegalese village on
institutional congruence (share of the area within 20 km that lay in a precolonial state), with
village controls and standard errors clustered on rural community. Departure: a linear probability
model with the same variables is used here (models 1, 5 and 9), so the estimates are not the
published odds ratios. Diagnostic A uses the 20, 25 and 30 km versions of the exposure in the
archive. Diagnostic B uses village coordinates; the noise is fitted within departments.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b, diag
from audit_common import ols_contrast

f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False)
specs = {'schools 2002-09 (model 1)': ('New_Schools_T1', 'T1', ['LnPop2011', 'D_School_02_sqrt', 'Pop_Dens_3km', 'PercVillages_Schools_CR02'], 'CR_2002_num', 'Department_02', (d.UrbanCommune_02 == 0) & (d.Touba != 1)),
         'schools 2009-12 (model 5)': ('New_Schools_T2', 'T2', ['LnPop2011', 'D_School_09_sqrt', 'Pop_Dens_3km', 'PercVillages_Schools_CR09'], 'CR_2009_num', 'Department_09', (d.UrbanCommune_09 == 0) & (d.Touba != 1)),
         'clinics 2009-12 (model 9)': ('New_Clinic_T2', 'T2', ['LnPop2011', 'D_Clinic_09_sqrt', 'Pop_Dens_5km', 'PercVillages_Clinics_CR09'], 'CR_2009_num', 'Department_09', d.UrbanCommune_09 == 0)}
res = {}; rng = np.random.default_rng(20261218)
for nm, (yv, T, ctl, cl, dep, keep) in specs.items():
    xs = [f'Congruence_{r}km_{T}' for r in (20, 25, 30)]
    m = d.loc[keep, [yv, cl, dep, 'Latitude', 'Longitude'] + xs + ctl].dropna().reset_index(drop=True); m['id'] = np.arange(len(m))
    cc = pd.factorize(m[cl])[0]; A = {}; infl = []
    for r, xv in zip((20, 25, 30), xs):
        X = np.column_stack([m[xv], np.ones(len(m)), m[ctl].to_numpy(float)]); c = np.zeros(X.shape[1]); c[0] = 1
        est, se, s, _ = ols_contrast(m[yv].to_numpy(float), X, c, cc, cc.max() + 1); A[r] = dict(est=float(est), se=float(se), t=float(est / se)); infl.append(s / se)
    crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
    A['supt_crit'] = float(crit); A['excl_zero_pointwise'] = int(sum(abs(A[r]['t']) > 1.96 for r in (20, 25, 30))); A['excl_zero_uniform'] = int(sum(abs(A[r]['t']) > crit for r in (20, 25, 30)))
    print(nm, {k: (round(v['t'], 2) if isinstance(v, dict) else v) for k, v in A.items()}, flush=True)
    blk = m[dep].astype(str); big = blk.map(blk.value_counts()) > 1200
    blk = np.where(big, blk + '_' + np.floor(m.Longitude * 2).astype(int).astype(str), blk)
    B = district_b.run(nm, m[yv], m[xs[0]], np.column_stack([np.ones(len(m)), m[ctl].to_numpy(float)]), loc=m.id, lat=m.Latitude, lon=m.Longitude,
                       cluster=m[cl], block=blk, coarse={'department': m[dep]}, conley=(20, 50, 100), ranges=(5, 10, 20, 40, 80, 160, 320), reps=500)
    res[nm] = dict(A=A, B=B)
json.dump(res, open(f'{out}/wilf_summary.json', 'w'), indent=1)
