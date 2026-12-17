"""Amendment 2, before the freeze: is the pooled verdict level on coin-flip scrambles of the hand totals?

Uses the hand totals only, which are discovery data. Every split is a coin flip.

  python -I code/x_level_check.py results/machine2/level_check.json
"""
import sys, json, time
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from c5 import datasets as D, measure as M
core = D.newborn_core(1)
out = {}
t0 = time.time()
for label, animals in (("U2 animals", (2, 3, 5, 8)), ("M2 animals", (2, 3, 4, 5))):
    parts = []
    for k in animals:
        t = D.left_right_table(dict(D.edges_witvliet(k)), core)
        t = t[~t["shared_cell"] & t["core"]]
        parts.append(t.assign(animal=f"dataset{k}"))
    u = pd.concat(parts, ignore_index=True)
    n = (u["x"] + u["y"]).astype(int).values
    rng = np.random.default_rng([7, len(animals), animals[-1]])
    res, ds = {"more regular than chance": 0, "less regular than chance": 0, "not told apart from chance": 0}, []
    R = 300
    for i in range(R):
        x = rng.binomial(n, 0.5)
        r = M.group_stats(x, n - x, u["cluster"].values, rng, n_boot=1000, n_sim=1000, strata=u["animal"].values)
        res[r["verdict"]] = res.get(r["verdict"], 0) + 1
        ds.append(r["dispersion"])
    out[label] = {"scrambles": R, "couples_with_two_or_more": int((n >= 2).sum()), "verdicts": res, "mean_D": float(np.mean(ds)), "sd_D": float(np.std(ds)),
                  "share_called_more_regular": res["more regular than chance"] / R, "share_called_less_regular": res["less regular than chance"] / R}
    print(label, out[label], round(time.time() - t0), "s", flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1)
