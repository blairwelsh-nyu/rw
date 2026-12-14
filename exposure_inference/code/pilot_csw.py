"""Carter, Shaver and Wright (JOP 2019): grid-cell models of Table 1 and Diagnostic B.

Usage: python3 pilot_csw.py <full_data_unitsappended_tr.dta> <output dir>
Table 1 Models 5 and 6 (authors' do-file): number of ethnic groups in a PRIO-GRID cell on terrain
(variance of ruggedness; mean ruggedness), distance to capital and border, cell area, three crop
suitability measures and country fixed effects; standard errors clustered by administrative unit.
Cell centroids come from the PRIO-GRID row and column numbers (0.5 degree cells).
Noise is simulated within blocks: countries, with countries of more than 1,500 cells cut into
15-degree longitude bands.
"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import spatial
from scipy.spatial import cKDTree


def xyz(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])

f, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(20261215)
REPS = 1000
RANGES = [50, 100, 200, 400, 800, 1600]
ctl = ['cap_dist000', 'contig_dist000', 'cellarea_scale', 'A_Wh_mean', 'A_WR_mean', 'A_DR_mean']
d = pd.read_stata(f, columns=['gid', 'col', 'row', 'ccode', 'ethgroup_count', 'rugg_var', 'rugged', 'admin_cluster_id',
                              'dup92', 'province_data'] + ctl, convert_categoricals=False)
d = d[(d.dup92 == 1) & (d.province_data == 0)]
res = {}
for model, xvar in (('model5_rugg_var', 'rugg_var'), ('model6_rugged', 'rugged')):
    s = d[['ethgroup_count', xvar, 'ccode', 'admin_cluster_id', 'col', 'row'] + ctl].dropna().reset_index(drop=True)
    n = len(s)
    lat, lon = -90 + (s.row.to_numpy() - 0.5) * 0.5, -180 + (s.col.to_numpy() - 0.5) * 0.5
    cc = s.ccode.to_numpy()
    C = np.column_stack([s[ctl].to_numpy(float), pd.get_dummies(cc).to_numpy(float)])
    Q, _ = np.linalg.qr(C)
    M = lambda v: v - Q @ (Q.T @ v)
    k = np.linalg.matrix_rank(C) + 1
    y, x = s.ethgroup_count.to_numpy(float), s[xvar].to_numpy(float)
    yt = M(y)
    _, cl = np.unique(s.admin_cluster_id.to_numpy(), return_inverse=True)
    G = cl.max() + 1
    adj = G / (G - 1) * (n - 1) / (n - k)

    def fit(xv_resid):
        b = (xv_resid @ yt) / (xv_resid @ xv_resid)
        infl = xv_resid * (yt - b * xv_resid) / (xv_resid @ xv_resid)
        return b, infl

    tcl = lambda b, infl: b / np.sqrt(adj * (np.bincount(cl, weights=infl, minlength=G) ** 2).sum())
    xr = M(x)
    b, infl = fit(xr)
    t_pub = tcl(b, infl)
    se = b / t_pub
    e = yt - b * xr
    print(model, 'n', n, 'clusters', G, 'countries', len(np.unique(cc)), 'coef %.4f se %.4f t %.2f' % (b, se, t_pub), flush=True)

    P3 = xyz(lat, lon); tree = cKDTree(P3)
    nb = tree.query(P3, 9)[1][:, 1:]
    print('  neighbours done', flush=True)
    mI, mz, mp = spatial.moran(e, nb, rng, perms=199)
    mx = spatial.moran(xr, nb)[0]
    alt = {'administrative unit (published)': se,
           'heteroskedasticity-robust': float(np.sqrt(n / (n - k) * (infl ** 2).sum()))}
    for bw in (250, 500):
        m = tree.sparse_distance_matrix(tree, 2 * np.sin(bw / 6371.0 / 2), output_type='ndarray')
        dkm = 2 * 6371.0 * np.arcsin(np.clip(m['v'] / 2, 0, 1))
        alt[f'Conley {bw} km'] = float(np.sqrt((infl[m['i']] * infl[m['j']] * (1 - dkm / bw)).sum()))
        del m, dkm
        print('  Conley', bw, 'done', flush=True)
    for sdeg in (5, 10):
        alt[f'{sdeg}-degree cells'] = spatial.grouped_se(infl, np.floor(lat / sdeg).astype(int) * 1000 + np.floor(lon / sdeg).astype(int))[0]
    alt['country'] = spatial.grouped_se(infl, cc)[0]
    print('  Moran residual I %.3f z %.1f; exposure net of controls I %.3f' % (mI, mz, mx))
    print('  alt t:', {k_: round(b / v, 2) for k_, v in alt.items()}, flush=True)

    # blocks for fitting and simulating the noise
    size = pd.Series(cc).map(pd.Series(cc).value_counts()).to_numpy()
    block = np.where(size > 1500, cc * 100 + np.floor((lon + 180) / 15), cc * 100 + 99).astype(int)
    fitp = spatial.fit_exp_nugget(xr, lat, lon, block, ranges=RANGES)
    print('  ML fit of exposure net of controls: range %s km, nugget %.2f, largest block %d'
          % (fitp['rho'], fitp['tau'], np.bincount(np.unique(block, return_inverse=True)[1]).max()), flush=True)
    F = spatial.field_factors(lat, lon, block, fitp['rho'], fitp['tau'])
    sd = np.sqrt(fitp['s2'])
    tt = np.empty(REPS); mor = np.empty(REPS); alt_t = {k_: np.empty(REPS) for k_ in ('hc', 'country', 'cell5', 'cell10')}
    lab5 = np.unique(np.floor(lat / 5).astype(int) * 1000 + np.floor(lon / 5).astype(int), return_inverse=True)[1]
    lab10 = np.unique(np.floor(lat / 10).astype(int) * 1000 + np.floor(lon / 10).astype(int), return_inverse=True)[1]
    labc = np.unique(cc, return_inverse=True)[1]
    gse = lambda infl_, lab: np.sqrt((lab.max() + 1) / lab.max() * (np.bincount(lab, weights=infl_) ** 2).sum())
    for r in range(REPS):
        pr = M(sd * spatial.draw_field(F, n, rng))      # noise added to the part of exposure explained by controls
        bp, ip = fit(pr)
        tt[r] = tcl(bp, ip)
        alt_t['hc'][r] = bp / np.sqrt(n / (n - k) * (ip ** 2).sum())
        alt_t['country'][r] = bp / gse(ip, labc); alt_t['cell5'][r] = bp / gse(ip, lab5); alt_t['cell10'][r] = bp / gse(ip, lab10)
        if r % 200 == 0:
            print('  draw', r, flush=True)
        if r < 100:
            mor[r] = spatial.moran(pr, nb)[0]
    real_alt = dict(hc=b / alt['heteroskedasticity-robust'], country=b / alt['country'],
                    cell5=b / alt['5-degree cells'], cell10=b / alt['10-degree cells'])
    res[model] = dict(
        n=n, clusters=int(G), countries=int(len(np.unique(cc))), coef=float(b), se=float(se), t=float(t_pub),
        moran_resid_I=float(mI), moran_resid_z=float(mz), moran_exposure_net_real=float(mx),
        moran_exposure_net_placebo_mean=float(mor[:100].mean()),
        alt_se={k_: float(v) for k_, v in alt.items()}, alt_t={k_: float(b / v) for k_, v in alt.items()},
        fit=dict(range_km=fitp['rho'], nugget=fitp['tau']), placebo_reps=REPS,
        placebo=dict(share_abs_t_ge_published=float((np.abs(tt) >= abs(t_pub)).mean()),
                     reject_rate_5pct=float((np.abs(tt) > 1.96).mean()), abs_t_q95=float(np.quantile(np.abs(tt), .95)),
                     t_sd=float(tt.std(ddof=1))),
        placebo_other_se={k_: dict(t=float(real_alt[k_]), share_abs_t_ge=float((np.abs(v) >= abs(real_alt[k_])).mean()),
                                   reject_rate_5pct=float((np.abs(v) > 1.96).mean())) for k_, v in alt_t.items()})
    print(json.dumps(res[model], indent=1), flush=True)
    json.dump(res, open(f'{out}/csw_summary.json', 'w'), indent=1)
