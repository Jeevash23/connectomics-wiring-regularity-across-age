"""Development look 5 for the gene question. Development neuron types only. Exploratory.

Look 4 gave a hint. A pair is looser when the other inputs of its receiving type are looser (gap 0.22,
0.03 of shuffles as high). The sending type showed nothing. Three dull readings are checked. Fixed before
the script is run:

R1. One animal's lopsided cell. If a receiving cell is larger on one side in one animal, all its inputs
    lean the same way in that animal, and every such pair looks loose there. Then the hint is about
    single animals and not about the type. Check: the other pairs' tightness is taken from the OTHER set
    of animals ({1, 3, 5, 7} against {2, 4, 6, 8}) and the two directions are averaged.
R2. The same signed lean, measured directly. Inside one animal, do the inputs of one receiving cell lean
    to the same side? The lean of a row is (x - n p) / sqrt(w), signed so that plus means more synapses on
    the receiving cell's left member. The co-movement is the mean product of the leans of two different
    pairs with the same receiving type in the same animal. 0 means no shared lean. The same for sending
    types, with the sign set by the sending cell's side.
R3. Strength and being in the newborn. The shuffle of look 4 is repeated inside strata of the receiving
    type's cell class, newborn or not (most rows), and third of mean total.

  python -I code/g_dev_whose2.py
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g5 import model as M  # noqa: E402
from g5 import tight as T  # noqa: E402
from g_dev_whose import others  # noqa: E402

A, B = [1, 3, 5, 7], [2, 4, 6, 8]


def cross_gap(pa, pb, key):
    """Predictor from one animal set (the other pairs with the same key), target in the other set. Mean of the two directions."""
    out = []
    for src, dst in ((pa, pb), (pb, pa)):
        pred = others(src[key].values, src["Q"].values, src["W"].values)
        out.append(M.gap(pred, dst["Q"].values, dst["W"].values))
    return float(np.mean(out))


def comove(r, key, side):
    """Mean product of the signed leans of two different pairs with the same key in the same animal, with an interval over types."""
    lean = (r["x"].values - r["n"].values * r["p"].values) / np.sqrt(r["w"].values) * side
    g = r.assign(lean=lean).groupby(["animal", key, "pair"])["lean"].sum().reset_index()      # one lean per pair and animal
    num, den = {}, {}
    for (_, k), s in g.groupby(["animal", key]):
        v = s["lean"].values
        if len(v) >= 2:
            num[k] = num.get(k, 0.0) + (v.sum() ** 2 - (v ** 2).sum())
            den[k] = den.get(k, 0.0) + len(v) * (len(v) - 1)
    keys = sorted(num)
    n_, d_ = np.array([num[k] for k in keys]), np.array([den[k] for k in keys])
    rng = np.random.default_rng(5)
    boots = []
    for _ in range(2000):
        i = rng.integers(0, len(keys), len(keys))
        boots.append(n_[i].sum() / d_[i].sum())
    return {"value": float(n_.sum() / d_.sum()), "interval": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))], "types": len(keys)}


def main():
    dest = T.ROOT / "results/genes/dev_whose2.json"
    if dest.exists():
        sys.exit(f"{dest} exists")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 14])
    r, counts = T.rows("dev")
    types = T.types().set_index("type")
    # R1
    pa, pb = T.by_pair(r, A).reset_index(), T.by_pair(r, B).reset_index()
    common = sorted(set(pa["pair"]) & set(pb["pair"]))
    pa, pb = pa.set_index("pair").loc[common].reset_index(), pb.set_index("pair").loc[common].reset_index()
    seen = {"receiving": cross_gap(pa, pb, "post_type"), "sending": cross_gap(pa, pb, "pre_type")}
    cls = {t: types.loc[t, "cell_class"] for t in types.index}
    strata = np.array([cls[a] + "|" + cls[b] for a, b in zip(pa["pre_type"], pa["post_type"])])
    null = {"receiving": [], "sending": []}
    for _ in range(2000):
        perm = np.arange(len(pa))
        for c in np.unique(strata):
            m = np.nonzero(strata == c)[0]
            perm[m] = rng.permutation(m)
        a2, b2 = pa.copy(), pb.copy()
        for t_ in (a2, b2):
            t_["Q"], t_["W"] = t_["Q"].values[perm], t_["W"].values[perm]
        null["receiving"].append(cross_gap(a2, b2, "post_type"))
        null["sending"].append(cross_gap(a2, b2, "pre_type"))

    def summ(k):
        v = np.array(null[k]); v = v[np.isfinite(v)]
        return {"gap": seen[k], "shuffled": {"middle": float(np.median(v)), "range": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
                                             "share_of_shuffles_at_or_above_seen": float((1 + (v >= seen[k]).sum()) / (len(v) + 1))}}
    # R2
    side_post = np.where(np.char.endswith(r["post"].values.astype(str), "L"), 1.0, -1.0)
    side_pre = np.where(np.char.endswith(r["pre"].values.astype(str), "L"), 1.0, np.where(np.char.endswith(r["pre"].values.astype(str), "R"), -1.0, side_post))
    # R3
    p = T.by_pair(r).reset_index()
    q, w = p["Q"].values, p["W"].values
    seen3 = M.gap(others(p["post_type"].values, q, w), q, w)
    core = p["core_share"].values >= 0.5
    third = np.zeros(len(p), int)
    for c in (True, False):
        m = core == c
        third[m] = np.minimum((3 * np.argsort(np.argsort(p["mean_n"].values[m])) / max(m.sum(), 1)).astype(int), 2)
    strata3 = np.array([f"{cls[b]}|{int(c)}|{k}" for b, c, k in zip(p["post_type"], core, third)])
    null3 = []
    for _ in range(2000):
        perm = np.arange(len(p))
        for c in np.unique(strata3):
            m = np.nonzero(strata3 == c)[0]
            perm[m] = rng.permutation(m)
        null3.append(M.gap(others(p["post_type"].values, q[perm], w[perm]), q[perm], w[perm]))
    null3 = np.array(null3); null3 = null3[np.isfinite(null3)]
    out = {"label": "Development look 5. Three dull readings of the receiving-type hint. Development neuron types only. Exploratory.",
           "rows": counts, "pairs_in_both_animal_sets": len(common),
           "R1_other_pairs_taken_from_the_other_animals": {"receiving_type": summ("receiving"), "sending_type": summ("sending")},
           "R2_shared_lean_inside_one_animal": {"receiving_type": comove(r, "post_type", side_post), "sending_type": comove(r, "pre_type", side_pre)},
           "R3_shuffle_inside_strata_of_class_newborn_and_strength": {"gap": seen3, "shuffled": {"middle": float(np.median(null3)), "range": [float(np.percentile(null3, 2.5)), float(np.percentile(null3, 97.5))],
                                                                                            "share_of_shuffles_at_or_above_seen": float((1 + (null3 >= seen3).sum()) / (len(null3) + 1))},
                                                                      "strata": int(len(np.unique(strata3)))},
           "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    dest.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
