"""Development types only. Which receiving types carry the gap, and does it survive leaving each one out?"""
import sys, pathlib, json
import numpy as np
CODE = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(CODE))
from g5 import tight as T
import w_test as Wt
r, _ = T.rows("dev")
p = T.by_pair(r).reset_index()
q, w, k = p["Q"].values, p["W"].values, p["post_type"].values
pred = Wt.others(k, q, w)
print("pairs", len(p), "total W", round(w.sum(), 1), "| top 10 pairs by W share:", [round(v, 3) for v in np.sort(w)[::-1][:10] / w.sum()])
tt = p.groupby("post_type").agg(Q=("Q", "sum"), W=("W", "sum"), pairs=("Q", "size")).reset_index()
tt["T"] = tt["Q"] / tt["W"]; tt["share_W"] = tt["W"] / tt["W"].sum()
print(tt.sort_values("W", ascending=False).head(12).round(3).to_string(index=False))
full = Wt.gap(pred, q, w)
out = []
for t in sorted(set(k)):
    m = k != t
    out.append((t, Wt.gap(Wt.others(k[m], q[m], w[m]), q[m], w[m])))
vals = np.array([v for _, v in out])
print("gap with all types", round(full, 3), "| leaving one receiving type out: min", round(vals.min(), 3), "max", round(vals.max(), 3), "median", round(float(np.median(vals)), 3))
print("types whose removal moves the gap most:", sorted(out, key=lambda z: z[1])[:4], sorted(out, key=lambda z: -z[1])[:3])
# a statistic that does not hang on a median split: weighted correlation of a pair's T with its predictor
ok = np.isfinite(pred)
def wcorr(a, b, ww):
    ma, mb = np.average(a, weights=ww), np.average(b, weights=ww)
    return float(np.average((a - ma) * (b - mb), weights=ww) / np.sqrt(np.average((a - ma) ** 2, weights=ww) * np.average((b - mb) ** 2, weights=ww)))
print("weighted correlation of pair tightness with the other pairs' tightness:", round(wcorr((q / w)[ok], pred[ok], w[ok]), 3))
