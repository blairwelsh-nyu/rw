"""Charnysh (World Politics 2022), Explaining Out-Group Bias in Weak States (1891-92 famine relief).

Usage: python3 audit_char.py <DatasetMainMay2021.csv> <output dir>
Table 2 (author's R script): relief outcomes in Russian districts on the Muslim share in 1870, with
the share of other non-Orthodox, grain reserves, controls, latitude x longitude and province fixed
effects; HC1 standard errors. PC1 is the first principal component of six relief measures, rebuilt
here from the correlation matrix (its sign is set so that it correlates positively with months on
relief). District coordinates are in the archive.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out = sys.argv[1:3]
d = pd.read_csv(f)
rel = ['onrelief_avg', 'LocalAidAllPuds', 'StateAidAllPuds', 'PudovNaEdokaMean', 'reliefmonths', 'onset_mo']
r = d[rel].dropna(); z = (r - r.mean()) / r.std(ddof=0)
lam, V = np.linalg.eigh(np.corrcoef(z.T)); v = V[:, -1]; pc = z.to_numpy() @ v / np.sqrt(lam[-1])
pc *= np.sign(np.corrcoef(pc, r.reliefmonths)[0, 1]); d.loc[r.index, 'PC1'] = pc
d['lstate'] = np.log(d.StateAidAllPuds + 1); d['llocal'] = np.log(d.LocalAidAllPuds + 1); d['latlong'] = d.lat * d.long
d['LnTotPop'] = np.log(d.TotPop); d['AvgRecrHeightM'] = d.AvgRecrHeight / 100
ctl = ['sh_nonOrthNonMusl1870', 'ostatokpp2c', 'UrbanShare1883', 'HarvestDrop2', 'AvgCommuneLandPP', 'AvgRecrHeightM', 'lnrailDist',
       'captPerArea', 'lndistStPetKm', 'serfperc1', 'DvorsWithHorsesPct', 'nobilityper1000pop77', 'blacksoil', 'ln_area', 'lat', 'long',
       'latlong', 'LnTotPop']
res = {}
for yv in ('PC1', 'reliefmonths', 'onset_mo', 'PudovNaEdokaMean', 'onrelief_avg', 'lstate', 'llocal'):
    m = d[[yv, 'sh_muslim_1870', 'gub_name', 'ter_ID'] + ctl].dropna().reset_index(drop=True)
    C = np.column_stack([district_b.dummies(m.gub_name), m[ctl].to_numpy(float)])
    res[yv] = district_b.run(yv, m[yv], m.sh_muslim_1870, C, loc=m.ter_ID, lat=m.lat, lon=m.long, coarse={'province': m.gub_name},
                             conley=(100, 250, 500), ranges=(25, 50, 100, 200, 400, 800, 1200))
json.dump(res, open(f'{out}/char_summary.json', 'w'), indent=1)
