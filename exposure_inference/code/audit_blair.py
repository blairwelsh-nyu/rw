"""Blair (BJPS 2022), Civil War and Citizens' Demand for the State: Table 2 and Diagnostic B.

Usage: python3 audit_blair.py <residents_data.dta> <output dir>
Table 2 (author's do-file): preference for state, local or UN security provision on wartime violence
near the community (ACLED: number of events, any event, proximity to nearest event), individual
controls and district fixed effects; survey weights, communities as primary sampling units, counties
as strata. Exposure is constant within community (245 communities with coordinates).
Published table not read (paywalled): estimates are unverified.
Placebo: Gaussian noise (exponential plus nugget, fitted to the district-demeaned exposure) at the
community coordinates, mapped to the exposure's distribution. The archive has one buffer definition
and no event file, so Diagnostic A is not run.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import spatial

f, out = sys.argv[1:3]
rng = np.random.default_rng(20261216)
REPS = 1000
d = pd.read_stata(f, convert_categoricals=False)
tribes = list(d.columns[list(d.columns).index('r2_c_bassa'):list(d.columns).index('r2_c_other') + 1])
ictl = ['r2_c_age_imputed', 'r2_c_male', 'r2_c_born_town', 'r2_c_past_lead', 'r2_c_past_leadrel',
        'r2_c_prewar_unemployed', 'r2_c_prewar_land_any'] + tribes
dfe = [c for c in d.columns if c.startswith('district_fe')]
res = {}
for yv in ('r2_c_state_top', 'r2_c_local_top', 'r2_c_unmil_top'):
    for xv in ('acled_num_wartime', 'acled_any_wartime', 'acled_any_wartime_d_i10'):
        m = d[[yv, xv, 'pweight', 'commcode', 'county', 'district', 'latitude', 'longitude'] + ictl + dfe].dropna().reset_index(drop=True)
        n = len(m); w = m.pweight.to_numpy(float)
        C = np.column_stack([np.ones(n), m[ictl + dfe].to_numpy(float)])
        Q, R = np.linalg.qr(C); C = C[:, np.abs(np.diag(R)) > 1e-8 * np.abs(np.diag(R)).max()]
        sw = np.sqrt(w); Cw = C * sw[:, None]
        Qc, _ = np.linalg.qr(Cw)
        M = lambda v: v * sw - Qc @ (Qc.T @ (v * sw))            # weighted residual-maker (returns sqrt(w)-scaled)
        yt = M(m[yv].to_numpy(float))
        com, ci = np.unique(m.commcode.to_numpy(), return_inverse=True); G = len(com)
        first = np.array([np.flatnonzero(ci == k)[0] for k in range(G)])
        lat, lon = m.latitude.to_numpy(float)[first], m.longitude.to_numpy(float)[first]
        strat = pd.factorize(m.county)[0][first]; dist = m.district.to_numpy()[first]
        xi = m[xv].to_numpy(float)
        xc = np.bincount(ci, weights=xi) / np.bincount(ci)          # community mean (exposure is near-constant within community)
        within_var = float(((xi - xc[ci]) ** 2).sum() / ((xi - xi.mean()) ** 2).sum())

        def fit(xind):
            xt = M(xind); b = (xt @ yt) / (xt @ xt)
            s = np.bincount(ci, weights=xt * (yt - b * xt), minlength=G) / (xt @ xt)
            v = 0.0
            for h in np.unique(strat):                              # Stata svy linearised variance
                sh = s[strat == h]; v += len(sh) / (len(sh) - 1) * ((sh - sh.mean()) ** 2).sum()
            return b, b / np.sqrt(v), s

        b, t_pub, s = fit(xi)
        nb = spatial.knn_weights(lat, lon, 5)
        xt = M(xi); e = np.bincount(ci, weights=(yt - b * xt) * sw, minlength=G) / np.bincount(ci, weights=w)
        mI, mz, _ = spatial.moran(e, nb, rng)
        alt = {f'Conley {bw} km': float(b / spatial.conley_se(s, lat, lon, bw)) for bw in (25, 50, 100)}
        alt['district clusters'] = float(b / spatial.grouped_se(s, dist)[0])
        _, di = np.unique(dist, return_inverse=True)
        xdm = xc - (np.bincount(di, weights=xc) / np.bincount(di))[di]
        fp = spatial.fit_exp_nugget(xdm / xdm.std(), lat, lon, np.zeros(G, int), ranges=[5, 10, 20, 35, 50, 75, 100, 150, 200, 300])
        F = spatial.field_factors(lat, lon, np.zeros(G, int), fp['rho'], fp['tau'])
        xs = np.sort(xc); tt = np.empty(REPS); mor = np.empty(REPS)
        for r in range(REPS):
            p = xs[np.argsort(np.argsort(spatial.draw_field(F, G, rng)))]
            _, tt[r], _ = fit(p[ci]); mor[r] = spatial.moran(p, nb)[0]
        res[f'{yv}|{xv}'] = dict(n=n, communities=int(G), share_exposure_variance_within_community=within_var, coef=float(b), t=float(t_pub), se=float(b / t_pub),
                                 moran_resid_I=float(mI), moran_resid_z=float(mz), alt_t=alt,
                                 noise=dict(range_km=fp['rho'], nugget=fp['tau']),
                                 moran_exposure_real=float(spatial.moran(xc, nb)[0]), moran_exposure_placebo=float(mor.mean()),
                                 share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
                                 reject_rate_5pct=float((np.abs(tt) > 1.96).mean()), abs_t_q95=float(np.quantile(np.abs(tt), .95)))
        r_ = res[f'{yv}|{xv}']
        print(yv, xv, 'n %d coef %.3f se %.3f t %.2f | Moran e %.2f (z %.1f) | alt %s | noise %s | placebo share %.3f reject %.3f | Moran x %.2f vs %.2f'
              % (n, b, r_['se'], t_pub, mI, mz, {k: round(v, 2) for k, v in alt.items()}, r_['noise'],
                 r_['share_abs_t_ge_published'], r_['reject_rate_5pct'], r_['moran_exposure_real'], r_['moran_exposure_placebo']), flush=True)
json.dump(res, open(f'{out}/blair_summary.json', 'w'), indent=1)
