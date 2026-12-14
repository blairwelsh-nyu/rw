"""Bautista, Gonzalez, Martinez, Munoz and Prem (AJPS 2023), The Geography of Repression and Opposition to Autocracy.

Usage: python3 audit_baut.py <FinalDatasetForReplication.dta> <output dir>
Tables 2 and 3 (authors' do-file): Chilean counties, weighted by 1970 population, province fixed
effects and 1970 controls, robust standard errors. Exposure: indicator for a military base in the
county before the coup, and log distance to the nearest base. Outcomes: victims per 10,000
inhabitants (first stage), voter registration and the No vote share in 1988 (reduced forms).
The authors report Conley standard errors as a robustness check. Posted tables give 2.086 (0.407)
for victims on military presence, 9.255 (4.377) for registration, 2.242 (1.014) for the No share.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False)
if 'MainSample' in d: d = d[d.MainSample == 1]
ctl = ['share_allende70', 'share_alessandri70', 'lnDistStgo', 'lnDistRegCapital', 'Pop70_pthousands', 'sh_rural_70']
res = {}
for xv in ('DMilitaryPresence', 'LnDistMilitaryBase'):
    for yv in ('shVictims_70', 'Share_reg70_w2', 'VoteShareNo'):
        m = d[[yv, xv, 'IDProv', 'Pop70', 'comuna', 'latitud', 'longitud'] + ctl].dropna().reset_index(drop=True)
        C = np.column_stack([district_b.dummies(m.IDProv), m[ctl].to_numpy(float)])
        res[f'{yv}|{xv}'] = district_b.run(f'{yv} on {xv}', m[yv], m[xv], C, loc=m.comuna, lat=m.latitud, lon=m.longitud,
                                           weights=m.Pop70, coarse={'province': m.IDProv}, conley=(50, 100, 200, 346),
                                           ranges=(10, 25, 50, 100, 200, 400, 800))
json.dump(res, open(f'{out}/baut_summary.json', 'w'), indent=1)
