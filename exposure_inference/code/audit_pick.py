"""Pickbourn, Caraher and Ndikumana (World Development 2022), water aid in Uganda: Diagnostic A.

Usage: python3 audit_pick.py <unps_gsec_aid_rep_data.dta> <output dir>
Baseline models (authors' do-file): outcome on an indicator for a water aid project within r km,
district and survey-wave fixed effects, clustered by household; observations with missing
coordinates dropped. The authors report six radii side by side (1, 5, 10, 15, 20, 25 km) and name no
single headline radius, so the summary is the share of radii that exclude zero with and without the
search adjustment. The archive has no household coordinates. Estimates are unverified against the
article (not readable from here).
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from audit_common import ols_contrast, grouped_t
import diag

f, out = sys.argv[1:3]
rng = np.random.default_rng(20261217)
RADII = [1, 5, 10, 15, 20, 25]
OUTC = ['water_improved', 'water_travel_time', 'water_waiting_time']
d = pd.read_stata(f, columns=['id', 'district', 'survey_wave', 'missing_coords'] + OUTC + [f'treat_{r}km' for r in RADII],
                  convert_categoricals=False)
d = d[d.missing_coords != 1]
res, rows = {}, []
for yv in OUTC:
    m = d.dropna(subset=[yv, 'district', 'survey_wave', 'id'] + [f'treat_{r}km' for r in RADII]).reset_index(drop=True)
    C = np.column_stack([np.ones(len(m)), pd.get_dummies(m.district, drop_first=True).to_numpy(float),
                         pd.get_dummies(m.survey_wave, drop_first=True).to_numpy(float)])
    cl = pd.factorize(m.id)[0]; G = cl.max() + 1
    y = m[yv].to_numpy(float); infl = []
    for r in RADII:
        x = m[f'treat_{r}km'].to_numpy(float)
        est, se, g, s = ols_contrast(y, np.column_stack([x, C]), np.r_[1.0, np.zeros(C.shape[1])], cl, G)
        infl.append(g)
        rows.append(dict(outcome=yv, radius=r, n=len(m), households=int(G), share_treated=float(x.mean()), est=est, se=se,
                         t=est / se, t_district=grouped_t(est, s, m.district.to_numpy())[0]))
    crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
    t = pd.DataFrame(rows); t = t[t.outcome == yv]
    res[yv] = dict(n=len(m), households=int(G), districts=int(m.district.nunique()), supt_crit=float(crit),
                   excl_zero_pointwise=int((t.t.abs() > 1.96).sum()), excl_zero_uniform=int((t.t.abs() > crit).sum()),
                   excl_zero_district_clusters=int((t.t_district.abs() > 1.96).sum()),
                   signs=[int(np.sign(v)) for v in t.est], t_by_radius={int(r): float(v) for r, v in zip(t.radius, t.t)},
                   t_district_by_radius={int(r): float(v) for r, v in zip(t.radius, t.t_district)})
tab = pd.DataFrame(rows); tab.to_csv(f'{out}/pick_grid.csv', index=False)
json.dump(res, open(f'{out}/pick_summary.json', 'w'), indent=1)
print(tab.round(4).to_string(index=False)); print({k: (v['supt_crit'], v['excl_zero_pointwise'], v['excl_zero_uniform'], v['excl_zero_district_clusters']) for k, v in res.items()})
