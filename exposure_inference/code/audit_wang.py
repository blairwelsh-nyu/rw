"""Wang (BJPS 2021), The Political Legacy of Violence During China's Cultural Revolution.

Usage: python3 audit_wang.py <chinasurvey.dta> <output dir>
Table 2 (author's do-file): survey respondents (locals only) in 59 prefectures; political attitudes
on Cultural Revolution deaths per population in the prefecture; minimum controls (gazetteer length,
province fixed effects) and full controls (individual and 16 prefecture-level controls); standard
errors clustered on prefecture. The posted log gives, for trust in central leaders, -0.0925 (0.0326)
with minimum controls and -0.2594 (0.0374) with full controls. Prefecture coordinates are in the
archive; the exposure is constant within prefecture.
"""
import sys, json, warnings
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

warnings.simplefilter('ignore')
f, out = sys.argv[1:3]
d = pd.read_stata(f, convert_categoricals=False); d = d[d.local == 1]
ind = ['male', 'age', 'agesquare', 'han', 'goodclass', 'midclass']
pre = ['sexratio_1964_pre', 'urbanpopratio_1964_pre', 'qingrebellion', 'popdensity1964', 'lnpergdp', 'shouzai', 'extrap', 'pmd', 'longitude',
       'latitude', 'resource', 'colony', 'suit_m', 'distancetobeijing', 'riverlength']
def full(v):                                   # the do-file uses Stata variable abbreviations
    c = [x for x in d.columns if x == v] or [x for x in d.columns if x.startswith(v)]
    assert len(c) == 1, (v, c); return c[0]
pre = [full(v) for v in pre]
res = {}
for yv in ('trustcentralhead', 'lackingdemocracy', 'lackingfreeexpression', 'everprotested'):
    for nm, ctl in (('minimum controls', ['log_accountlength']), ('full controls', ['log_accountlength'] + ind + pre)):
        m = d[list(dict.fromkeys([yv, 'CRdeath_pop_prefecture', 'prov', 'city_id', 'latitude', 'longitude'] + ctl))].dropna().reset_index(drop=True)
        C = np.column_stack([district_b.dummies(m.prov), m[ctl].to_numpy(float)])
        res[f'{yv}|{nm}'] = district_b.run(f'{yv}, {nm}', m[yv], m.CRdeath_pop_prefecture, C, loc=m.city_id, lat=m.latitude, lon=m.longitude,
                                           cluster=m.city_id, coarse={'province': m.prov}, conley=(250, 500, 1000),
                                           ranges=(50, 100, 200, 400, 800, 1600))
json.dump(res, open(f'{out}/wang_summary.json', 'w'), indent=1)
