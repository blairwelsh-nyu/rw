"""Ziblatt, Hilbig and Bischof (APSR 2024), Wealth of Tongues.

Usage: python3 audit_zhb.py <data_main.rds> <vg2500_krs.shp> <output dir>
Table 1 (authors' R script): AfD party vote share 2017 in German counties on standardised dialectal
distance from standard German (contemporary and historical measure), without controls and with
controls and state fixed effects; robust standard errors (felm clustered on the county itself).
County centroids are computed from the shapefile in the archive.
"""
import sys, json, warnings
import numpy as np, pandas as pd, rdata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b, shp

warnings.simplefilter('ignore')
f, sf, out = sys.argv[1:4]
d = rdata.read_rds(f); d.columns = [str(c) for c in d.columns]
d['ags_2017'] = d.ags_2017.astype(str).str.zfill(5)
g = shp.dbf(sf[:-3] + 'dbf'); c = shp.centroids(sf); g['lon'], g['lat'] = c[:, 0], c[:, 1]
d = d.merge(g.groupby('RS')[['lon', 'lat']].mean(), left_on='ags_2017', right_index=True, how='left')
print('counties', len(d), 'without centroid', int(d.lat.isna().sum()))
d['hannover_dist_hist'] = d.hannover_sim.max() - d.hannover_sim
ctl = ['pop_density', 'pop_total', 'gdp_nominal_2016', 'wage_nominal2016', 'relig_cath_2011', 'unemp_rate_tot',
       'cdu_csu_party_13', 'commuters_capita_in_2017', 'dist_to_state_capital']
res = {}
for xv in ('hannover_dist', 'hannover_dist_hist'):
    for full in (False, True):
        m = d[['afd_party_17', xv, 'state', 'ags_2017', 'lat', 'lon'] + (ctl if full else [])].dropna().reset_index(drop=True)
        x = (m[xv] - m[xv].mean()) / m[xv].std()
        C = np.column_stack([district_b.dummies(m.state), m[ctl].to_numpy(float)]) if full else np.ones((len(m), 1))
        k = f"{xv}|{'controls and state effects' if full else 'no controls'}"
        res[k] = district_b.run(k, m.afd_party_17, x, C, loc=m.ags_2017, lat=m.lat, lon=m.lon, cluster=m.ags_2017,
                                coarse={'state': m.state}, conley=(50, 100, 200, 400), ranges=(10, 25, 50, 100, 200, 400, 800))
json.dump(res, open(f'{out}/zhb_summary.json', 'w'), indent=1)
