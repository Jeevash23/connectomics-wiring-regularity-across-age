"""Rule level and power when the interval also resamples RECEIVING types, and with the share kept apart for
same-side and cross-side couples. Synthetic splits only, via the loader's synthetic hook."""
import sys, pathlib, json
import numpy as np
STUDY = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); SEEDS = int(sys.argv[3])
sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
from c5 import measure as M
mate, info, *_ = P.partners()
def split(d):
    if d is None: return lambda n, rng: rng.binomial(n, 0.5)
    return lambda n, rng: np.clip(np.rint(rng.normal(n / 2, np.sqrt(d * n / 4))), 0, n).astype(int)
res = {}
for mode, d in (("coin", None), ("d06", 0.6), ("d075", 0.75)):
    v_s, v_r, v_both, v_strat = [], [], [], []
    for s in range(SEEDS):
        t, _ = P.couples(synthetic=split(d), rng=np.random.default_rng([99, s, 0 if d is None else int(d * 100)]))
        u = t[~t["shared_cell"] & ~t["autapse"]]
        x, y = u["x"].values, u["y"].values
        recv = np.array([info[c]["type"] for c in u["post"]])
        orient = np.array(["contra" if info[c]["side"] == "R" else "ipsi" for c in u["post"]])
        g1 = M.group_stats(x, y, u["cluster"].values, np.random.default_rng([s, 1]), classes=False)
        g2 = M.group_stats(x, y, recv, np.random.default_rng([s, 2]), classes=False)
        g3 = M.group_stats(x, y, u["cluster"].values, np.random.default_rng([s, 3]), classes=False, strata=orient)
        v_s.append(g1["verdict"]); v_r.append(g2["verdict"]); v_strat.append(g3["verdict"])
        v_both.append(g1["verdict"] == g2["verdict"] == "more regular than chance")
    mr = "more regular than chance"
    res[mode] = {"sender_type_clusters": v_s.count(mr) / SEEDS, "receiver_type_clusters": v_r.count(mr) / SEEDS,
                 "both_required": float(np.mean(v_both)), "share_by_orientation_sender_clusters": v_strat.count(mr) / SEEDS,
                 "n_contra": int((orient == "contra").sum()), "seeds": SEEDS}
    print(mode, res[mode], flush=True)
OUT.write_text(json.dumps(res, indent=1))
