"""Pardelli and Kustov (World Politics 2022), When Coethnicity Fails.

Usage: python3 audit_pk.py <When Co-ethnicity Fails_World Politics.csv> <output dir>
Authors' R script: Brazilian municipalities; Afro-descendant share in 2000 and public goods in 2000
on state capacity in 1920 (log municipal revenue per capita), and education quality on the
Afro-descendant share; state fixed effects and geographic controls; standard errors clustered on
1920 comparable areas. Municipality coordinates are in the archive; the noise is fitted within states.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out = sys.argv[1:3]
d = pd.read_csv(f, low_memory=False); d['id'] = np.arange(len(d))
ctl = ['area.log', 'altitude', 'rain', 'sun', 'ln.dist.coast', 'ln.dist.capital', 'longitude', 'latitude']
res = {}
for yv, xv in (('afrodes.prop.2000', 'ln.pc.receita1920.sd'), ('pg.2000.sd', 'ln.pc.receita1920.sd'), ('educ.qual.2000.sd', 'afrodes.prop.2000')):
    m = d[[yv, xv, 'state', 'amc1920', 'id'] + ctl].dropna().reset_index(drop=True)
    C = np.column_stack([district_b.dummies(m.state), m[ctl].to_numpy(float)])
    res[f'{yv}|{xv}'] = district_b.run(f'{yv} on {xv}', m[yv], m[xv], C, loc=m.id, lat=m.latitude, lon=m.longitude, cluster=m.amc1920,
                                       block=m.state, coarse={'state': m.state}, conley=(100, 250, 500), ranges=(10, 25, 50, 100, 200, 400, 800), reps=500)
json.dump(res, open(f'{out}/pk_summary.json', 'w'), indent=1)
