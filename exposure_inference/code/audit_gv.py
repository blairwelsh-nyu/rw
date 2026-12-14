"""Gingerich and Vogler (World Politics 2021), Pandemics and Political Development (Imperial Germany).

Usage: python3 audit_gv.py <analysis_1871.csv> <data_imp_district_geoloc.csv> <output dir>
The analysis file is produced by running the data-management part of the authors' R script
(lines 38 to 631) unchanged. Tables with controls (authors' script): land inequality (Gini, 1895)
and Conservative vote share in 1871 in Reichstag districts on the Black Death exposure intensity
score, with urban density, distances to port, trade city, ocean and river, and elevation; standard
errors clustered on Regierungsbezirk. The script defines five versions of the score; the band is
taken over those five. District coordinates are in the archive.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b, diag
from audit_common import ols_contrast

f, gf, out = sys.argv[1:4]
d = pd.read_csv(f); g = pd.read_csv(gf)
la = [c for c in g.columns if c.lower().startswith('lat')][0]; lo = [c for c in g.columns if c.lower().startswith('lon')][0]
d = d.merge(g[['DISTRICT', la, lo]].rename(columns={la: 'lat', lo: 'lon'}), on='DISTRICT', how='left')
ctl = ['urban_density_norm', 'dist_majport_km', 'dist_tradecity_km', 'dist_ocean_km', 'dist_river_km', 'elevation']
xs = ['BDEI_score'] + [f'BDEI_score{i}' for i in range(2, 6)]; res = {}; rng = np.random.default_rng(20261223)
for yv in ('landgini', 'votes_cons_share_1871'):
    m = d[[yv, 'DISTRICT', 'reg_bez', 'lat', 'lon'] + xs + ctl].dropna().reset_index(drop=True); n = len(m)
    cc = pd.factorize(m.reg_bez)[0]; rows = []; infl = []
    for xv in xs:
        X = np.column_stack([m[xv], np.ones(n), m[ctl].to_numpy(float)]); c = np.zeros(X.shape[1]); c[0] = 1
        est, se, s, _ = ols_contrast(m[yv].to_numpy(float), X, c, cc, cc.max() + 1); rows.append(dict(score=xv, est=est, se=se, t=est / se)); infl.append(s / se)
    crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
    A = dict(grid=rows, supt_crit=float(crit), excl_zero_pointwise=int(sum(abs(r['t']) > 1.96 for r in rows)), excl_zero_uniform=int(sum(abs(r['t']) > crit for r in rows)))
    print(yv, [(r['score'], round(r['t'], 2)) for r in rows], round(crit, 2), flush=True)
    B = district_b.run(yv, m[yv], m.BDEI_score, np.column_stack([np.ones(n), m[ctl].to_numpy(float)]), loc=m.DISTRICT, lat=m.lat, lon=m.lon,
                       cluster=m.reg_bez, conley=(50, 100, 200, 400), ranges=(25, 50, 100, 200, 400, 800))
    res[yv] = dict(A=A, B=B)
json.dump(res, open(f'{out}/gv_summary.json', 'w'), indent=1)
