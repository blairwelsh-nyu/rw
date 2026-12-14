"""De Juan, Haass, Koos, Riaz and Tichelbaecker (APSR 2024), War and Nationalism (WWI fatalities and the far right).

Usage: python3 audit_dj.py <ww1_main_data.rds> <output dir>
Figure 6, pooled models (authors' R script): NSDAP and DNVP vote shares in Weimar elections by
county on the binned WWI casualty fatality rate, with army-corps district, city and election fixed
effects; standard errors clustered on county. County coordinates are in the archive. The placebo
exposure is constant over elections within a county.
"""
import sys, json, warnings
import numpy as np, pandas as pd, rdata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

warnings.simplefilter('ignore')
f, out = sys.argv[1:3]
d = rdata.read_rds(f); d.columns = [str(c) for c in d.columns]
res = {}
for yv in ('nsdap_share', 'dnvp_share'):
    m = d[[yv, 'pct_dead_bin', 'korps_no', 'stadt_dummy', 'election_id', 'ID', 'lat', 'lon']].copy()
    for c in ('pct_dead_bin', 'lat', 'lon', yv): m[c] = pd.to_numeric(m[c], errors='coerce')
    m = m.dropna().reset_index(drop=True)
    g = m.groupby('ID')[['lat', 'lon']].transform('mean')
    C = district_b.dummies(m.korps_no.astype(str), m.stadt_dummy.astype(str), m.election_id.astype(str))
    res[yv] = district_b.run(yv, m[yv], m.pct_dead_bin, C, loc=m.ID.astype(str), lat=g.lat, lon=g.lon, cluster=m.ID.astype(str),
                             coarse={'army corps district': m.korps_no.astype(str)}, conley=(50, 100, 200, 400),
                             ranges=(10, 25, 50, 100, 200, 400, 800))
    res[yv]['exposure_values'] = sorted(m.pct_dead_bin.unique().tolist())[:6]
json.dump(res, open(f'{out}/dj_summary.json', 'w'), indent=1)
