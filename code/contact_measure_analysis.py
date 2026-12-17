"""Exploratory. Our own contact measure on Witvliet Dataset 6 only. Pass 2: names, tables, precision,
agreement with the authors' table, contact near the synapses, and one exploratory re-run of the lead.

Reads pass 1 (code/contact_measure_dataset6.py), the cell names of the machine calibration, the authors'
synapse records and counts of Dataset 6, the newborn's connections (Dataset 1, as in the protocol) and
the authors' contact table of Dataset 6. Nothing of Datasets 2, 3, 4, 5 or 8 is read.

Choices fixed before this script was first run (see NOTE-own-contact-measure.md):
  primary reach r = 5 voxels (31 nm, bridges gaps of up to about 10 voxels = 61 nm), sensitivity at 3, 8 and 23
  couples: no shared cell, two or more synapses, our contact > 0 on both copies, and the two copies touch
           different unordered cell pairs (review fault 8)
  the slope b: k_test.py parts() with c centred at its n-weighted mean per group (review fault 7)
  attenuation: b / lambda, lambda = Spearman-Brown of the n-weighted odd/even correlation of c, per group
  intervals: 2,000 resamples of presynaptic cell classes, everything recomputed inside each resample

  .venv/bin/python -I code/contact_measure_analysis.py     writes results/exploratory/contact_measure/analysis.json
"""
import json
import pathlib
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(sys.argv[sys.argv.index("--test") + 1]) if "--test" in sys.argv else ROOT / "results/exploratory/contact_measure"
PRIMARY, SENS = 5, (3, 8, 23)
VOX, SEC = 6.144, 50.0
N_BOOT = 2000
SPLITS = {"odd_even": lambda z: z % 2 == 1, "blocks_of_8": lambda z: (z // 8) % 2 == 1}
REVIEW_SIGMA = 0.076


# ---------------------------------------------------------------- names
def name_cells(p1, records, names0, info_all):
    """Cells that hold no presynaptic mark are named from the postsynaptic names of the marks they surround.

    For an unnamed label s, the marks whose 16-voxel shell gives s at least 10% of its voxels vote with
    their postsynaptic names. The method is first checked on the cells already named (from presynaptic
    marks), with their names hidden."""
    marks = p1["marks"]
    shell_marks = defaultdict(list)          # label -> list of record ids where it is a big part of the shell
    for vid, m in marks.items():
        tot = sum(m["shell"].values())
        for s, v in m["shell"].items():
            if tot and v / tot >= 0.1:
                shell_marks[int(s)].append(int(vid))
    rec = {int(r["vast_id"]): r for r in records}
    post_count = Counter(p for r in records for p in set(r["post"]))

    def vote(s, exclude):
        c = Counter()
        for vid in shell_marks.get(s, []):
            r = rec.get(vid)
            if r is None:
                continue
            for p in set(r["post"]):
                if p not in exclude and p != r["pre"]:
                    c[p] += 1
        if not c:
            return None
        nm, k = c.most_common(1)[0]
        return {"name": nm, "votes": k, "marks_around": len(shell_marks[s]), "purity": k / len(shell_marks[s]),
                "recall": k / post_count[nm]}

    # check on named cells, names hidden
    named_set = set(names0.values())
    check = []
    for s, nm in names0.items():
        v = vote(s, exclude=set())
        if v is not None and nm in post_count and post_count[nm] >= 5:
            check.append((nm, v["name"], v["recall"], v["purity"]))
    # rule: top name, recall >= 0.5, at least 5 votes, and the label is the best one for that name
    def passes(v):
        return v is not None and v["votes"] >= 5 and v["recall"] >= 0.5
    chk = [(a, b) for a, b, rc, pu in check if rc >= 0.5 and pu > 0]
    acc_rule = float(np.mean([a == b for a, b in chk])) if chk else float("nan")
    cand = {}
    labels = {int(s) for m in marks.values() for s in m["shell"]}
    for s in labels:
        if s in names0:
            continue
        v = vote(s, exclude=named_set)
        if passes(v) and v["name"] in info_all:
            cand[s] = v
    best = {}
    for s, v in cand.items():
        if v["name"] not in best or v["votes"] > cand[best[v["name"]]]["votes"]:
            best[v["name"]] = s
    added = {s: cand[s]["name"] for s in best.values()}
    return added, {"check_on_named_cells": {"cells_checked": len(chk), "share_right_under_the_rule": acc_rule,
                                            "cells_with_any_vote": len(check),
                                            "share_right_any_vote": float(np.mean([a == b for a, b, _, _ in check])) if check else float("nan")},
                   "added": {cand[s]["name"]: {"label": int(s), **{k: (round(x, 3) if isinstance(x, float) else x) for k, x in cand[s].items() if k != "name"}}
                             for s in best.values()},
                   "rejected_candidates_same_name": int(len(cand) - len(best))}


# ---------------------------------------------------------------- contact tables
class Contact:
    """Per unordered pair of named cells: border length per section, for one reach r."""

    def __init__(self, pairs, r, names):
        z, a, b, ln = pairs[f"r{r}_z"].astype(int), pairs[f"r{r}_a"].astype(np.int64), pairs[f"r{r}_b"].astype(np.int64), pairs[f"r{r}_len"].astype(float)
        uniq = sorted(set(names.values()))
        idx = {n: i for i, n in enumerate(uniq)}
        lut = np.full(int(max(a.max(), b.max(), max(names))) + 1, -1, np.int64)
        for s, n in names.items():
            lut[s] = idx[n]
        ia, ib = lut[a], lut[b]
        m = (ia >= 0) & (ib >= 0) & (ia != ib)
        lo_, hi_ = np.minimum(ia[m], ib[m]), np.maximum(ia[m], ib[m])
        df = pd.DataFrame({"lo": lo_, "hi": hi_, "z": z[m], "len": ln[m]}).groupby(["lo", "hi", "z"], sort=True)["len"].sum().reset_index()
        self.by = {}
        for (lo, hi), g in df.groupby(["lo", "hi"], sort=False):
            self.by[(uniq[lo], uniq[hi])] = dict(zip(g["z"].tolist(), g["len"].tolist()))
        self.area_per_len = VOX * SEC

    def area(self, i, j, sel=None):
        k = (i, j) if i < j else (j, i)
        d = self.by.get(k)
        if not d:
            return 0.0
        if sel is None:
            return sum(d.values()) * self.area_per_len
        return sum(v for z, v in d.items() if sel(z)) * self.area_per_len


def unordered(p, q):
    return (p, q) if p < q else (q, p)


# ---------------------------------------------------------------- statistics
def wcorr(a, b, w):
    w = w / w.sum()
    ma, mb = (w * a).sum(), (w * b).sum()
    return float((w * (a - ma) * (b - mb)).sum() / np.sqrt((w * (a - ma) ** 2).sum() * (w * (b - mb) ** 2).sum()))


def sb(r):
    return 2 * r / (1 + r)


def precision(t, label):
    """Split-half precision of c, for one set of couples (t has columns c, c_<split>_1, c_<split>_0, n)."""
    out = {"couples": int(len(t))}
    if len(t) < 10:
        return out
    c = t["c"].values
    sd_c = float(np.std(c))
    out["sd_of_c"] = sd_c
    out["sd_of_c_n_weighted"] = float(np.sqrt(np.average((c - np.average(c, weights=t["n"])) ** 2, weights=t["n"])))
    for sp in SPLITS:
        a, b = t[f"c_{sp}_1"].values, t[f"c_{sp}_0"].values
        ok = np.isfinite(a) & np.isfinite(b)
        if ok.sum() < 10:
            out[sp] = {"couples_with_both_halves": int(ok.sum())}
            continue
        r = float(np.corrcoef(a[ok], b[ok])[0, 1])
        rw = wcorr(a[ok], b[ok], t["n"].values[ok].astype(float))
        rel, relw = sb(r), sb(rw)
        sdc = float(np.std(c[ok]))
        out[sp] = {"couples_with_both_halves": int(ok.sum()), "half_correlation": r, "spearman_brown_reliability": rel,
                   "error_sd_of_c_full_from_reliability": sdc * float(np.sqrt(max(1 - rel, 0))),
                   "error_sd_of_c_full_from_half_differences": float(np.std(a[ok] - b[ok]) / 2),
                   "half_correlation_n_weighted": rw, "spearman_brown_reliability_n_weighted": relw,
                   "ratio_to_review_sigma_0.076": sdc * float(np.sqrt(max(1 - rel, 0))) / REVIEW_SIGMA}
    return out


def boot_weights(cl, rng):
    names, inv = np.unique(cl, return_inverse=True)
    k = len(names)
    pick = rng.integers(0, k, size=(N_BOOT, k))
    cw = np.zeros((N_BOOT, k))
    for i in range(N_BOOT):
        cw[i] = np.bincount(pick[i], minlength=k)
    return cw[:, inv], k          # couple weights per resample


def slope_b(x, n, c, w):
    """b of k_test.parts(), with c centred at its n-weighted mean and p the group's share; w are couple weights (rows = resamples)."""
    wn = w * n
    p = (w * x).sum(1, keepdims=True) / wn.sum(1, keepdims=True)
    cb = (wn * c).sum(1, keepdims=True) / wn.sum(1, keepdims=True)
    num = (wn * (c - cb) * (x / n - p)).sum(1)
    den = (wn * (c - cb) ** 2).sum(1)
    return num / den


def wrel(a, b, w):
    """Spearman-Brown of the weighted correlation of two halves, rows = resamples."""
    sw = w.sum(1, keepdims=True)
    ma, mb = (w * a).sum(1, keepdims=True) / sw, (w * b).sum(1, keepdims=True) / sw
    r = (w * (a - ma) * (b - mb)).sum(1) / np.sqrt((w * (a - ma) ** 2).sum(1) * (w * (b - mb) ** 2).sum(1))
    return 2 * r / (1 + r)


def gamma(n, area, w):
    lx, ly = np.log(area), np.log(n)
    sw = w.sum(1, keepdims=True)
    mx, my = (w * lx).sum(1, keepdims=True) / sw, (w * ly).sum(1, keepdims=True) / sw
    return (w * (lx - mx) * (ly - my)).sum(1) / (w * (lx - mx) ** 2).sum(1)


def iv(v):
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def rerun(t, rng, split="odd_even"):
    x, n, c = t["x"].values.astype(float), t["n"].values.astype(float), t["c"].values
    a, b = t[f"c_{split}_1"].values, t[f"c_{split}_0"].values
    ok = np.isfinite(a) & np.isfinite(b)
    one = np.ones((1, len(t)))
    W_, k = boot_weights(t["cluster"].values, rng)
    bo, bb = slope_b(x, n, c, one)[0], slope_b(x, n, c, W_)
    wn1, wnb = one * n * ok, W_ * n * ok
    lo = wrel(np.where(ok, a, 0.5), np.where(ok, b, 0.5), wn1)[0]
    lb = wrel(np.where(ok, a, 0.5), np.where(ok, b, 0.5), wnb)
    ga, gb = gamma(n, t["area"].values, one)[0], gamma(n, t["area"].values, W_)
    return {"couples": int(len(t)), "classes": int(k), "synapses": int(n.sum()),
            "lean_of_c_n_weighted_mean_minus_half": float(np.average(c, weights=n) - 0.5),
            "slope_b_as_measured": float(bo), "slope_b_interval": iv(bb),
            "reliability_n_weighted_used": float(lo), "reliability_interval": iv(lb),
            "slope_b_corrected_for_attenuation": float(bo / lo), "slope_b_corrected_interval": iv(bb / lb),
            "gamma_log_total_on_log_contact": float(ga), "gamma_interval": iv(gb),
            "b_minus_gamma": float(bo - ga), "b_minus_gamma_interval": iv(bb - gb),
            "b_corrected_minus_gamma": float(bo / lo - ga), "b_corrected_minus_gamma_interval": iv(bb / lb - gb)}


# ---------------------------------------------------------------- main
def main():
    dest = OUT / "analysis.json"
    if dest.exists():
        sys.exit(f"{dest} exists. It is not written again")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 30, 6])
    p1 = json.loads((OUT / "pass1_sections_and_marks.json").read_text())
    pairs = np.load(OUT / "pass1_pairs.npz")
    records = json.loads((ROOT / "data/raw/witvliet2021-github/Dataset6_synapses.json").read_text())
    cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
    names0 = {int(s): n for s, n in cal["names"].items()}
    edges = D.edges_witvliet(6)
    info = D._info({c for e in edges for c in e} | set(names0.values()) | {p for r in records for p in r["post"]})
    out = {"label": "Exploratory, Dataset 6 only. Our own contact measure from the public segmentation.", "primary_reach_voxels": PRIMARY}

    # --- the segmentation
    secs = p1["sections"]
    gh = np.sum([v["gap_hist"] for v in secs.values() if "gap_hist" in v], axis=0)
    out["segmentation"] = {"sections": len(secs), "empty_sections": [int(z) for z, v in secs.items() if v["nonzero_voxels"] == 0],
                           "nonzero_voxels_per_section_10_50_90": [float(np.percentile([v["nonzero_voxels"] for v in secs.values()], q)) for q in (10, 50, 90)],
                           "gap_widths_between_different_labels_0_to_40plus": gh.tolist(),
                           "share_of_gaps_up_to_g": {g: float(gh[:g + 1].sum() / gh.sum()) for g in (0, 1, 2, 4, 6, 10, 16, 23, 46)},
                           "median_gap_voxels": int(np.searchsorted(np.cumsum(gh), gh.sum() / 2)),
                           "total_border_length_by_reach": {int(r): int(pairs[f"r{r}_len"].sum()) for r in pairs["R"]}}

    # --- names
    added, name_info = name_cells(p1, records, names0, info)
    names = dict(names0)
    names.update(added)
    out["names"] = {"from_presynaptic_marks": len(names0), "added_from_postsynaptic_names": len(added), **name_info}

    # --- couples (authors' hand counts)
    core = D.newborn_core(1)
    t = D.left_right_table(dict(edges), core)
    info6 = D._info({c for e in edges for c in e})
    t["n"] = t["x"] + t["y"]
    t["m_pre"] = [W.mirror(p, info6) for p in t["pre"]]
    t["m_post"] = [W.mirror(q, info6) for q in t["post"]]
    base = t[~t["shared_cell"] & (t["n"] >= 2)].copy()
    base["same_pair"] = [unordered(p, q) == unordered(a, b) for p, q, a, b in zip(base["pre"], base["post"], base["m_pre"], base["m_post"])]
    named = set(names.values())
    base["all_named"] = [all(c in named for c in (p, q, a, b)) for p, q, a, b in zip(base["pre"], base["post"], base["m_pre"], base["m_post"])]

    C = pd.read_csv(ROOT / "data/raw/witvliet2021-contact/Dataset6_adjacency.csv", index_col=0)
    C.index = C.index.astype(str)
    C.columns = [str(c) for c in C.columns]

    def area_auth(i, j):
        return float(C.loc[i, j]) if i in C.index and j in C.columns else float("nan")

    base["a1_auth"] = [area_auth(p, q) for p, q in zip(base["pre"], base["post"])]
    base["a2_auth"] = [area_auth(a, b) for a, b in zip(base["m_pre"], base["m_post"])]
    contact = {r: Contact(pairs, r, names) for r in (PRIMARY, *SENS)}

    def add_c(df, r, prefix):
        cc = contact[r]
        df[f"{prefix}a1"] = [cc.area(p, q) if ok else np.nan for p, q, ok in zip(df["pre"], df["post"], df["all_named"])]
        df[f"{prefix}a2"] = [cc.area(a, b) if ok else np.nan for a, b, ok in zip(df["m_pre"], df["m_post"], df["all_named"])]
        for sp, f in SPLITS.items():
            for h in (1, 0):
                sel = (lambda z, f=f, h=h: f(z) == bool(h))
                a1 = np.array([cc.area(p, q, sel) if ok else np.nan for p, q, ok in zip(df["pre"], df["post"], df["all_named"])])
                a2 = np.array([cc.area(a, b, sel) if ok else np.nan for a, b, ok in zip(df["m_pre"], df["m_post"], df["all_named"])])
                with np.errstate(invalid="ignore", divide="ignore"):
                    df[f"{prefix}c_{sp}_{h}"] = np.where((a1 > 0) & (a2 > 0), a1 / (a1 + a2), np.nan)
        return df

    base = add_c(base, PRIMARY, "")
    for r in SENS:
        base = add_c(base, r, f"r{r}_")
    base["core"] = base["core"].astype(bool)
    base["two_sided"] = (base["x"] >= 1) & (base["y"] >= 1)

    grp = {"newborn": base["core"].values, "other": ~base["core"].values}
    cov = {}
    for g, m in grp.items():
        b = base[m & ~base["same_pair"].values]
        cov[g] = {"couples_no_shared_cell_two_or_more_synapses_not_same_pair": int(len(b)),
                  "all_four_cells_named": int(b["all_named"].sum()),
                  "ours_contact_on_both_sides": int(((b["a1"] > 0) & (b["a2"] > 0)).sum()),
                  "authors_contact_on_both_sides": int(((b["a1_auth"] > 0) & (b["a2_auth"] > 0)).sum()),
                  "both_measures_contact_on_both_sides": int(((b["a1"] > 0) & (b["a2"] > 0) & (b["a1_auth"] > 0) & (b["a2_auth"] > 0)).sum()),
                  "ours_contact_zero_on_one_side_among_named": int((b["all_named"] & ((b["a1"] == 0) | (b["a2"] == 0))).sum()),
                  "same_pair_couples_left_out": int(base[m & base["same_pair"].values].shape[0])}
        cov[g]["share_measurable_by_us"] = cov[g]["ours_contact_on_both_sides"] / max(cov[g]["couples_no_shared_cell_two_or_more_synapses_not_same_pair"], 1)
        cov[g]["share_measurable_by_authors"] = cov[g]["authors_contact_on_both_sides"] / max(cov[g]["couples_no_shared_cell_two_or_more_synapses_not_same_pair"], 1)
    out["coverage_of_the_study_couples"] = cov

    ok = base[~base["same_pair"] & (base["a1"] > 0) & (base["a2"] > 0)].copy()
    ok["c"] = ok["a1"] / (ok["a1"] + ok["a2"])
    ok["area"] = ok["a1"] + ok["a2"]
    ok["c_auth"] = ok["a1_auth"] / (ok["a1_auth"] + ok["a2_auth"])
    ok.to_csv(OUT / "couples_dataset6.csv", index=False)

    # --- precision
    prec = {}
    for g in ("newborn", "other"):
        s = ok[ok["core"] == (g == "newborn")]
        prec[g] = {"all_couples": precision(s, g), "couples_with_a_synapse_on_both_copies": precision(s[s["two_sided"]], g)}
    out["precision_primary"] = prec

    # upper-bound evidence: other reaches and the authors' table
    sens = {}
    for g in ("newborn", "other"):
        s = ok[ok["core"] == (g == "newborn")]
        d = {}
        for r in SENS:
            a1, a2 = s[f"r{r}_a1"].values, s[f"r{r}_a2"].values
            m = (a1 > 0) & (a2 > 0)
            cr = a1[m] / (a1[m] + a2[m])
            d[f"r{r}"] = {"couples": int(m.sum()), "correlation_of_c_with_primary": float(np.corrcoef(cr, s["c"].values[m])[0, 1]),
                          "sd_of_difference_in_c": float(np.std(cr - s["c"].values[m])), "sd_of_c": float(np.std(cr))}
        ma = np.isfinite(s["c_auth"].values) & (s["a1_auth"].values > 0) & (s["a2_auth"].values > 0)
        ca, co = s["c_auth"].values[ma], s["c"].values[ma]
        rr = float(np.corrcoef(ca, co)[0, 1])
        d["authors_table"] = {"couples": int(ma.sum()), "correlation_of_c": rr, "sd_of_c_ours": float(np.std(co)), "sd_of_c_authors": float(np.std(ca)),
                              "sd_of_difference_in_c": float(np.std(ca - co)),
                              "upper_bound_error_sd_ours_if_authors_error_independent": float(np.std(co) * np.sqrt(max(1 - rr ** 2, 0))),
                              "error_sd_each_if_equal_and_independent": float(np.std(ca - co) / np.sqrt(2)),
                              "correlation_of_log_summed_area": float(np.corrcoef(np.log(s["area"].values[ma]), np.log((s["a1_auth"] + s["a2_auth"]).values[ma]))[0, 1])}
        sens[g] = d
    out["upper_bound_evidence"] = sens

    # --- agreement with the authors' table over all pairs of named neurons
    cc = contact[PRIMARY]
    nn = sorted(n for n in named if n in C.index and n in info)
    lo, la, both_pos, ours_only, auth_only = [], [], 0, 0, 0
    for i in range(len(nn)):
        for j in range(i + 1, len(nn)):
            a, b = cc.area(nn[i], nn[j]), float(C.loc[nn[i], nn[j]])
            if a > 0 and b > 0:
                lo.append(np.log(a)); la.append(np.log(b)); both_pos += 1
            elif a > 0:
                ours_only += 1
            elif b > 0:
                auth_only += 1
    lo, la = np.array(lo), np.array(la)
    agree = {"named_neurons_in_both": len(nn), "pairs_touching_in_both": both_pos, "pairs_touching_ours_only": ours_only, "pairs_touching_authors_only": auth_only,
             "correlation_of_log_area_pairs_touching_in_both": float(np.corrcoef(lo, la)[0, 1]),
             "median_ratio_ours_over_authors": float(np.exp(np.median(lo - la))),
             "sd_of_log_ratio": float(np.std(lo - la))}
    for r in SENS:
        cr = contact[r]
        l1, l2 = [], []
        for i in range(len(nn)):
            for j in range(i + 1, len(nn)):
                a, b = cr.area(nn[i], nn[j]), float(C.loc[nn[i], nn[j]])
                if a > 0 and b > 0:
                    l1.append(np.log(a)); l2.append(np.log(b))
        agree[f"r{r}_correlation_of_log_area"] = float(np.corrcoef(l1, l2)[0, 1])
        agree[f"r{r}_pairs_touching_in_both"] = len(l1)
        agree[f"r{r}_median_ratio_ours_over_authors"] = float(np.exp(np.median(np.array(l1) - np.array(l2))))
    out["agreement_with_authors_table"] = agree

    # --- contact near the synapses (feasibility)
    marks = p1["marks"]
    secs_of = defaultdict(set)       # (pre, post) -> sections holding a hand mark of that connection
    for r in records:
        vid = str(r["vast_id"])
        if vid not in marks:
            continue
        zs = {int(z) for z in marks[vid]["sections"]}
        for p in set(r["post"]):
            if p != r["pre"]:
                secs_of[(r["pre"], p)] |= zs
    near = {}
    tw = ok[ok["two_sided"]]
    # how much contact a synapse adds: contact per section in sections with a mark of the pair, against the two sections either side without one
    ratio = []
    for p, q in zip(tw["pre"], tw["post"]):
        zs = secs_of[(p, q)] | secs_of[(q, p)]
        d = cc.by.get(unordered(p, q), {})
        for z in zs:
            nb = [d.get(z + k_, 0.0) for k_ in (-2, -1, 1, 2) if (z + k_) not in zs]
            if nb and d.get(z, 0) > 0 and np.mean(nb) > 0:
                ratio.append(d[z] / np.mean(nb))
    for k in (2, 5):
        for excl in (False, True):
            rows = []
            for _, rw in tw.iterrows():
                vals = []
                for (p, q) in ((rw["pre"], rw["post"]), (rw["m_pre"], rw["m_post"])):
                    zs = secs_of[(p, q)]
                    own = zs | secs_of[(q, p)]
                    win = {z + d for z in zs for d in range(-k, k + 1)}
                    if excl:
                        win -= own
                    vals.append(cc.area(p, q, lambda z, win=win: z in win) if zs else np.nan)
                rows.append(vals)
            a = np.array(rows, float)
            m = np.isfinite(a).all(1) & (a > 0).all(1)
            tot = tw[["a1", "a2"]].values
            cn = a[m, 0] / (a[m, 0] + a[m, 1])
            near[f"k{k}{'_excluding_the_synapse_sections' if excl else ''}"] = {
                "two_sided_couples": int(len(tw)), "measurable_on_both_copies": int(m.sum()), "share_measurable": float(m.mean()),
                "median_share_of_total_contact_in_window": float(np.median(a[m] / tot[m])),
                "correlation_log_near_with_log_total": float(np.corrcoef(np.log(a[m].ravel()), np.log(tot[m].ravel()))[0, 1]),
                "correlation_c_near_with_c_total": float(np.corrcoef(cn, tw["c"].values[m])[0, 1]),
                "sd_of_c_near": float(np.std(cn))}
    near["contact_per_section_with_a_mark_over_neighbouring_sections_without"] = {"sections": len(ratio), "median": float(np.median(ratio)),
                                                                                 "quartiles": [float(np.percentile(ratio, 25)), float(np.percentile(ratio, 75))]}
    out["near_synapse_contact"] = near

    # --- exploratory re-run of the lead (two-sided couples)
    rr = {}
    for g in ("newborn", "other"):
        s = ok[(ok["core"] == (g == "newborn")) & ok["two_sided"]].reset_index(drop=True)
        rr[g] = {"ours_odd_even": rerun(s, rng, "odd_even"), "ours_blocks_of_8": rerun(s, rng, "blocks_of_8")}
        sa = s[(s["a1_auth"] > 0) & (s["a2_auth"] > 0)].copy()
        sa["c"], sa["area"] = sa["c_auth"], sa["a1_auth"] + sa["a2_auth"]
        r_ = rerun(sa, rng, "odd_even")
        rr[g]["authors_table_same_couples_as_measured"] = {k: v for k, v in r_.items() if "corrected" not in k and "reliability" not in k}
        for r in SENS:
            sr = s[(s[f"r{r}_a1"] > 0) & (s[f"r{r}_a2"] > 0)].copy()
            sr["c"], sr["area"] = sr[f"r{r}_a1"] / (sr[f"r{r}_a1"] + sr[f"r{r}_a2"]), sr[f"r{r}_a1"] + sr[f"r{r}_a2"]
            for sp in SPLITS:
                sr[f"c_{sp}_1"], sr[f"c_{sp}_0"] = sr[f"r{r}_c_{sp}_1"], sr[f"r{r}_c_{sp}_0"]
            q = rerun(sr, rng, "odd_even")
            rr[g][f"ours_r{r}"] = {k: q[k] for k in ("couples", "slope_b_as_measured", "slope_b_interval", "slope_b_corrected_for_attenuation",
                                                     "slope_b_corrected_interval", "gamma_log_total_on_log_contact", "gamma_interval")}
    # all couples incl. empty copies, as measured, for reference to the earlier look
    for g in ("newborn", "other"):
        s = ok[ok["core"] == (g == "newborn")].reset_index(drop=True)
        q = rerun(s, rng, "odd_even")
        rr[g]["ours_all_couples_including_empty_copies"] = q
    out["exploratory_rerun"] = rr
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest, out["seconds"], "s")


if __name__ == "__main__":
    main()
