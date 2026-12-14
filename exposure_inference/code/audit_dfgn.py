"""Dower, Finkel, Gehlbach and Nafziger (APSR 2018), Collective Action and Representation in Autocracy.

Usage: python3 audit_dfgn.py <event_data.dta> <UezdJoin.csv> <variables.dta> <output dir>
Table 2 (authors' do-files): peasant representation in the 1864 zemstvo assemblies on the frequency
of peasant unrest 1851-63 (share of years with any event), with distance to Moscow, soil, urban
population, population and provincial capital; robust standard errors. The instrument is the share
of serfs (serfperc1; the do-file's serfperc is a Stata abbreviation of it). Diagnostic B is run on the OLS column, the reduced form and the first stage; district
centroids are in the archive.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

ev, uj, va, out = sys.argv[1:5]
e = pd.read_stata(ev, convert_categoricals=False)
e['masterid'] = e.masterid.replace({50: 513, 26: 21, 460: 452, 461: 449})
e = e[(e.startyear >= 1851) & (e.startyear <= 1863)]
a = e.groupby(['masterid', 'startyear']).a.sum().gt(0).groupby('masterid').sum() / 13
j = pd.read_csv(uj); j = j[j.gis_id.notna() & (j.masterid != 10)]
d = j.merge(pd.read_stata(va, convert_categoricals=False), on='masterid', how='outer')
d['afreq'] = d.masterid.map(a).fillna(0)
ctl = ['distance_moscow', 'goodsoil', 'lnurban', 'lnpopn', 'province_capital']
m = d[['peasantrepresentation_1864', 'afreq', 'serfperc1', 'latitude', 'longitude', 'province', 'masterid'] + ctl].dropna().reset_index(drop=True)
C = np.column_stack([np.ones(len(m)), m[ctl].to_numpy(float)])
res = {}
kw = dict(loc=m.masterid, lat=m.latitude, lon=m.longitude, coarse={'province': m.province}, conley=(100, 250, 500),
          ranges=(25, 50, 100, 200, 400, 800, 1200))
res['ols'] = district_b.run('OLS: representation on unrest', m.peasantrepresentation_1864, m.afreq, C, **kw)
res['reduced_form'] = district_b.run('Reduced form: representation on serf share', m.peasantrepresentation_1864, m.serfperc1, C, **kw)
res['first_stage'] = district_b.run('First stage: unrest on serf share', m.afreq, m.serfperc1, C, **kw)
res['iv_ratio'] = res['reduced_form']['coef'] / res['first_stage']['coef']
json.dump(res, open(f'{out}/dfgn_summary.json', 'w'), indent=1); print('IV ratio', round(res['iv_ratio'], 3))
