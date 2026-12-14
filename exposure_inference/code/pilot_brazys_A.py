"""Brazys and Kotsadam (ISQ 2020): reproduce Table 1 Model 1 and run Diagnostic A.

Usage: python3 pilot_brazys_A.py <path to ISQ_REPLICATION.dta> <output dir>
The data file is read by path and is never copied into the repository.
"""
import sys, re, json
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import diag

dta, out = sys.argv[1], sys.argv[2]
ALL = list(range(1, 101))
GRID = [5, 10, 15, 20, 25, 30, 40, 50, 75, 100]
it = pd.read_stata(dta, iterator=True)
cols = list(it.variable_labels())
cd = [c for c in cols if re.fullmatch(r'cd\d+', c)]
yd = [c for c in cols if re.fullmatch(r'yd\d+', c)]
base = ['age', 'age2', 'female', 'urban']
use = (['bribe_d', 'cluster', 'g_lat', 'g_lon', 'country', 'year'] + base + cd + yd
       + [f'active_binary_{r}' for r in ALL] + [f'inactive_{r}' for r in ALL])
df = pd.read_stata(dta, columns=use, convert_categoricals=False)
df = df.dropna(subset=['bribe_d', 'cluster'] + base + cd + yd + ['active_binary_50', 'inactive_50'])
n = len(df)
print('N', n, 'clusters', df.cluster.nunique())

# controls: drop collinear dummies by pivoted QR on the control block
C = np.column_stack([np.ones(n), df[cd + yd + base].to_numpy(float)])
names = ['_cons'] + cd + yd + base
keep = []
for j in range(C.shape[1]):
    trial = C[:, keep + [j]]
    if np.linalg.matrix_rank(trial.T @ trial) == len(keep) + 1:
        keep.append(j)
C = C[:, keep]
k0 = C.shape[1]
print('controls kept', k0, 'dropped', [names[j] for j in range(len(names)) if j not in keep])
T = df[[f'active_binary_{r}' for r in ALL] + [f'inactive_{r}' for r in ALL]].to_numpy(float)
print('missing in exposure columns:', int(np.isnan(T).sum()))
y = df['bribe_d'].to_numpy(float)
groups = df['cluster'].to_numpy()


def spec(r):
    a = k0 + ALL.index(r)
    return list(range(k0)) + [a, a + 100]


contrast = np.r_[np.zeros(k0), 1.0, -1.0]

# pass 1: analytic fits at all 100 radii (influence values for the multiplier band)
W = np.column_stack([C, T, y]).astype(np.float32)
# cross-products in blocks to bound memory: controls+y once, then each radius pair
order = np.argsort(groups, kind='stable'); g = groups[order]
starts = np.r_[0, np.flatnonzero(g[1:] != g[:-1]) + 1, n]
G = len(starts) - 1
res = {}
infl_all = np.empty((G, len(ALL)))
Cs, Ts, ys = C[order], T[order], y[order]
for r in ALL:
    X = np.column_stack([Cs, Ts[:, ALL.index(r)], Ts[:, 100 + ALL.index(r)]])
    Wr = np.column_stack([X, ys])
    CP = np.empty((G, k0 + 3, k0 + 3))
    for i in range(G):
        Wg = Wr[starts[i]:starts[i + 1]]
        CP[i] = Wg.T @ Wg
    xi = list(range(k0 + 2))
    est, se, infl, b = diag.cluster_fit(CP, xi, k0 + 2, n, contrast)
    ea, sa, _, _ = diag.cluster_fit(CP, xi, k0 + 2, n, np.r_[np.zeros(k0), 1.0, 0.0])
    ei, si, _, _ = diag.cluster_fit(CP, xi, k0 + 2, n, np.r_[np.zeros(k0), 0.0, 1.0])
    res[r] = dict(radius=r, diff=est, se=se, t=est / se, active=ea, active_se=sa, inactive=ei, inactive_se=si,
                  share_active=float(Ts[:, ALL.index(r)].mean()), share_inactive=float(Ts[:, 100 + ALL.index(r)].mean()))
    infl_all[:, ALL.index(r)] = infl
    if r == 50:
        print('REPRODUCTION 50 km: active %.7f (%.7f) inactive %.7f (%.7f) diff %.7f se %.7f t %.3f F %.2f'
              % (ea, sa, ei, si, est, se, est / se, (est / se) ** 2))
tab = pd.DataFrame(res.values())

rng = np.random.default_rng(20261214)
# multiplier sup-t: brief grid and the authors' full 1-100 sweep
gi = [ALL.index(r) for r in GRID]
c_grid_mult, _ = diag.supt_multiplier(infl_all[:, gi], 9999, rng)
c_all_mult, _ = diag.supt_multiplier(infl_all, 9999, rng)

# pairs cluster bootstrap on the brief grid (joint cross-products for the 10 radii)
cols_T = gi + [100 + j for j in gi]
Wg_all = np.column_stack([Cs, Ts[:, cols_T], ys])
p = Wg_all.shape[1]
CPj = np.empty((G, p, p))
for i in range(G):
    Wg = Wg_all[starts[i]:starts[i + 1]]
    CPj[i] = Wg.T @ Wg
specs = [(list(range(k0)) + [k0 + j, k0 + len(GRID) + j], contrast) for j in range(len(GRID))]
draws = diag.pairs_bootstrap(CPj, specs, p - 1, 1999, rng)
est_grid = tab.set_index('radius').loc[GRID, 'diff'].to_numpy()
c_grid_pairs, sd_pairs = diag.supt_from_draws(draws, est_grid)
print('bootstrap draws used', int((~np.isnan(draws).any(1)).sum()))

tab['in_grid'] = tab.radius.isin(GRID)
tab.to_csv(f'{out}/brazys_A_curve.csv', index=False)
g = tab[tab.in_grid].copy()
g['sd_pairs'] = sd_pairs
g['lo_point'] = g['diff'] - 1.96 * g.se; g['hi_point'] = g['diff'] + 1.96 * g.se
g['lo_unif'] = g['diff'] - c_grid_pairs * g.sd_pairs; g['hi_unif'] = g['diff'] + c_grid_pairs * g.sd_pairs
g.to_csv(f'{out}/brazys_A_grid.csv', index=False)
pub = g[g.radius == 50].iloc[0]
sign = np.sign(pub['diff'])
summ = dict(
    n=n, clusters=int(G),
    published_radius=50, diff=float(pub['diff']), se=float(pub.se), t=float(pub.t),
    pointwise_ci=[float(pub.lo_point), float(pub.hi_point)],
    crit_pairs_grid=float(c_grid_pairs), crit_mult_grid=float(c_grid_mult), crit_mult_all100=float(c_all_mult),
    uniform_ci_published=[float(pub.lo_unif), float(pub.hi_unif)],
    share_grid_same_sign=float((np.sign(g['diff']) == sign).mean()),
    share_grid_excl_zero_pointwise=float(((g.lo_point > 0) | (g.hi_point < 0)).mean()),
    share_grid_excl_zero_uniform=float(((g.lo_unif > 0) | (g.hi_unif < 0)).mean()),
    all100_same_sign=float((np.sign(tab['diff']) == sign).mean()),
    all100_excl_zero_pointwise=float((tab.t.abs() > 1.96).mean()),
    all100_excl_zero_uniform=float((tab.t.abs() > c_all_mult).mean()),
    max_abs_t_grid=float(g.t.abs().max()), max_abs_t_all100=float(tab.t.abs().max()),
    radius_of_max_abs_t_all100=int(tab.loc[tab.t.abs().idxmax(), 'radius']),
)
json.dump(summ, open(f'{out}/brazys_A_summary.json', 'w'), indent=1)
print(json.dumps(summ, indent=1))
print(g[['radius', 'diff', 'se', 't', 'sd_pairs', 'lo_unif', 'hi_unif', 'share_active', 'share_inactive']].round(4).to_string(index=False))
