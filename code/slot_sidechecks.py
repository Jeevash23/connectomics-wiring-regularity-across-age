"""Slots look, step 3. Two side checks that need no mirror map (EXPLORATORY, Dataset 6 only).

Label. Exploratory, 30 November 2026. Dataset 6 only. Written before it was run.

(a) Is the dispersion D flat across strength in this animal?
  Counts. The study's counts for Dataset 6 (datasets.edges_witvliet(6)), couples that share no cell
  with a total n of at least 2, split by the newborn's connections (newborn_core(1)) and the others.
  Statistic. D of code/c5/measure.py in bands of total 2-4, 5-8, 9 and up, and in the study's finer
  classes. Intervals from 2,000 resamples of presynaptic cell classes.
  Models, each with at most one parameter fitted to all couples of the group (with p the group's share):
    binomial          E (x - np)^2 = n p (1 - p)              D = 1 in every band
    slots             E (x - np)^2 = (1 - q) n p (1 - p)      D flat, equal to the group's D
    set number +-1    E (x - np)^2 = a (a constant). Fitted a, and also the fixed version where
                      each side is a set number plus -1, 0 or +1 with equal chance (a = 1/3 at p = 1/2)
    fixed percentage  E (x - np)^2 = g n^2 (sd proportional to the count)
  For each model the predicted D per band is sum of E over sum of n p (1 - p) in the band.
  Also the slope beta of log D on log mean total over the finer classes (0 for slots, -1 for a set
  number, +1 for a fixed percentage), weighted by couples, with its resampling interval.

(b) Spacing. Along a sending cell, are the sites of one connection spread out or bunched?
  Sites. Hand marks joined to the authors' records by vast_id, distinct partners per record.
  For every connection side (pre -> post) in a couple that shares no cell with at least 2 sites on that
  side: the nearest-neighbour distance (3D, nm) of each site to the other sites of the same side.
  Null. The same number of sites drawn at random (without replacement) from all sites of the same
  sending cell, 200 draws.
  Statistic. Ratio of the observed mean nearest-neighbour distance to the null mean, pooled as a ratio
  of sums over sides, with an interval from resampling presynaptic classes. Below 1 is bunched, above 1
  spread out. Also the share of observed and null nearest-neighbour distances below 250, 500 and
  1000 nm. Split by group.

Output: results/exploratory/slots/sidechecks/sidechecks.json (refuses to overwrite).
"""
import json
import pathlib
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import slot_common as S  # noqa: E402
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402
from c5 import worm as W  # noqa: E402

BANDS = [(2, 4), (5, 8), (9, 10 ** 9)]
N_BOOT, N_NULL = 2000, 200


def band_name(lo, hi):
    return f"{lo}-{hi}" if hi < 10 ** 9 else f"{lo}-up"


def boot_ratio(num, den, cls, rng, n_boot=N_BOOT):
    ids, inv = np.unique(cls, return_inverse=True)
    a, b = np.bincount(inv, num, len(ids)), np.bincount(inv, den, len(ids))
    pick = rng.integers(0, len(ids), size=(n_boot, len(ids)))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = a[pick].sum(1) / b[pick].sum(1)
    return [float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5))]


def check_a(rng):
    core = D.newborn_core(1)
    t = D.left_right_table(dict(D.edges_witvliet(6)), core)
    t = t[~t["shared_cell"]]
    t = t[(t["x"] + t["y"]) >= 2]
    res = {}
    for gname, g in (("newborn", True), ("other", False)):
        u = t[t["core"] == g]
        x, n = u["x"].values.astype(float), (u["x"] + u["y"]).values.astype(float)
        cls = u["cluster"].values
        p = M.share(x, n)
        r2 = (x - n * p) ** 2
        v = n * p * (1 - p)
        a_fit = r2.mean()
        g_fit = r2.sum() / (n ** 2).sum()
        D_all = r2.sum() / v.sum()
        out = {"n_couples": int(len(x)), "share": p, "D": float(D_all), "D_interval": boot_ratio(r2, v, cls, rng),
               "fitted": {"set_number_a": float(a_fit), "fixed_percentage_g": float(g_fit), "slots_one_minus_q": float(D_all)}, "bands": {}}
        for lo, hi in BANDS:
            s = (n >= lo) & (n <= hi)
            if s.sum() == 0:
                continue
            vs = v[s].sum()
            out["bands"][band_name(lo, hi)] = {
                "n_couples": int(s.sum()), "mean_total": float(n[s].mean()), "D": float(r2[s].sum() / vs),
                "D_interval": boot_ratio(r2[s], v[s], cls[s], rng),
                "predicted": {"binomial": 1.0, "slots": float(D_all), "set_number_fitted": float(a_fit * s.sum() / vs),
                              "set_number_plus_minus_one": float((1 / 3) * s.sum() / vs),
                              "fixed_percentage": float(g_fit * (n[s] ** 2).sum() / vs)}}
        # slope over the finer classes
        sc = M.size_class(n)
        ks = [k for k in range(len(M.CLASSES)) if (sc == k).sum() >= 5]
        out["finer_classes"] = {M.class_name(*M.CLASSES[k]): {"n_couples": int((sc == k).sum()), "mean_total": float(n[sc == k].mean()),
                                                              "D": float(r2[sc == k].sum() / v[sc == k].sum())} for k in ks}

        def slope(idx):
            xs, ys, ws = [], [], []
            for k in ks:
                s = sc[idx] == k
                if s.sum() < 3 or v[idx][s].sum() == 0 or r2[idx][s].sum() == 0:
                    continue
                xs.append(np.log(n[idx][s].mean())); ys.append(np.log(r2[idx][s].sum() / v[idx][s].sum())); ws.append(s.sum())
            if len(xs) < 3:
                return np.nan
            return float(np.polyfit(xs, ys, 1, w=np.sqrt(ws))[0])

        out["slope_logD_on_log_total"] = slope(np.arange(len(n)))
        ids, inv = np.unique(cls, return_inverse=True)
        members = [np.nonzero(inv == i)[0] for i in range(len(ids))]
        bs = []
        for _ in range(N_BOOT):
            pick = rng.integers(0, len(ids), len(ids))
            bs.append(slope(np.concatenate([members[i] for i in pick])))
        bs = np.array(bs)
        out["slope_interval"] = [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))]
        res[gname] = out
    return res


def check_b(rng):
    st = S.sites()
    by_pre = defaultdict(list)
    side = defaultdict(list)
    for s in st:
        by_pre[s["pre"]].append(s["p"])
        for q in s["posts"]:
            side[(s["pre"], q)].append(s["p"])
    by_pre = {k: np.array(v) for k, v in by_pre.items()}
    edges = {k: len(v) for k, v in side.items()}
    core = D.newborn_core(1)
    t = D.left_right_table(edges, core)
    t = t[~t["shared_cell"]]
    info = D._info({c for k in edges for c in k})
    res = {}
    for gname, g in (("newborn", True), ("other", False)):
        u = t[t["core"] == g]
        obs, nul, cls, o_all, n_all = [], [], [], [], []
        for pre, post, c in zip(u["pre"], u["post"], u["cluster"]):
            for a, b in ((pre, post), (W.mirror(pre, info), W.mirror(post, info))):
                P = np.array(side.get((a, b), []))
                if len(P) < 2:
                    continue
                pool = by_pre[a]
                nn = nn_dist(P)
                sims = []
                for _ in range(N_NULL):
                    Q = pool[rng.choice(len(pool), len(P), replace=False)]
                    sims.append(nn_dist(Q))
                sims = np.array(sims)
                obs.append(nn.mean()); nul.append(sims.mean()); cls.append(c)
                o_all += nn.tolist(); n_all += sims.ravel().tolist()
        obs, nul, cls = np.array(obs), np.array(nul), np.array(cls)
        o_all, n_all = np.array(o_all), np.array(n_all)
        res[gname] = {"sides": int(len(obs)), "observed_mean_nn_nm": float(obs.mean()), "null_mean_nn_nm": float(nul.mean()),
                      "ratio": float(obs.sum() / nul.sum()), "ratio_interval": boot_ratio(obs, nul, cls, rng),
                      "observed_median_nn_nm": float(np.median(o_all)), "null_median_nn_nm": float(np.median(n_all)),
                      "share_below": {str(d): {"observed": float((o_all < d).mean()), "null": float((n_all < d).mean())} for d in (250, 500, 1000)}}
    return res


def nn_dist(P):
    d = np.linalg.norm(P[:, None, :] - P[None, :, :], axis=2)
    np.fill_diagonal(d, np.inf)
    return d.min(1)


def main():
    out = S.out_dir("sidechecks")
    rng = np.random.default_rng(20261130)
    res = {"label": "EXPLORATORY. Dataset 6 only. No mirror map used.", "a_flatness": check_a(rng), "b_spacing": check_b(rng)}
    (out / "sidechecks.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
