"""Hager and Hilbig (AJPS 2019), Do Inheritance Customs Affect Political and Social Inequality?

Usage: python3 audit_hh.py <Data_Main.csv> <output dir>
Tables 1 and 2 (authors' R script): share of women in German municipal councils (and Rotary
outcomes where a chapter exists) on an indicator for equitable inheritance customs, without controls
and with child labour 1898, welfare spending, council size, population density, population and
legal-code dummies. The authors use lm() with its default standard errors; HC1 is used here.
Municipality coordinates are in the archive; the noise is fitted within states (states above
1,200 units are cut into 1-degree longitude bands).
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out = sys.argv[1:3]
d = pd.read_csv(f, low_memory=False)
z = lambda v: (v - v.mean()) / v.std()
for c in ('gem_pop_density', 'pop_tot', 'gem_council'):
    d[c] = z(d[c])
rot = d.rot_nearest_neighbor == 0
d.loc[rot, 'rot_fem_share_z'] = z(d.loc[rot, 'rot_fem_share'])
res = {}
specs = {'women in council, no controls': ('gem_women_share', [], False, None),
         'women in council, controls': ('gem_women_share', ['childlabor_mean_1898', 'support_expenses_total_capita', 'gem_council', 'gem_pop_density', 'pop_tot'], True, None),
         'Rotary female share, controls': ('rot_fem_share_z', ['childlabor_mean_1898', 'support_expenses_total_capita', 'gem_pop_density', 'pop_tot'], True, rot)}
for nm, (yv, ctl, law, keep) in specs.items():
    m = (d if keep is None else d[keep])[[yv, 'fair_dic', 'AGS', 'lon', 'lat', 'state', 'county', 'law_cat'] + ctl].dropna().reset_index(drop=True)
    C = np.column_stack([district_b.dummies(m.law_cat) if law else np.ones((len(m), 1))] + ([m[ctl].to_numpy(float)] if ctl else []))
    blk = m.state.astype(str); big = blk.map(blk.value_counts()) > 1200
    blk = np.where(big, blk + '_' + np.floor(m.lon).astype(int).astype(str), blk)
    print(nm, 'largest block', pd.Series(blk).value_counts().max(), flush=True)
    res[nm] = district_b.run(nm, m[yv], m.fair_dic, C, loc=m.AGS, lat=m.lat, lon=m.lon, block=blk,
                             coarse={'county': m.county, 'state': m.state}, conley=(25, 50, 100, 200),
                             ranges=(5, 10, 25, 50, 100, 200, 400), reps=500)
json.dump(res, open(f'{out}/hh_summary.json', 'w'), indent=1)
