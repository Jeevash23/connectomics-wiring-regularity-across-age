"""Reviewer diagnostics on Dataset 6 only (the look animal) plus Dataset 1 contact (not a test animal).

No count statistic is computed for Datasets 2, 3, 4, 5 or 8.
Run from the study folder:  .venv/bin/python -I -B <this file>
"""
import sys, pathlib, json
sys.dont_write_bytecode = True
STUDY = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDY / "code"))
sys.argv = [sys.argv[0], "--only", "dataset6"]
import numpy as np, pandas as pd
import k_test as K
from c5 import datasets as D, worm as W

rng = np.random.default_rng(1)
core = D.newborn_core(1)
t, counts = K.load("dataset6", core, rng)

def contact(k):
    C = pd.read_csv(STUDY / f"data/raw/witvliet2021-contact/Dataset{k}_adjacency.csv", index_col=0)
    C.index = C.index.astype(str); C.columns = [str(c) for c in C.columns]
    return C

info = D._info(set(t["pre"]) | set(t["post"]) | {W.mirror(c, D._info(set(t["pre"]) | set(t["post"]))) for c in set(t["pre"]) | set(t["post"])})
C1 = contact(1)
def ar(C, i, j):
    return float(C.loc[i, j]) if i in C.index and j in C.columns else np.nan
t["b1"] = [ar(C1, p, q) for p, q in zip(t["pre"], t["post"])]
t["b2"] = [ar(C1, W.mirror(p, info), W.mirror(q, info)) for p, q in zip(t["pre"], t["post"])]
t["c_ds1"] = t["b1"] / (t["b1"] + t["b2"])

out = {}
def slope(s, cc="c", centre=False):
    x, n = s["x"].values.astype(float), s["n"].values.astype(float)
    f = x / n - x.sum() / n.sum()
    c = s[cc].values
    c0 = (n * c).sum() / n.sum() if centre else 0.5
    return float((n * (c - c0) * f).sum() / (n * (c - c0) ** 2).sum())

def iv(s):
    x, n = s["x"].values.astype(float), s["n"].values.astype(float)
    f = x / n - x.sum() / n.sum()
    z = s["c_ds1"].values - (n * s["c_ds1"].values).sum() / n.sum()
    c = s["c"].values - (n * s["c"].values).sum() / n.sum()
    return float((n * z * f).sum() / (n * z * c).sum())

def boot(fn, s, k=2000):
    cl = s["cluster"].values; names = np.unique(cl); rows = {c: np.nonzero(cl == c)[0] for c in names}
    v = []
    for _ in range(k):
        idx = np.concatenate([rows[c] for c in rng.choice(names, len(names))])
        v.append(fn(s.iloc[idx]))
    v = np.array(v); v = v[np.isfinite(v)]
    return [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]

for g, s in (("newborn", t[t["core"]]), ("other", t[~t["core"]])):
    n = s["n"].values
    homol = s["homologue_couple"].values
    ok1 = s[np.isfinite(s["c_ds1"]) & (s["b1"] > 0) & (s["b2"] > 0)]
    both = s[(s["x"] >= 1) & (s["y"] >= 1)]
    nh = s[~s["homologue_couple"]]
    out[g] = {
        "couples": int(len(s)),
        "homologue_couples": int(homol.sum()),
        "homologue_couples_with_c_exactly_half": int((np.abs(s["c"].values - 0.5) < 1e-12).sum()),
        "share_one_sided_x_or_y_zero": round(float(((s["x"] == 0) | (s["y"] == 0)).mean()), 3),
        "n_weighted_mean_c": round(float((n * s["c"]).sum() / n.sum()), 4),
        "unweighted_mean_c": round(float(s["c"].mean()), 4),
        "sd_c": round(float(s["c"].std()), 4),
        "slope_as_test_code": round(slope(s), 3),
        "slope_centred_c": round(slope(s, centre=True), 3), "slope_centred_c_interval": boot(lambda q: slope(q, centre=True), s),
        "slope_both_sides_present": round(slope(both), 3), "n_both_sides": int(len(both)), "slope_both_sides_interval": boot(slope, both),
        "slope_without_homologue_couples": round(slope(nh), 3),
        "couples_with_ds1_contact_both_sides": int(len(ok1)),
        "corr_c_ds6_vs_c_ds1": round(float(np.corrcoef(ok1["c"], ok1["c_ds1"])[0, 1]), 3),
        "corr_logratio_ds6_vs_ds1": round(float(np.corrcoef(np.log(ok1["a1"] / ok1["a2"]), np.log(ok1["b1"] / ok1["b2"]))[0, 1]), 3),
        "slope_on_ds1_contact_share_reduced_form": round(slope(ok1, "c_ds1", centre=True), 3),
        "iv_slope_ds1_contact_as_instrument": round(iv(ok1), 3), "iv_interval": boot(iv, ok1),
    }
# reciprocal couples share the same contact pair
key = {}
for p, q, g in zip(t["pre"], t["post"], t["core"]):
    key.setdefault(frozenset((p, q)), []).append(g)
out["contact_pairs_used_by_two_couples"] = int(sum(len(v) > 1 for v in key.values()))
print(json.dumps(out, indent=1))
(pathlib.Path(__file__).parent / "ds6_diagnostics.json").write_text(json.dumps(out, indent=1))
