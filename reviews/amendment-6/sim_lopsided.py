"""Review of Amendment 6. Cell-level and edge-level lopsidedness (unequal completeness of tracing), on the
real couple totals and clusters. The loader is called in synthetic mode (coin), so no real split is read;
only totals, cells and clusters are used. Every split below is synthetic."""
import sys, pathlib, json
import numpy as np
STUDY = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); SEEDS = int(sys.argv[3])
sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
from c5 import measure as M
t, meta = P.couples(synthetic=lambda n, rng: rng.binomial(n, 0.5), rng=np.random.default_rng(0))
t = t[~t["shared_cell"] & ~t["autapse"]].reset_index(drop=True)
n = (t["x"] + t["y"]).values.astype(int)        # totals (the synthetic split preserves them)
mate, info, *_ = P.partners()
pre1, post1 = t["pre"].values, t["post"].values
pre2 = np.array([mate[c] for c in pre1]); post2 = np.array([mate[c] for c in post1])
cells = sorted(mate, key=int); ci = {c: k for k, c in enumerate(cells)}
a1, b1 = np.array([ci[c] for c in pre1]), np.array([ci[c] for c in post1])
a2, b2 = np.array([ci[c] for c in pre2]), np.array([ci[c] for c in post2])
cl = t["cluster"].values

def beta(mean, sd, size, rng):
    if sd == 0: return np.full(size, mean)
    v = sd ** 2; k = mean * (1 - mean) / v - 1
    return rng.beta(mean * k, (1 - mean) * k, size)

def true_split(n, d, rng):
    if d is None: return rng.binomial(n, 0.5)
    return np.clip(np.rint(rng.normal(n / 2, np.sqrt(d * n / 4))), 0, n).astype(int)

res = {}
settings = [("null_no_loss", None, 0, 0, 0), ("null_cell_sd0.10", None, 0.10, 0, 0.83), ("null_cell_sd0.20", None, 0.20, 0, 0.83),
            ("null_edge_sd0.15", None, 0, 0.15, 0.83),
            ("planted0.62_no_loss", 0.62, 0, 0, 0), ("planted0.62_uniform0.83", 0.62, 0, 0, 0.83),
            ("planted0.62_cell_sd0.10", 0.62, 0.10, 0, 0.83), ("planted0.62_cell_sd0.20", 0.62, 0.20, 0, 0.83),
            ("planted0.62_edge_sd0.15", 0.62, 0, 0.15, 0.83)]
for name, d, csd, esd, mean in settings:
    rng = np.random.default_rng(abs(hash(name)) % (2 ** 32))
    D, V = [], []
    for s in range(SEEDS):
        x0 = true_split(n, d, rng); y0 = n - x0
        if mean == 0:
            x, y = x0, y0
        else:
            rp, rq = beta(mean ** 0.5, csd, len(cells), rng), beta(mean ** 0.5, csd, len(cells), rng)  # pre and post roles
            r1, r2 = rp[a1] * rq[b1], rp[a2] * rq[b2]
            if esd:
                r1, r2 = beta(mean, esd, len(n), rng), beta(mean, esd, len(n), rng)
            x, y = rng.binomial(x0, r1), rng.binomial(y0, r2)
        g = M.group_stats(x, y, cl, np.random.default_rng([s, 3]), n_boot=1000, n_sim=1000, classes=False)
        if "dispersion" in g: D.append(g["dispersion"])
        V.append(g["verdict"])
    res[name] = {"D_mean": float(np.mean(D)), "D_sd": float(np.std(D)), "more_regular": V.count("more regular than chance") / len(V),
                 "less_regular": V.count("less regular than chance") / len(V), "seeds": SEEDS}
    print(name, res[name], flush=True)
OUT.write_text(json.dumps(res, indent=1))
