"""Pengl, Roessler and Rueda (APSR 2022), cash crops and ethnic identification: Table 1 and both diagnostics.

Usage: python3 audit_pengl.py <pickle of data_ab.rds> <output dir>
Table 1 Model 1 (authors' script regs_ab_table1_new.R, which matches the posted table): ethnic over national identification (scaled) on colonial cash crop
value per square km in the respondent's ethnic-homeland polygon (scaled), individual, geographic and
historical controls, country-by-round fixed effects; clustered by survey location.
Posted result: 0.013 (0.004), N = 126,995.
Diagnostic A: the archive also holds cash crop value summed within 5 to 100 km of the survey
location. These are converted to value per square km of buffer and scaled; this buffer measure is
this script's construction, not a specification in the paper's Table 1.
Diagnostic B: Gaussian noise at survey locations (exponential plus nugget within country, fitted to
the exposure net of controls), added to the part of exposure explained by controls.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import spatial, diag

f, out = sys.argv[1:3]
rng = np.random.default_rng(20261218)
REPS = 1000
d = pd.read_pickle(f); d.columns = [str(c) for c in d.columns]
num = ['sex', 'age', 'age2', 'urban', 'ea_sex', 'ea_age', 'ruggedness_nunn_puga', 'elevation_mean', 'malaria_suit_max',
       'TSI_CRU_mean_1901_1920', 'temperature_fao', 'precipitation_fao', 'coast_log', 'latitude', 'agric_suit',
       'longitude', 'lpopc_hyde_meanprecol_poly', 'explorers_log', 'cities_log', 'capital_log', 'dist.prot_log', 'dist.print_log']
fac = ['f.educ', 'f.food', 'f.income', 'f.water']
BUF = [5, 10, 15, 20, 25, 50, 100]
need = ['identity_more_ethnic_sc', 'crop_poly_sc', 'country_survey_round', 'loc.id', 'country_iso3c'] + num + fac
m = d[need + [f'hance_crops5_sum_{r}km' for r in BUF]].dropna(subset=need).reset_index(drop=True)
n = len(m)
C = np.column_stack([m[num].to_numpy(float)] + [pd.get_dummies(m[c].astype(str), drop_first=True).to_numpy(float) for c in fac]
                    + [pd.get_dummies(m.country_survey_round.astype(str)).to_numpy(float)])
C = (C - C.mean(0)) / (C.std(0) + 1e-12); C = np.column_stack([np.ones(n), C])
Q, R = np.linalg.qr(C); Q = Q[:, np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max()]
k = Q.shape[1] + 1
M = lambda v: v - Q @ (Q.T @ v)
y = M(m.identity_more_ethnic_sc.to_numpy(float))
loc, li = np.unique(m['loc.id'].astype(str).to_numpy(), return_inverse=True); G = len(loc)
adj = G / (G - 1) * (n - 1) / (n - k)


def fit(xr):
    b = (xr @ y) / (xr @ xr); s = xr * (y - b * xr) / (xr @ xr)
    g = np.bincount(li, weights=s, minlength=G)
    return b, np.sqrt(adj * (g ** 2).sum()), g, s


x = m.crop_poly_sc.to_numpy(float); xr = M(x)
b, se, g, s = fit(xr); t_pub = b / se
print('REPRO Model 1: coef %.4f se %.4f t %.2f N %d locations %d (posted 0.013 (0.004), N 126,995)' % (b, se, t_pub, n, G), flush=True)

# Diagnostic A
rows = [dict(spec='polygon', radius=0, est=b, se=se, t=t_pub)]; infl = [g * np.sqrt(adj)]
for r in BUF:
    v = m[f'hance_crops5_sum_{r}km'].to_numpy(float) / (np.pi * r * r); ok = ~np.isnan(v)
    v = np.where(ok, v, np.nanmean(v)); v = (v - v.mean()) / v.std()
    bb, ss, gg, _ = fit(M(v)); rows.append(dict(spec=f'{r} km buffer', radius=r, est=bb, se=ss, t=bb / ss, missing=int((~ok).sum()))); infl.append(gg * np.sqrt(adj))
tab = pd.DataFrame(rows); tab.to_csv(f'{out}/pengl_grid.csv', index=False); print(tab.round(4).to_string(index=False), flush=True)
crit, _ = diag.supt_multiplier(np.column_stack(infl), 9999, rng)
A = dict(supt_crit=float(crit), uniform_ci_polygon=[float(b - crit * se), float(b + crit * se)], specs=len(tab),
         same_sign=int((np.sign(tab.est) == np.sign(b)).sum()), excl_zero_pointwise=int((tab.t.abs() > 1.96).sum()),
         excl_zero_uniform=int((tab.t.abs() > crit).sum()))
print(A, flush=True)

# Diagnostic B (location level)
first = np.array(pd.Series(np.arange(n)).groupby(li).first())
lat, lon, ctry = m.latitude.to_numpy(float)[first], m.longitude.to_numpy(float)[first], m.country_iso3c.astype(str).to_numpy()[first]
nl = np.bincount(li).astype(float)
within = float(((x - (np.bincount(li, weights=x) / nl)[li]) ** 2).sum() / ((x - x.mean()) ** 2).sum())
nb = spatial.knn_weights(lat, lon, 5)
mI, mz, _ = spatial.moran(np.bincount(li, weights=y - b * xr) / nl, nb, rng, perms=199)
alt = {'location (published)': float(t_pub)}
for bw in (100, 250, 500):
    alt[f'Conley {bw} km'] = float(b / spatial.conley_se(g, lat, lon, bw))
for sdeg in (1, 2):
    alt[f'{sdeg}-degree cells'] = float(b / spatial.grouped_se(g, np.floor(lat / sdeg).astype(int) * 1000 + np.floor(lon / sdeg).astype(int))[0])
alt['country'] = float(b / spatial.grouped_se(g, ctry)[0])
print('Moran resid %.3f z %.1f; alt t %s; exposure variance within location %.3f' % (mI, mz, {k_: round(v, 2) for k_, v in alt.items()}, within), flush=True)
xl = np.bincount(li, weights=xr) / nl                       # location mean of exposure net of controls
fp = spatial.fit_exp_nugget(xl / xl.std(), lat, lon, ctry, ranges=[10, 25, 50, 100, 200, 400, 800])
F = spatial.field_factors(lat, lon, ctry, fp['rho'], fp['tau'])
sd = xl.std(); tt = np.empty(REPS); mor = []
alt_draw = {k_: np.empty(REPS) for k_ in ('2-degree cells', 'country')}
lab2 = np.floor(lat / 2).astype(int) * 1000 + np.floor(lon / 2).astype(int)
for r in range(REPS):
    z = sd * spatial.draw_field(F, G, rng)
    bp, sp, gp, _ = fit(M(z[li])); tt[r] = bp / sp
    alt_draw['2-degree cells'][r] = bp / spatial.grouped_se(gp, lab2)[0]; alt_draw['country'][r] = bp / spatial.grouped_se(gp, ctry)[0]
    if r < 50:
        mor.append(spatial.moran(z, nb)[0])
B = dict(moran_resid_I=float(mI), moran_resid_z=float(mz), alt_t=alt, exposure_variance_within_location=within,
         noise=dict(range_km=fp['rho'], nugget=fp['tau']), moran_exposure_net_real=float(spatial.moran(xl, nb)[0]),
         moran_exposure_net_placebo=float(np.mean(mor)), placebo_reps=REPS,
         share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()), reject_rate_5pct=float((np.abs(tt) > 1.96).mean()),
         abs_t_q95=float(np.quantile(np.abs(tt), .95)),
         other_se={k_: dict(share_abs_t_ge=float((np.abs(v) >= abs(alt[k_])).mean()), reject_rate_5pct=float((np.abs(v) > 1.96).mean())) for k_, v in alt_draw.items()})
res = dict(n=n, locations=int(G), coef=float(b), se=float(se), t=float(t_pub), A=A, B=B)
json.dump(res, open(f'{out}/pengl_summary.json', 'w'), indent=1); print(json.dumps(B, indent=1))
