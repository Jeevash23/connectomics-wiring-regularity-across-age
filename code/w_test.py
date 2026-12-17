"""Amendment 4. Is tightness shared among the inputs of a receiving neuron type?

NOT TAKEN FORWARD (30 November 2026, DECISIONS.md item 93). No Amendment 4 was written and nothing was frozen.
On the development types the hint behind this test rests on two or three receiving types, so the author did
not ask for a test. The code is kept for the record. It cannot run the test, because the freeze record
it needs does not exist. The text below is as drafted.

The plan is AMENDMENT-4.md. No genes, no fitted model, no image volume. The rows are those of
code/g5/tight.py. Only pairs whose receiving type (or, for the sending analysis, whose sending type) is a
TEST type of study C4 enter, so every number comes from rows the development looks never used.

  python -I code/w_test.py                          the test. Runs once, needs frozen_amendment4.json, writes results/whose/test.json
  python -I code/w_test.py --dry common   --seeds 200   check of the code and of the level. Synthetic splits, one dispersion for all rows
  python -I code/w_test.py --dry strength --seeds 200   synthetic splits, dispersion falls with the couple's total
  python -I code/w_test.py --dry planted  --seeds 200   synthetic splits, every receiving type has a dispersion of its own
  python -I code/w_test.py --dev --out FILE         the same analysis on the development types (exploratory)

For a pair of types, Q and W are the sums of q and w over its rows, and its tightness is Q / W.
  predictor   the tightness of the OTHER pairs with the same receiving type (sum of their Q over sum of their W)
  gap         pairs are split into halves by the predictor (by weight W). The gap is the tightness of the
              half whose receiving type is looser elsewhere minus that of the half whose type is tighter elsewhere
  shuffle     the pairs' own (Q, W) are shuffled among pairs of the same stratum. A stratum is the cell class
              of the receiving type, by newborn or not (half or more of the pair's rows), by third of mean total
"""
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from g5 import tight as T  # noqa: E402

ROOT = T.ROOT
DRY = sys.argv[sys.argv.index("--dry") + 1] if "--dry" in sys.argv else None
SEEDS = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else 1
DEV = "--dev" in sys.argv
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
SET_A, SET_B = [1, 3, 5, 7], [2, 4, 6, 8]
ROLES = {"receiving": ("post_type", "post_group", "post"), "sending": ("pre_type", "pre_group", "pre")}


def check_freeze():
    f = ROOT / "frozen_amendment4.json"
    if not f.exists():
        sys.exit("Amendment 4 is not frozen: frozen_amendment4.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


def others(key, q, w):
    """For each pair, sum of Q over sum of W of the other pairs with the same key. NaN if there are none."""
    _, inv = np.unique(key, return_inverse=True)
    sq, sw = np.bincount(inv, q), np.bincount(inv, w)
    oq, ow = sq[inv] - q, sw[inv] - w
    return np.where(ow > 0, oq / np.where(ow > 0, ow, 1.0), np.nan)


def gap(pred, q, w):
    ok = np.isfinite(pred)
    pred, q, w = pred[ok], q[ok], w[ok]
    if len(pred) < 10:
        return float("nan")
    order = np.argsort(pred, kind="stable")
    cw = np.cumsum(w[order]) / w.sum()
    tight = np.zeros(len(pred), bool)
    tight[order[cw <= 0.5]] = True
    if w[tight].sum() == 0 or w[~tight].sum() == 0:
        return float("nan")
    return float(q[~tight].sum() / w[~tight].sum() - q[tight].sum() / w[tight].sum())


def strata_of(p, key, cls):
    core = p["core_share"].values >= 0.5
    third = np.zeros(len(p), int)
    for c in (True, False):
        m = core == c
        if m.sum():
            third[m] = np.minimum((3 * np.argsort(np.argsort(p["mean_n"].values[m], kind="stable"), kind="stable") / m.sum()).astype(int), 2)
    return np.array([f"{cls[t]}|{int(c)}|{k}" for t, c, k in zip(p[key], core, third)])


def shuffled(strata, rng):
    perm = np.arange(len(strata))
    for s in np.unique(strata):
        m = np.nonzero(strata == s)[0]
        perm[m] = rng.permutation(m)
    return perm


def tail(null, seen):
    null = np.asarray(null, float)
    null = null[np.isfinite(null)]
    return {"middle": float(np.median(null)), "range": [float(np.percentile(null, 2.5)), float(np.percentile(null, 97.5))],
            "share_of_shuffles_at_or_above_seen": float((1 + (null >= seen).sum()) / (len(null) + 1))}


def cross_gap(pa, pb, key):
    out = []
    for src, dst in ((pa, pb), (pb, pa)):
        out.append(gap(others(src[key].values, src["Q"].values, src["W"].values), dst["Q"].values, dst["W"].values))
    return float(np.mean(out))


def shared_lean(r, key, cellcol, rng, n_boot):
    """Mean product of the signed leans of two different pairs with the same key in the same animal. Plus means more
    synapses on the side of the key cell's left member."""
    name = r[cellcol].values.astype(str)
    side = np.where(np.char.endswith(name, "L"), 1.0, np.where(np.char.endswith(name, "R"), -1.0, 0.0))
    lean = (r["x"].values - r["n"].values * r["p"].values) / np.sqrt(r["w"].values) * side
    g = r.assign(lean=lean).groupby(["animal", key, "pair"])["lean"].sum().reset_index()
    num, den = {}, {}
    for (_, k), s in g.groupby(["animal", key]):
        v = s["lean"].values
        if len(v) >= 2:
            num[k] = num.get(k, 0.0) + (v.sum() ** 2 - (v ** 2).sum())
            den[k] = den.get(k, 0.0) + len(v) * (len(v) - 1)
    keys = sorted(num)
    if len(keys) < 5:
        return {"types": len(keys)}
    n_, d_ = np.array([num[k] for k in keys]), np.array([den[k] for k in keys])
    boots = [n_[i].sum() / d_[i].sum() for i in (rng.integers(0, len(keys), len(keys)) for _ in range(n_boot))]
    return {"value": float(n_.sum() / d_.sum()), "interval": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))], "types": len(keys)}


def analyse(r, role, which, rng, n_shuf, n_boot, light=False):
    """One role (receiving or sending) on the rows whose key type has split `which`."""
    key, grp, cellcol = ROLES[role]
    types = T.types().set_index("type")
    cls, split = types["cell_class"].to_dict(), types["split"].to_dict()
    s = r[[split[t] == which for t in r[key]]]
    p = T.by_pair(s).reset_index()
    q, w, k = p["Q"].values, p["W"].values, p[key].values
    pred = others(k, q, w)
    seen = gap(pred, q, w)
    strata = strata_of(p, key, cls)
    null = []
    for _ in range(n_shuf):
        perm = shuffled(strata, rng)
        null.append(gap(others(k, q[perm], w[perm]), q[perm], w[perm]))
    out = {"rows": int(len(s)), "pairs": int(len(p)), "pairs_with_another_pair_of_the_same_type": int(np.isfinite(pred).sum()),
           "types": int(len(set(k))), "tightness_of_these_rows": T.tightness(s), "strata": int(len(np.unique(strata))),
           "gap": seen, "shuffled": tail(null, seen)}
    if light:
        return out
    # interval of the gap: sibling groups of the key type are resampled, every copy of a group as a type of its own
    g = p[grp].values
    names = np.unique(g)
    rows_of = {n: np.nonzero(g == n)[0] for n in names}
    boots = []
    for _ in range(n_boot):
        idx, lab = [], []
        for c, n in enumerate(rng.choice(names, len(names))):
            idx.append(rows_of[n]); lab.append(np.char.add(k[rows_of[n]].astype(str), f"#{c}"))
        idx, lab = np.concatenate(idx), np.concatenate(lab)
        boots.append(gap(others(lab, q[idx], w[idx]), q[idx], w[idx]))
    boots = np.array(boots, float)
    boots = boots[np.isfinite(boots)]
    out["interval"] = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    # across animals: the other pairs are taken from the other set of animals
    pa, pb = T.by_pair(s, SET_A).reset_index(), T.by_pair(s, SET_B).reset_index()
    common = sorted(set(pa["pair"]) & set(pb["pair"]))
    pa, pb = pa.set_index("pair").loc[common].reset_index(), pb.set_index("pair").loc[common].reset_index()
    both = p.set_index("pair").loc[common].reset_index()
    st2 = strata_of(both, key, cls)
    seen2 = cross_gap(pa, pb, key)
    null2 = []
    for _ in range(n_shuf):
        perm = shuffled(st2, rng)
        a2, b2 = pa.copy(), pb.copy()
        for t_ in (a2, b2):
            t_["Q"], t_["W"] = t_["Q"].values[perm], t_["W"].values[perm]
        null2.append(cross_gap(a2, b2, key))
    out["across_animals"] = {"pairs_in_both_sets": len(common), "gap": seen2, "shuffled": tail(null2, seen2)}
    # second shuffle, inside cell classes of the two types only (the shuffle of the first look)
    st3 = np.array([cls[a] + "|" + cls[b] for a, b in zip(p["pre_type"], p["post_type"])])
    null3 = []
    for _ in range(n_shuf):
        perm = shuffled(st3, rng)
        null3.append(gap(others(k, q[perm], w[perm]), q[perm], w[perm]))
    out["shuffled_inside_cell_classes_only"] = tail(null3, seen)
    out["shared_lean_inside_one_animal"] = shared_lean(s, key, cellcol, rng, n_boot)
    newborn = p["core_share"].values >= 0.5
    out["newborn_pairs_only"] = {"pairs": int(newborn.sum()), "gap": gap(others(k[newborn], q[newborn], w[newborn]), q[newborn], w[newborn])}
    tt = p.assign(pred=pred).groupby(key).agg(Q=("Q", "sum"), W=("W", "sum"), pairs=("Q", "size")).reset_index()
    tt["tightness"] = tt["Q"] / tt["W"]
    out["by_type"] = [{"type": a, "cell_class": cls[a], "pairs": int(b), "tightness": float(c)} for a, b, c in zip(tt[key], tt["pairs"], tt["tightness"])]
    return out


def reading(res):
    """The rule of AMENDMENT-4.md."""
    r = res["receiving"]
    w1 = r["shuffled"]["share_of_shuffles_at_or_above_seen"] <= 0.025 and r["interval"][0] > 0
    w2 = r["across_animals"]["shuffled"]["share_of_shuffles_at_or_above_seen"] <= 0.025
    lean = r["shared_lean_inside_one_animal"]
    leans = "interval" in lean and lean["interval"][0] > 0
    if w1 and w2:
        text = "tightness is shared among the inputs of a receiving type, and this carries over between animals"
    elif w1:
        text = "tightness is shared among the inputs of a receiving type, and it is not shown to carry over between animals"
    else:
        text = "the hint is not confirmed"
    return {"W1_shared_among_inputs_of_a_receiving_type": bool(w1), "W2_carries_over_between_animals": bool(w2),
            "inputs_of_one_cell_lean_the_same_way_inside_an_animal": bool(leans), "reading": text}


def draw(mode, rng):
    """A function that replaces the real splits of one animal's table by synthetic ones."""
    ztype = {}

    def f(t):
        n = t["n"].values.astype(float)
        if mode == "common":
            d = np.full(len(n), 0.5)
        elif mode == "strength":
            d = np.clip(0.95 - 0.15 * np.log2(n), 0.25, 1.0)
        elif mode == "planted":
            for a in t["post_type"]:
                if a not in ztype:
                    ztype[a] = rng.normal()
            d = np.clip(0.5 * np.exp(0.4 * np.array([ztype[a] for a in t["post_type"]])), 0.1, 1.5)
        else:
            raise ValueError(mode)
        x = np.rint(n * 0.5 + np.sqrt(d * n * 0.25) * rng.normal(size=len(n)))
        return np.clip(x, 0, n)
    return f


def main():
    t0 = time.time()
    if DRY:
        dest = ROOT / f"results/whose/dry_run_{DRY}.json"
        if dest.exists():
            sys.exit(f"{dest} exists")
        gaps, ps, passes, sgaps, sps = [], [], 0, [], []
        for seed in range(SEEDS):
            rng = np.random.default_rng([2026, 11, 30, seed])
            r, _ = T.rows("synthetic", draw(DRY, rng))
            a = analyse(r, "receiving", "test", rng, 400, 0, light=True)
            gaps.append(a["gap"]); ps.append(a["shuffled"]["share_of_shuffles_at_or_above_seen"])
            passes += ps[-1] <= 0.025
            b = analyse(r, "sending", "test", rng, 400, 0, light=True)
            sgaps.append(b["gap"]); sps.append(b["shuffled"]["share_of_shuffles_at_or_above_seen"])
        out = {"label": f"Check of the code. Synthetic splits, mode {DRY}. No real split is used.", "seeds": SEEDS,
               "receiving": {"mean_gap": float(np.mean(gaps)), "sd_of_gap": float(np.std(gaps)), "share_of_seeds_with_shuffle_share_at_most_0.025": float(passes / SEEDS),
                             "rows": a["rows"], "pairs": a["pairs"], "types": a["types"], "strata": a["strata"]},
               "sending": {"mean_gap": float(np.mean(sgaps)), "sd_of_gap": float(np.std(sgaps)), "share_of_seeds_with_shuffle_share_at_most_0.025": float(np.mean(np.array(sps) <= 0.025)),
                           "rows": b["rows"], "pairs": b["pairs"], "types": b["types"]},
               "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
        dest.write_text(json.dumps(out, indent=1))
        print(json.dumps(out, indent=1))
        return
    if DEV:
        if not OUT:
            sys.exit("--dev needs --out")
        rng = np.random.default_rng([2026, 11, 30, 1000])
        r, counts = T.rows("dev")
        out = {"label": "The analysis of Amendment 4 on the development types. Exploratory.", "rows": counts,
               "receiving": analyse(r, "receiving", "dev", rng, 5000, 2000), "sending": analyse(r, "sending", "dev", rng, 5000, 2000)}
        out["reading_if_this_were_the_test"] = reading(out)
        out["seconds"] = round(time.time() - t0, 1)
        pathlib.Path(OUT).write_text(json.dumps(out, indent=1))
        print("wrote", OUT)
        return
    check_freeze()
    dest = ROOT / "results/whose/test.json"
    if dest.exists():
        sys.exit(f"{dest} exists. It is not written again")
    rng = np.random.default_rng([2026, 11, 30, 2000])
    r, counts = T.rows("test")
    out = {"label": "Amendment 4. Is tightness shared among the inputs of a receiving neuron type?", "rows": counts,
           "receiving": analyse(r, "receiving", "test", rng, 5000, 2000), "sending": analyse(r, "sending", "test", rng, 5000, 2000)}
    out["reading"] = reading(out)
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest, "|", out["seconds"], "s")


if __name__ == "__main__":
    main()
