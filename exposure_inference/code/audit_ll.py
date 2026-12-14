"""Lankina and Libman (APSR 2021), The Two-Pronged Middle Class (rayon-level analysis).

Usage: python3 audit_ll.py <rayon.dta> <output dir>
Table 1 (authors' do-file): democratic competitiveness (Vanhanen index) and effective number of
candidates in the 1996 election in Russian rayons on the share of meshchane in the 1897 census, with
region dummies; robust standard errors. First column (region dummies only) and the column with
industrial employment, religion and coordinates. Rayon coordinates are in the archive; the noise is
fitted within regions. The exposure is measured for imperial districts, so it is
shared by the rayons of one district; standard errors clustered on imperial district are reported.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False)
d['industrial_emp'] = (d.modern_m + d.modern_f) * 100 / (d.total_m + d.total_f); d['reg'] = d.region_code
d['imp'] = d.imperialterritory.astype(str) + '|' + d.imperialdistrict.astype(str)
sets = {'region dummies': [], 'plus industry, religion, coordinates': ['industrial_emp', 'perc_rel_oldbel', 'perc_rel_cath', 'perc_rel_prot', 'perc_rel_jew', 'latitude', 'longitude']}
res = {}
for yv in ('democ_vanhanen_96', 'efnumk_96'):
    for nm, ctl in sets.items():
        m = d[list(dict.fromkeys([yv, 'perc_estmeshchane', 'reg', 'imp', 'latitude', 'longitude'] + ctl))].dropna().reset_index(drop=True)
        m['id'] = np.arange(len(m))
        C = np.column_stack([district_b.dummies(m.reg)] + ([m[ctl].to_numpy(float)] if ctl else []))
        res[f'{yv}|{nm}'] = district_b.run(f'{yv}, {nm}', m[yv], m.perc_estmeshchane, C, loc=m.id, lat=m.latitude, lon=m.longitude,
                                           block=m.reg, coarse={'imperial district': m.imp, 'region': m.reg}, conley=(100, 250, 500), ranges=(10, 25, 50, 100, 200, 400, 800))
json.dump(res, open(f'{out}/ll_summary.json', 'w'), indent=1)
