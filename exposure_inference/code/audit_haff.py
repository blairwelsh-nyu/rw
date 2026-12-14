"""Haffert (APSR 2022), The Long-Term Effects of Oppression: Prussia, Political Catholicism, and the AfD.

Usage: python3 audit_haff.py <dataset_municipalities.dta> <output dir>
Table 1 (author's do-file), West German municipalities, weighted by voters, state fixed effects:
column 1, AfD share 2017 on Catholic share; column 2 adds Prussia and Catholic share x Prussia. The
published standard errors are Conley with a 50 km uniform cutoff (acreg); the same kernel is used
here as the published standard error, on municipality centroids from the archive.
The noise is fitted within states (within 2-degree longitude bands for states above 1,500 units).
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False)
d = d[d.east == 0].dropna(subset=['afd_share', 'catholic_share', 'prussia', 'voters', '_CX', '_CY']).reset_index(drop=True)
d['cp'] = d.catholic_share * d.prussia
blk = d.state.astype(str)
big = blk.map(blk.value_counts()) > 1500
blk = np.where(big, blk + '_' + np.floor(d._CX / 2).astype(int).astype(str), blk)
S = district_b.dummies(d.state)
kw = dict(loc=d.ID, lat=d._CY, lon=d._CX, weights=d.voters, block=blk, pub_kernel=(50, 'uniform'), conley=(100, 200),
          coarse={'county 1890': d.county1890.fillna('none'), 'state': d.state}, ranges=(5, 10, 25, 50, 100, 200, 400), reps=500)
res = {}
res['col1'] = district_b.run('Col 1: Catholic share', d.afd_share, d.catholic_share, S, **kw)
res['col2'] = district_b.run('Col 2: Catholic share x Prussia', d.afd_share, d.cp,
                             np.column_stack([S, d.catholic_share, d.prussia]), **kw)
json.dump(res, open(f'{out}/haff_summary.json', 'w'), indent=1)
