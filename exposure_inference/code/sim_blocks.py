"""Size of the uniform band when scores are summed over spatial blocks. True effect zero.

Usage: python3 sim_blocks.py <output dir> [reps]
Same synthetic design as sim_check.py (600 clusters in a 700 km square, clustered events, ten
radii). The band is computed three ways: scores by survey cluster (as in sim_check.py) and scores
summed over square blocks of 100 km (49 blocks) and 175 km (16 blocks). For each, the script
records how often the published radius rejects at 1.96 and how often any radius exceeds the band.
"""
import sys, json
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from sim_check import euclid, GRID, PUB, NC, SIDE

BLOCKS = {'cluster': None, 'block_100km': 100.0, 'block_175km': 175.0}


def one(args):
    seed, rho_y, share_y = args
    rng = np.random.default_rng(seed)
    xy = rng.uniform(0, SIDE, (NC, 2))
    D = euclid(xy, xy)
    parents = rng.uniform(-100, SIDE + 100, (20, 2))
    ev = np.concatenate([p + rng.normal(0, 30, (rng.poisson(25), 2)) for p in parents])
    X = np.column_stack([np.log1p((euclid(xy, ev) <= r).sum(1)) for r in GRID])
    if share_y > 0:
        Ly = np.linalg.cholesky(np.exp(-D / rho_y) + 1e-8 * np.eye(NC))
        y = np.sqrt(share_y) * (Ly @ rng.standard_normal(NC)) + np.sqrt(1 - share_y) * rng.standard_normal(NC)
    else:
        y = rng.standard_normal(NC)
    Xc = X - X.mean(0); yc = y - y.mean()
    b = (Xc * yc[:, None]).sum(0) / (Xc ** 2).sum(0)
    s = Xc * (yc[:, None] - Xc * b) / (Xc ** 2).sum(0)
    j = GRID.index(PUB); res = {}
    for name, side in BLOCKS.items():
        if side is None:
            infl = s
        else:
            g = np.unique((xy[:, 0] // side) * 100 + xy[:, 1] // side, return_inverse=True)[1]
            infl = np.zeros((g.max() + 1, s.shape[1])); np.add.at(infl, g, s)
        G = infl.shape[0]
        se = np.sqrt(G / (G - 1) * (infl ** 2).sum(0)); t = b / se
        m = np.abs((rng.standard_normal((999, G)) @ infl) / np.sqrt((infl ** 2).sum(0))).max(1)
        crit = np.quantile(m, 0.95)
        res[name] = (abs(t[j]) > 1.96, np.abs(t).max() > 1.96, np.abs(t).max() > crit, crit)
    return res


if __name__ == '__main__':
    out, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 400
    scen = {'independent outcome': (100.0, 0.0), 'spatial outcome, range 50 km': (50.0, 0.5),
            'spatial outcome, range 150 km': (150.0, 0.5)}
    summary = {}
    with Pool(3) as pool:
        for k, (name, (rho, share)) in enumerate(scen.items()):
            rs = pool.map(one, [(1000 * k + i, rho, share) for i in range(reps)])
            summary[name] = {b: dict(zip(('published_radius_1.96', 'any_radius_1.96', 'any_radius_band', 'mean_crit'),
                                         [float(np.mean([r[b][q] for r in rs])) for q in range(4)])) for b in BLOCKS}
            summary[name]['reps'] = reps
            print(name, json.dumps(summary[name]), flush=True)
    json.dump(summary, open(f'{out}/sim_blocks.json', 'w'), indent=1)
