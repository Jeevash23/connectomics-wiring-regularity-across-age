"""Which hand marks does the detector find, and does that choice keep the regularity of the hand counts?

The hand marks are those of the control: marks of at least the floor size that lie in a named neuron,
with partners given by the machine's partner rule. A mark is "found" when any machine synapse (at the
chosen threshold and minimum size) touches it. The counts of found marks are compared with what a
blind choice of the same marks would give, under four models of a blind detector:

  uniform           every mark is found with the same chance
  by region         the chance is the share found among marks of other cell classes in the same 16
                    sections and the same quarter of the image (uneven image quality)
  by size           the chance is the share found among marks of the same fifth of sizes
  by region and size  both
"""
from collections import Counter

import numpy as np

from c5 import datasets as D
from c5 import measure as M
from c5 import worm as W
from . import vol as V


def marks_of(an, cal):
    a = an.a
    thr, size = cal["detector_settings_chosen"]["threshold"], cal["detector_settings_chosen"]["minimum_size"]
    k, f = cal["partner_rule_chosen"]["k"], cal["partner_rule_chosen"]["f"]
    names = {int(s): n for s, n in cal["names"].items()}
    neurons = set(D._info(set(names.values())).keys())
    hx, hy, hz, hv, hseg = an.sparse_voxels("lab", lambda q: q > 0)
    look = V.HandLookup(hx, hy, hz, hv, a["bin"])
    px, py, pz, pv, pseg = an.sparse_voxels("prob", lambda q: q >= int(round(thr * 255)))
    order, starts, ends = V.group_slices(an.components(px, py, pz))
    found = set()
    for s, e in zip(starts, ends):
        if e - s >= size:
            sel = order[s:e]
            found |= look.touched(px[sel], py[sel], pz[sel])
    oh, sh_, eh = V.group_slices(hv)
    groups = [oh[s:e] for s, e in zip(sh_, eh) if e - s >= a["floor"]]
    groups.sort(key=lambda m: int(hz[m].min()))
    marks = []
    for m in groups:
        pre = V.mode_nonzero(hseg[m])
        if pre not in names or names[pre] not in neurons:
            continue
        sh = an.shell_shares(hx[m], hy[m], hz[m], pre, k)
        posts = {names[s] for s, v in sh.items() if v >= f and s in names and names[s] in neurons}
        posts.discard(names[pre])
        vid = int(hv[m[0]])
        marks.append({"id": vid, "pre": names[pre], "posts": sorted(posts), "n": int(len(m)), "cx": float(hx[m].mean()),
                      "cy": float(hy[m].mean()), "cz": float(hz[m].mean()), "found": vid in found})
    return marks


class Couples:
    """The newborn's couples that share no cell, with every (mark, partner) entry mapped to its couple and side."""

    def __init__(self, marks, core):
        edges = Counter((m["pre"], q) for m in marks for q in m["posts"])
        t = D.left_right_table(dict(edges), core)
        info = D._info({c for kk in edges for c in kk})
        self.keep = (~t["shared_cell"] & t["core"]).values
        idx = {}
        for i, (p_, q_) in enumerate(zip(t["pre"], t["post"])):
            idx[(p_, q_)] = (i, 0)
            idx[(W.mirror(p_, info), W.mirror(q_, info))] = (i, 1)
        em, er, es = [], [], []
        for j, m in enumerate(marks):
            for q in m["posts"]:
                hit = idx.get((m["pre"], q))
                if hit is not None:
                    em.append(j); er.append(hit[0]); es.append(hit[1])
        self.em, self.er, self.es, self.n = np.array(em), np.array(er), np.array(es), len(t)
        x = np.bincount(self.er[self.es == 0], minlength=self.n)
        y = np.bincount(self.er[self.es == 1], minlength=self.n)
        assert (x == t["x"].values).all() and (y == t["y"].values).all()
        # A cell whose marks have no partner at all is in no connection, so it is looked up on its own
        # (correction of 29 November, 20:55, AMENDMENT-2-NOTE-1.md). `info` above is left as it was.
        cells = D._info({m["pre"] for m in marks})
        self.cls = {m["pre"]: cells[m["pre"]]["class"] for m in marks}

    def counts(self, mask):
        sel = mask[self.em]
        x = np.bincount(self.er[sel & (self.es == 0)], minlength=self.n)[self.keep].astype(float)
        y = np.bincount(self.er[sel & (self.es == 1)], minlength=self.n)[self.keep].astype(float)
        n = x + y
        s = n >= 2
        return x[s], n[s]

    def parts(self, mask):
        x, n = self.counts(mask)
        if len(x) < 20:
            return None
        p = M.share(x, n)
        return float(((x - n * p) ** 2).sum()), float((n * p * (1 - p)).sum()), int(len(x))


def chances(marks, cls, z_block=16):
    """The chance of being found for every mark under the four models of a blind detector."""
    f = np.array([m["found"] for m in marks], bool)
    n = np.array([m["n"] for m in marks])
    cx, cy, cz = (np.array([m[q] for m in marks]) for q in ("cx", "cy", "cz"))
    c = np.array([cls[m["pre"]] for m in marks])
    overall = f.mean()
    blk = (cz // z_block).astype(int)
    reg = blk * 4 + (cx >= np.median(cx)) * 2 + (cy >= np.median(cy))
    by_region = np.empty(len(marks))
    for i in range(len(marks)):
        other = (reg == reg[i]) & (c != c[i])
        if other.sum() < 5:
            other = (blk == blk[i]) & (c != c[i])
        by_region[i] = f[other].mean() if other.sum() >= 5 else overall
    fifth = np.minimum((5 * np.argsort(np.argsort(n)) / len(n)).astype(int), 4)
    size_rate = np.array([f[fifth == q].mean() for q in range(5)])
    by_size = size_rate[fifth]
    both = np.clip(by_region * by_size / max(overall, 1e-9), 0.02, 0.98)
    spread = [float(np.percentile(by_region, q)) for q in (10, 50, 90)]
    return {"uniform": np.full(len(marks), overall), "by region": by_region, "by size": by_size, "by region and size": both}, \
        {"share_found": float(overall), "found_by_fifth_of_size": [float(v) for v in size_rate], "regional_chance_10_50_90": spread}


def analyse(animals, core, rng, n_sim=2000):
    """animals: {name: marks}. Returns the pooled result and one per animal. Each animal keeps its own share."""
    prep = {}
    for name, marks in animals.items():
        cp = Couples(marks, core)
        ch, desc = chances(marks, cp.cls)
        prep[name] = (marks, cp, ch, desc, np.array([m["found"] for m in marks], bool))

    def pooled(masks):
        num = den = k = 0
        for name, mask in masks.items():
            got = prep[name][1].parts(mask)
            if got is None:
                continue
            num += got[0]; den += got[1]; k += got[2]
        return (num / den if den else float("nan")), k

    def block(names):
        allm = {q: np.ones(len(prep[q][0]), bool) for q in names}
        fnd = {q: prep[q][4] for q in names}
        d_all, k_all = pooled(allm)
        d_f, k_f = pooled(fnd)
        d_n, k_n = pooled({q: ~prep[q][4] for q in names})
        out = {"marks": int(sum(len(prep[q][0]) for q in names)), "all_marks": {"dispersion": d_all, "couples": k_all},
               "found_marks": {"dispersion": d_f, "couples": k_f}, "marks_not_found": {"dispersion": d_n, "couples": k_n}, "blind_detector": {}}
        for model in ("uniform", "by region", "by size", "by region and size"):
            sims = np.array([pooled({q: rng.random(len(prep[q][0])) < prep[q][2][model] for q in names})[0] for _ in range(n_sim)])
            sims = sims[np.isfinite(sims)]
            out["blind_detector"][model] = {"middle": float(np.percentile(sims, 50)), "range": [float(np.percentile(sims, 2.5)), float(np.percentile(sims, 97.5))],
                                            "share_of_draws_at_or_above_found": float((1 + (sims >= d_f).sum()) / (len(sims) + 1))}
        return out

    res = {"each": {}}
    for name in prep:
        res["each"][name] = {**block([name]), **prep[name][3]}
    if len(prep) > 1:
        res["pooled"] = block(list(prep))
    return res
