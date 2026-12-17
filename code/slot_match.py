"""Slots look, step 2. Do the left and right synapses of one connection sit at corresponding places? (EXPLORATORY)

Label. Exploratory, 30 November 2026. Dataset 6 only. Written before it was run. The map and the
tolerance are read from results/exploratory/slots/register/registration.json, fixed there by a rule
stated before any matching (code/slot_register.py header). They are not tuned here.

The idea ("slots"). A connection has a fixed set of places along the sending cell's process, the same
on the left and on the right, each filled independently with chance q on each side. Prediction:
after mirroring, left and right synapses of the same connection sit at corresponding places much more
often than chance, and the share that do is near q = 1 - D.

Sites. Hand marks of the public hand-mark volume joined by vast_id to the authors' records
(Dataset6_synapses.json). A site is one mark. Its partners are the authors' list, distinct names,
the presynaptic name removed. A connection side (pre -> post) holds the sites listing that post.
Couples. worm.left_right_couples on these site counts, newborn flag from newborn_core(1), couples that
share no cell, total n of at least 2. The first copy has the left presynaptic cell.

Mirror map, with leave-out. For each couple the map is refitted without the couple's four cells
(every named pair among them is dropped from the landmarks, the ICP and the field). Maps: A0, A1 and
B_h of slot_register.py. Primary map: the one chosen by the register rule. Variant: the same map
followed by snapping each mirrored left site, and each right site, to the nearest coarse bin of the
right sending cell (98 nm bins). Snapping uses the shape of that cell only, never its synapses.

Matching. For couples with x >= 1 and y >= 1: one-to-one matching of mirrored left sites with right
sites of the same connection that maximises the number of pairs within the tolerance tau, then the
summed distance (assignment on distances, pairs beyond tau forbidden). Matched share = matched pairs
over the mean of the two counts (also over the smaller and over the larger count).
Tolerance: tau from the register rule, sensitivity at tau / 2 and 2 tau.

Nulls (200 draws per couple each).
  (i)   the right sites are replaced by the same number drawn without replacement from the OTHER sites
        of the same right sending cell (sites not listing the mirrored post). Couples whose right cell
        has too few other sites are left out of this null and counted.
  (ii)  the left sites are all shifted by one random vector of length uniform in [2 tau, 4 tau], each
        shifted point is put back onto the left sending cell (nearest coarse bin, plus that site's own
        offset from its nearest bin), and the draw is kept if the median displacement after this is at
        least 2 tau (up to 100 tries), then mirrored as the real sites are.
  (iii) added here, not in the brief. The right sites are replaced by the same number of points drawn
        at random from the right sending cell's own coarse bins within the region of the real right
        sites (within their largest distance from their centroid plus tau), each with the offset of a
        random real right site from its nearest bin. This keeps the region where the connection lives
        and removes the exact places. It is the sharpest test of fixed places.
Statistics, by group (newborn's connections, others), in bands of total 2-4, 5-8, 9 and up, and over all:
  K  = sum of matched pairs, Mmean, Mmin, Mmax = sums of mean, smaller and larger counts,
  real share K / Mmean (also K / Mmin, K / Mmax), null shares C / Mmean for each null (C = sum over
  couples of the mean matched pairs over draws), excess = (K - C) / Mmean, with 2,000 resamples of
  presynaptic classes.
The formula. With places filled independently at q, matched pairs given the counts are on average
2 q x y / (x + y) when every true pair is found. With a failure rate f (the share of held-out landmark
errors above the tolerance, from registration.json) and chance matches C,
  q_cond  = (K - C) / ((1 - f) (Scond - C)),   Scond = sum 2 x y / (x + y)
  q_share = (m - c) / ((1 - f) (1 - c)),        m = K / Mmean, c = C / Mmean
are reported with each null as the chance term and also with f = 0. The primary chance term is the
null with the largest chance share (the most conservative). 1 - q is compared with D (measure.py) of
(a) all couples of the group and band with n >= 2 (the study's definition, counts from these sites and
also from datasets.edges_witvliet(6)), and (b) the matched couples only. Intervals by resampling classes.
Also reported: the share of couples with every site matched (saturation), since with a tolerance much
larger than the spacing of a connection's sites, matching only measures how balanced the counts are.

Output: results/exploratory/slots/match/match.json (refuses to overwrite).
"""
import json
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import slot_common as S  # noqa: E402
from c5 import datasets as D  # noqa: E402
from c5 import measure as M  # noqa: E402
from c5 import worm as W  # noqa: E402

BANDS = [(2, 4), (5, 8), (9, 10 ** 9)]
N_NULL, N_BOOT = 200, 2000
H_OF = {"B_1000": 1000.0, "B_2000": 2000.0, "B_4000": 4000.0}


def band_of(n):
    for lo, hi in BANDS:
        if lo <= n <= hi:
            return f"{lo}-{hi}" if hi < 10 ** 9 else f"{lo}-up"
    return None


def n_matched(A, B, tau):
    if len(A) == 0 or len(B) == 0:
        return 0
    d = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)
    cost = np.where(d <= tau, d, 1e9)
    r, c = linear_sum_assignment(cost)
    return int((d[r, c] <= tau).sum())


def main():
    out = S.out_dir("match")
    t0 = time.time()
    reg = json.loads((S.ROOT / "results/exploratory/slots/register/registration.json").read_text())
    chosen, tau0 = reg["chosen"]["map"], reg["chosen"]["tau_nm"]
    taus = [tau0 / 2, tau0, 2 * tau0]
    fail = {float(k): v for k, v in reg["chosen"]["failure_rate"].items()}
    rng = np.random.default_rng(20261130)

    cells = S.Cells()
    prs = S.pairs(cells)
    pair_of = {}
    for k, (a, b) in enumerate(prs):
        pair_of[a] = k; pair_of[b] = k
    L, R, P = S.slab_landmarks(cells, prs)
    used = sorted(set(P.tolist()))

    st = S.sites()
    side = defaultdict(list)
    by_pre = defaultdict(list)
    for s in st:
        by_pre[s["pre"]].append(s)
        for q in s["posts"]:
            side[(s["pre"], q)].append(s)
    edges = {k: len(v) for k, v in side.items()}
    core = D.newborn_core(1)
    t = D.left_right_table(edges, core)
    t = t[~t["shared_cell"]].copy()
    t["n"] = t["x"] + t["y"]
    t = t[t["n"] >= 2]
    info = D._info({c for k in edges for c in k})
    study = D.edges_witvliet(6)

    couples = []
    for pre, post, x, y, cls, g in zip(t["pre"], t["post"], t["x"], t["y"], t["cluster"], t["core"]):
        mp, mq = W.mirror(pre, info), W.mirror(post, info)
        assert pre.endswith("L") and mp.endswith("R")
        couples.append({"pre": pre, "post": post, "mpre": mp, "mpost": mq, "x": int(x), "y": int(y), "cls": cls, "core": bool(g),
                        "x_study": int(study.get((pre, post), 0)), "y_study": int(study.get((mp, mq), 0))})

    # ---- maps with leave-out, grouped by the set of left-out pairs
    def leave_set(c):
        return tuple(sorted({pair_of[n] for n in (c["pre"], c["post"], c["mpre"], c["mpost"]) if n in pair_of}))

    groups = defaultdict(list)
    for i, c in enumerate(couples):
        if c["x"] >= 1 and c["y"] >= 1:
            groups[leave_set(c)].append(i)
    maps_for = {}
    for ls, idx in groups.items():
        keep = [q for q in used if q not in ls]
        sel = ~np.isin(P, list(ls))
        a0 = S.fit_affine(L[sel], R[sel])
        a1 = S.icp(cells, prs, a0, keep) if chosen != "A0" else None
        F = None
        if chosen.startswith("B_"):
            fp, fv, fk = S.field_points(cells, prs, a1, keep)
            F = S.Field(fp, fv, fk, H_OF[chosen])
        maps_for[ls] = (a0, a1, F)

    def mapper(ls):
        a0, a1, F = maps_for[ls]
        if chosen == "A0":
            return lambda Q: S.apply_affine(a0, Q)
        if chosen == "A1":
            return lambda Q: S.apply_affine(a1, Q)
        return lambda Q: F(S.apply_affine(a1, Q))

    def snap(name, Q):
        d, j = cells.tree(name).query(Q)
        return cells.cloud[name][j]

    rows = []
    for i, c in enumerate(couples):
        if not (c["x"] >= 1 and c["y"] >= 1):
            continue
        f = mapper(leave_set(c))
        Lp = np.array([s["p"] for s in side[(c["pre"], c["post"])]])
        Rp = np.array([s["p"] for s in side[(c["mpre"], c["mpost"])]])
        ML = f(Lp)
        variants = {"map": (ML, Rp), "map_snap": (snap(c["mpre"], ML), snap(c["mpre"], Rp))}
        row = {"i": i, "x": c["x"], "y": c["y"], "cls": c["cls"], "core": c["core"], "band": band_of(c["x"] + c["y"]),
               "centroid_offset_nm": float(np.linalg.norm(ML.mean(0) - Rp.mean(0))), "real": {}, "null_i": {}, "null_ii": {}, "null_iii": {}}
        # null (i) pool
        other = [s["p"] for s in by_pre[c["mpre"]] if c["mpost"] not in s["posts"]]
        other = np.array(other)
        # offsets of real right sites from their nearest bin (for null iii) and left sites (for null ii)
        Roff = Rp - snap(c["mpre"], Rp)
        Loff = Lp - snap(c["pre"], Lp)
        cen = Rp.mean(0)
        rad = np.linalg.norm(Rp - cen, axis=1).max()
        cl_r = cells.cloud[c["mpre"]]
        for tau in taus:
            key = str(tau)
            for vn, (A_, B_) in variants.items():
                row["real"][f"{vn}|{key}"] = n_matched(A_, B_, tau)
            # null (i)
            if len(other) >= c["y"]:
                vals = {vn: [] for vn in variants}
                for _ in range(N_NULL):
                    Q = other[rng.choice(len(other), c["y"], replace=False)]
                    vals["map"].append(n_matched(ML, Q, tau))
                    vals["map_snap"].append(n_matched(variants["map_snap"][0], snap(c["mpre"], Q), tau))
                for vn in variants:
                    row["null_i"][f"{vn}|{key}"] = float(np.mean(vals[vn]))
            # null (ii)
            vals = {vn: [] for vn in variants}
            for _ in range(N_NULL):
                for _try in range(100):
                    v = rng.normal(size=3)
                    v *= rng.uniform(2 * tau, 4 * tau) / np.linalg.norm(v)
                    Ls = snap(c["pre"], Lp + v) + Loff
                    if np.median(np.linalg.norm(Ls - Lp, axis=1)) >= 2 * tau:
                        break
                MLs = f(Ls)
                vals["map"].append(n_matched(MLs, Rp, tau))
                vals["map_snap"].append(n_matched(snap(c["mpre"], MLs), variants["map_snap"][1], tau))
            for vn in variants:
                row["null_ii"][f"{vn}|{key}"] = float(np.mean(vals[vn]))
            # null (iii)
            region = cl_r[np.linalg.norm(cl_r - cen, axis=1) <= rad + tau]
            if len(region) >= c["y"]:
                vals = {vn: [] for vn in variants}
                for _ in range(N_NULL):
                    Q = region[rng.choice(len(region), c["y"], replace=False)] + Roff[rng.integers(0, len(Roff), c["y"])]
                    vals["map"].append(n_matched(ML, Q, tau))
                    vals["map_snap"].append(n_matched(variants["map_snap"][0], snap(c["mpre"], Q), tau))
                for vn in variants:
                    row["null_iii"][f"{vn}|{key}"] = float(np.mean(vals[vn]))
        rows.append(row)

    # ---- summaries
    allc = couples

    def disp(sel_c, which):
        if not sel_c:
            return None
        x = np.array([c["x"] if which == "sites" else c["x_study"] for c in sel_c], float)
        y = np.array([c["y"] if which == "sites" else c["y_study"] for c in sel_c], float)
        n = x + y
        k = n >= 2
        x, n = x[k], n[k]
        if len(x) < 5:
            return None
        cls = np.array([c["cls"] for c in sel_c])[k]
        p = M.share(x, n)
        num, den = (x - n * p) ** 2, n * p * (1 - p)
        return {"D": float(num.sum() / den.sum()), "interval": boot(num, den, cls), "n_couples": int(len(x))}

    def boot(num, den, cls):
        ids, inv = np.unique(cls, return_inverse=True)
        a, b = np.bincount(inv, num, len(ids)), np.bincount(inv, den, len(ids))
        pick = rng.integers(0, len(ids), size=(N_BOOT, len(ids)))
        with np.errstate(invalid="ignore", divide="ignore"):
            r = a[pick].sum(1) / b[pick].sum(1)
        return [float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5))]

    def summarise(rs, cs):
        if len(rs) < 3:
            return {"n_couples": len(rs)}
        x = np.array([r["x"] for r in rs], float); y = np.array([r["y"] for r in rs], float)
        cls = np.array([r["cls"] for r in rs])
        mmean, mmin, mmax = (x + y) / 2, np.minimum(x, y), np.maximum(x, y)
        scond = 2 * x * y / (x + y)
        res = {"n_couples": len(rs), "Mmean": float(mmean.sum()), "Scond": float(scond.sum()),
               "D_all_couples_sites": disp(cs, "sites"), "D_all_couples_study_counts": disp(cs, "study"),
               "D_matched_couples_sites": disp([allc[r["i"]] for r in rs], "sites"),
               "median_centroid_offset_nm": float(np.median([r["centroid_offset_nm"] for r in rs])), "by_variant": {}}
        for vk in rs[0]["real"]:
            vn, tk = vk.split("|")
            tau = float(tk)
            f = fail.get(tau, float("nan"))
            k = np.array([r["real"][vk] for r in rs], float)
            e = {"tau_nm": tau, "failure_rate_f": f, "K": float(k.sum()),
                 "share_over_mean": float(k.sum() / mmean.sum()), "share_over_min": float(k.sum() / mmin.sum()),
                 "share_over_max": float(k.sum() / mmax.sum()), "share_interval": boot(k, mmean, cls),
                 "saturated_couples_share": float((k == mmin).mean()), "nulls": {}}
            best = None
            for nn_ in ("null_i", "null_ii", "null_iii"):
                ok = np.array([vk in r[nn_] for r in rs])
                if ok.sum() < 3:
                    continue
                kk, mm, cc_ = k[ok], mmean[ok], cls[ok]
                cnull = np.array([r[nn_][vk] for r, o in zip(rs, ok) if o])
                sc = scond[ok]
                m, c = kk.sum() / mm.sum(), cnull.sum() / mm.sum()
                d = {"couples_used": int(ok.sum()), "real_share_same_couples": float(m), "null_share": float(c),
                     "excess": float(m - c), "excess_interval": boot(kk - cnull, mm, cc_),
                     "ratio_real_to_null": float(kk.sum() / cnull.sum()) if cnull.sum() > 0 else None,
                     "q_cond": float((kk.sum() - cnull.sum()) / ((1 - f) * (sc.sum() - cnull.sum()))),
                     "q_cond_f0": float((kk.sum() - cnull.sum()) / (sc.sum() - cnull.sum())),
                     "q_share": float((m - c) / ((1 - f) * (1 - c))), "q_share_f0": float((m - c) / (1 - c)),
                     "q_cond_interval_f0": boot(kk - cnull, sc - cnull, cc_)}
                e["nulls"][nn_] = d
                if best is None or c > e["nulls"][best]["null_share"]:
                    best = nn_
            e["primary_chance_null"] = best
            res["by_variant"][vk] = e
        return res

    summary = {}
    for gname, g in (("newborn", True), ("other", False), ("all", None)):
        rg = [r for r in rows if g is None or r["core"] == g]
        cg = [c for c in couples if g is None or c["core"] == g]
        summary[gname] = {"all_totals": summarise(rg, cg)}
        for lo, hi in BANDS:
            bn = band_of(lo)
            summary[gname][bn] = summarise([r for r in rg if r["band"] == bn], [c for c in cg if lo <= c["x"] + c["y"] <= hi])
    res = {"label": "EXPLORATORY. Dataset 6 only. Map and tolerance fixed by the register rule before matching.",
           "map": chosen, "tau_nm": tau0, "taus": taus, "failure_rates": fail,
           "couples_n_ge_2": len(couples), "couples_both_sides": len(rows),
           "leave_out_sets": len(groups), "summary": summary, "rows": rows, "seconds": round(time.time() - t0, 1)}
    (out / "match.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1)[:20000])


if __name__ == "__main__":
    main()
