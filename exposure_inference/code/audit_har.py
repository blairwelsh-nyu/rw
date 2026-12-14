"""Harada, Ito and Smith (JOP 2024), Destruction from Above: Long-Term Legacies of the Tokyo Air Raids.

Usage: python3 audit_har.py <census_data4.csv> <output dir>
Authors' R script (3_Census): neighbourhood census outcomes on the share of the neighbourhood
damaged in the 1945 air raids, with spatial covariates, 35 prewar-district fixed effects, and
flexible functions of distance to the palace, distance to the nearest aiming point and location;
weighted by population. The authors' main model is a GAM; their polynomial version (degree 5 in
each distance and jointly in longitude and latitude) is used here, for each census year, with HC1
standard errors. Neighbourhood coordinates are in the archive. The noise is fitted within districts.
"""
import sys, json, itertools
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import district_b

f, out, ys = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
D = pd.read_csv(f, low_memory=False)
cov = ['ratio_residential', 'poly_area_ln', 'n_neighbor', 'PopDensity_1939_km2_ln', 'mean_elevation_ln', 'mean_slope_ln', 'river_distance_ln',
       'railway_length_ln', 'n_stations', 'SpLag_railway_length_ln', 'SpLag_n_stations']
res = {}
for yr, yv in itertools.product((1995, 2000, 2005, 2010, 2015), ys):
    d = D[D.year == yr]
    m = d[[yv, 'ratio_damage', 'pop', 'key_code', 'prewar_district', 'longitude', 'latitude', 'z_lon', 'z_lat', 'palace_dist_ln', 'minTargetDistance_ln'] + cov].replace([np.inf, -np.inf], np.nan).dropna().reset_index(drop=True)
    m = m[m['pop'] > 0].reset_index(drop=True)
    P = [m.palace_dist_ln ** k for k in range(1, 6)] + [m.minTargetDistance_ln ** k for k in range(1, 6)]
    P += [m.z_lon ** i * m.z_lat ** j for i, j in itertools.product(range(6), range(6)) if 1 <= i + j <= 5]
    if len(m) < 500:
        res[f'{yv}|{yr}'] = dict(n=len(m)); continue
    C = np.column_stack([district_b.dummies(m.prewar_district), m[cov].to_numpy(float)] + [np.asarray(p, float) for p in P])
    C[:, 1:] = (C[:, 1:] - C[:, 1:].mean(0)) / np.where(C[:, 1:].std(0) > 0, C[:, 1:].std(0), 1)
    res[f'{yv}|{yr}'] = district_b.run(f'{yv} {yr}', m[yv], m.ratio_damage, C, loc=m.key_code, lat=m.latitude, lon=m.longitude, weights=m['pop'],
                             block=m.prewar_district, coarse={'prewar district': m.prewar_district}, conley=(1, 2, 5, 10),
                             ranges=(0.25, 0.5, 1, 2, 4, 8, 16), reps=300)
json.dump(res, open(f'{out}/har_summary.json', 'w'), indent=1)
