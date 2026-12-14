"""Mazumder (AJPS 2018), The Persistent Effect of U.S. Civil Rights Protests on Political Attitudes.

Usage: python3 audit_maz.py <abs-jop-cces-white-countydata.csv> <civil_rights_protest_final.csv> <Gaz_counties_national.csv> <output dir>
OLS table (author's R script): county means of white respondents' racial resentment, support for
affirmative action and Democratic identification (CCES 2006-11) on an indicator for a civil rights
protest in the county, 1960 controls and state fixed effects, weighted by sample size. The author
uses HC2 standard errors; HC1 is used here. County centroids are from the Census gazetteer file in
the archive. The noise is fitted within states.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

a, p, gz, out = sys.argv[1:5]
m = pd.read_csv(a, low_memory=False).merge(pd.read_csv(p, low_memory=False), on='fips', suffixes=('', '_p'))
g = pd.read_csv(gz); g.columns = [c.strip() for c in g.columns]
m = m.merge(g.rename(columns={'GEOID': 'fips', 'INTPTLAT': 'lat', 'INTPTLONG': 'lon'})[['fips', 'lat', 'lon']], on='fips', how='left')
ctl = ['pctblack', 'pcturban', 'logTotPop1960', 'medincome', 'avg.dem.vshare.pre']
res = {}
for yv in ('resent', 'affirm', 'dem'):
    d = m[[yv, 'protest_indicator', 'state.abb', 'sample.size', 'fips', 'lat', 'lon'] + ctl].replace([np.inf, -np.inf], np.nan).dropna().reset_index(drop=True)
    C = np.column_stack([district_b.dummies(d['state.abb']), d[ctl].to_numpy(float)])
    res[yv] = district_b.run(yv, d[yv], d.protest_indicator, C, loc=d.fips, lat=d.lat, lon=d.lon, weights=d['sample.size'],
                             block=d['state.abb'], coarse={'state': d['state.abb']}, conley=(50, 100, 200, 400),
                             ranges=(10, 25, 50, 100, 200, 400, 800))
json.dump(res, open(f'{out}/maz_summary.json', 'w'), indent=1)
