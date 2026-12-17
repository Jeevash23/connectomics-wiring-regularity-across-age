"""Amendment 3. Does the synapse number of a connection follow the amount of contact?

Test on Witvliet Datasets 2, 3, 4, 5 and 8 with the authors' contact tables. The plan is AMENDMENT-3.md.
Nothing here uses the image volumes. The newborn's connections are those of the protocol.

  python -I code/k_test.py                  the test. Runs once, needs frozen_amendment3.json, writes results/contact/test.json
  python -I code/k_test.py --dry shuffle    check of the code. The contact share of every couple is replaced by that of another
                                            couple of the same animal and group, drawn at random
  python -I code/k_test.py --dry planted    check of the code. Counts are drawn again in proportion to contact
  python -I code/k_test.py --dry equal      check of the code. Counts are drawn again with an equal split
  python -I code/k_test.py --only dataset6 --out FILE    the animal of the look through the same code (exploratory)

Quantities, for a couple with counts x and y (n = x + y) and contact areas A1 and A2:
  c   the first copy's share of contact, A1 / (A1 + A2)
  u   the larger side's share of contact, |c - 1/2| + 1/2
  b   the slope of (x / n minus the animal's share) on (c minus 1/2), weighted by n, pooled over animals
  D   the dispersion of the protocol, with an equal split or with a split in proportion to contact (p = c)
Intervals are from 2,000 resamples of presynaptic cell classes, as in the protocol.
"""
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import datasets as D  # noqa: E402
from c5 import worm as W  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEST = ["dataset2", "dataset3", "dataset4", "dataset5", "dataset8"]
DRY = sys.argv[sys.argv.index("--dry") + 1] if "--dry" in sys.argv else None
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
CALIPER = 0.375          # largest squared distance of a matched pair, in standard deviations, over three variables
N_BOOT = 2000


def check_freeze():
    f = ROOT / "frozen_amendment3.json"
    if not f.exists():
        sys.exit("Amendment 3 is not frozen: frozen_amendment3.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


def load(name, core, rng):
    """Couples of one animal that share no cell, hold two or more synapses and touch on both sides."""
    k = int(name[-1])
    edges = D.edges_witvliet(k)
    t = D.left_right_table(dict(edges), core)
    info = D._info({c for e in edges for c in e})
    C = pd.read_csv(ROOT / f"data/raw/witvliet2021-contact/Dataset{k}_adjacency.csv", index_col=0)
    C.index = C.index.astype(str)
    C.columns = [str(c) for c in C.columns]

    def area(i, j):
        return float(C.loc[i, j]) if i in C.index and j in C.columns else float("nan")

    t["a1"] = [area(p, q) for p, q in zip(t["pre"], t["post"])]
    t["a2"] = [area(W.mirror(p, info), W.mirror(q, info)) for p, q in zip(t["pre"], t["post"])]
    t["n"] = t["x"] + t["y"]
    base = t[~t["shared_cell"] & (t["n"] >= 2)]
    ok = base[(base["a1"] > 0) & (base["a2"] > 0)].copy()
    ok["animal"] = name
    ok["c"] = ok["a1"] / (ok["a1"] + ok["a2"])
    if DRY == "shuffle":
        for g in (True, False):
            m = (ok["core"] == g).values
            ok.loc[m, "c"] = rng.permutation(ok.loc[m, "c"].values)
    if DRY in ("planted", "equal"):
        p = ok["c"].values if DRY == "planted" else np.full(len(ok), 0.5)
        ok["x"] = rng.binomial(ok["n"].values.astype(int), p)
        ok["y"] = ok["n"] - ok["x"]
    ok["u"] = np.abs(ok["c"] - 0.5) + 0.5
    ok["area"] = ok["a1"] + ok["a2"]
    counts = {"couples_with_two_or_more_synapses_and_no_shared_cell": int(len(base)), "touching_on_both_sides": int(len(ok)),
              "no_recorded_contact_on_a_side": int(((base["a1"] == 0) | (base["a2"] == 0)).sum()),
              "a_cell_missing_from_the_contact_table": int((base["a1"].isna() | base["a2"].isna()).sum())}
    return ok.reset_index(drop=True), counts


def parts(t):
    """Per couple: the terms of the slope and of the two dispersions, with each animal's own share."""
    x, n, c = t["x"].values.astype(float), t["n"].values.astype(float), t["c"].values
    p = np.empty(len(t))
    for a in np.unique(t["animal"].values):
        m = (t["animal"] == a).values
        p[m] = x[m].sum() / n[m].sum()
    f = x / n - p
    return {"sn": n * (c - 0.5) * f, "sd": n * (c - 0.5) ** 2, "en": (x - n * p) ** 2, "ed": n * p * (1 - p),
            "cn": (x - n * c) ** 2, "cd": n * c * (1 - c)}


def stats(t, rng):
    if len(t) < 20:
        return {"n_couples": int(len(t)), "verdict": "too few couples"}
    q = parts(t)
    cl = t["cluster"].values
    names, inv = np.unique(cl, return_inverse=True)
    k = len(names)
    s = {key: np.bincount(inv, v, k) for key, v in q.items()}
    pick = rng.integers(0, k, size=(N_BOOT, k))
    w = np.zeros((N_BOOT, k))
    for i in range(N_BOOT):
        w[i] = np.bincount(pick[i], minlength=k)

    def val(a, b):
        return float(s[a].sum() / s[b].sum())

    def iv(fn):
        v = fn(w)
        v = v[np.isfinite(v)]
        return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]

    sl = lambda m: (m @ s["sn"]) / (m @ s["sd"])            # noqa: E731
    de = lambda m: (m @ s["en"]) / (m @ s["ed"])            # noqa: E731
    dc = lambda m: (m @ s["cn"]) / (m @ s["cd"])            # noqa: E731
    lr = np.abs(np.log2(t["a1"].values / t["a2"].values))
    return {"n_couples": int(len(t)), "n_classes": int(k), "synapses": int(t["n"].sum()), "mean_total": float(t["n"].mean()),
            "slope_b": val("sn", "sd"), "slope_interval": iv(sl),
            "dispersion_equal_split": val("en", "ed"), "dispersion_equal_interval": iv(de),
            "dispersion_contact_split": val("cn", "cd"), "dispersion_contact_interval": iv(dc),
            "contact_minus_equal": val("cn", "cd") - val("en", "ed"), "contact_minus_equal_interval": iv(lambda m: dc(m) - de(m)),
            "sd_of_contact_share": float(np.std(t["c"].values)), "median_fold_difference_of_contact": float(2 ** np.median(lr))}


def match(t, rng):
    """Inside each animal, every couple of the other connections takes the nearest free newborn couple in
    log total, log contact area and the larger side's share of contact, each in standard deviations of
    that animal's couples. Pairs further apart than the caliper are dropped."""
    ia, ib = [], []
    for a in sorted(t["animal"].unique()):
        s = t[t["animal"] == a]
        z = np.c_[np.log(s["n"].values), np.log(s["area"].values), s["u"].values]
        z = z / z.std(axis=0)
        core = s["core"].values
        ca, cb = np.nonzero(core)[0], np.nonzero(~core)[0]
        free = np.ones(len(ca), bool)
        for j in rng.permutation(cb):
            dist = ((z[ca] - z[j]) ** 2).sum(axis=1)
            dist[~free] = np.inf
            i = int(np.argmin(dist)) if len(dist) else -1
            if i >= 0 and np.isfinite(dist[i]) and dist[i] <= CALIPER:
                free[i] = False
                ia.append(s.index[ca[i]]); ib.append(s.index[j])
    return t.loc[ia].reset_index(drop=True), t.loc[ib].reset_index(drop=True)


def contrast(ma, mb, rng):
    """Slope of the matched other couples minus slope of the matched newborn couples. The interval resamples
    the presynaptic cell classes of the other couples, and every pair goes with its other couple."""
    if len(ma) < 20:
        return {"pairs": int(len(ma)), "verdict": "too few pairs"}
    qa, qb = parts(ma), parts(mb)
    names, inv = np.unique(mb["cluster"].values, return_inverse=True)
    k = len(names)
    s = {key: np.bincount(inv, v, k) for key, v in (("an", qa["sn"]), ("ad", qa["sd"]), ("bn", qb["sn"]), ("bd", qb["sd"]))}
    ba, bb = float(s["an"].sum() / s["ad"].sum()), float(s["bn"].sum() / s["bd"].sum())
    pick = rng.integers(0, k, size=(N_BOOT, k))
    diffs, pd_ = [], []
    for i in range(N_BOOT):
        m = np.bincount(pick[i], minlength=k)
        diffs.append((m @ s["bn"]) / (m @ s["bd"]) - (m @ s["an"]) / (m @ s["ad"]))
        r = rng.integers(0, len(ma), len(ma))
        pd_.append(qb["sn"][r].sum() / qb["sd"][r].sum() - qa["sn"][r].sum() / qa["sd"][r].sum())
    diffs, pd_ = np.array(diffs), np.array(pd_)
    diffs = diffs[np.isfinite(diffs)]
    return {"pairs": int(len(ma)), "classes": int(k), "slope_newborn": ba, "slope_other": bb, "difference_other_minus_newborn": bb - ba,
            "interval": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "interval_resampling_pairs": [float(np.percentile(pd_, 2.5)), float(np.percentile(pd_, 97.5))],
            "matched_means": {g: {"total": float(m["n"].mean()), "contact_area": float(m["area"].mean()), "larger_side_share": float(m["u"].mean()),
                                  "sd_of_contact_share": float(m["c"].std()), "dispersion_equal_split": float(parts(m)["en"].sum() / parts(m)["ed"].sum())}
                              for g, m in (("newborn", ma), ("other", mb))}}


def bands(t, rng):
    tot = np.where(t["n"] <= 4, "2 to 4", np.where(t["n"] <= 8, "5 to 8", "9 or more"))
    un = np.where(t["u"] < 0.55, "below 0.55", np.where(t["u"] <= 0.65, "0.55 to 0.65", "above 0.65"))
    third = np.zeros(len(t), int)
    for a in np.unique(t["animal"].values):
        m = (t["animal"] == a).values
        third[m] = np.minimum((3 * np.argsort(np.argsort(t.loc[m, "area"].values)) / m.sum()).astype(int), 2)
    dens = np.zeros(len(t), int)
    for a in np.unique(t["animal"].values):
        m = (t["animal"] == a).values
        dens[m] = np.minimum((3 * np.argsort(np.argsort((t.loc[m, "n"] / t.loc[m, "area"]).values)) / m.sum()).astype(int), 2)

    def two(mask):
        return {"newborn": stats(t[mask & t["core"].values], rng), "other": stats(t[mask & ~t["core"].values], rng)}
    return {"by_total": {b: two(tot == b) for b in ("2 to 4", "5 to 8", "9 or more")},
            "by_larger_side_share_of_contact": {b: two(un == b) for b in ("below 0.55", "0.55 to 0.65", "above 0.65")},
            "by_third_of_contact_area_small_to_large": [two(third == k) for k in range(3)],
            "by_third_of_synapse_density_low_to_high": [two(dens == k) for k in range(3)]}


def analyse(t, rng):
    core, other = t[t["core"].values], t[~t["core"].values]
    out = {"newborn_connections": stats(core, rng), "other_connections": stats(other, rng)}
    ma, mb = match(t, rng)
    out["matched"] = contrast(ma, mb, rng)
    orders = []
    for _ in range(200):
        a2, b2 = match(t, rng)
        if len(a2) >= 20:
            qa, qb = parts(a2), parts(b2)
            orders.append(qb["sn"].sum() / qb["sd"].sum() - qa["sn"].sum() / qa["sd"].sum())
    out["matched_difference_over_200_other_orders"] = {"middle": float(np.median(orders)), "range": [float(np.percentile(orders, 2.5)), float(np.percentile(orders, 97.5))]} if orders else None
    return out


def reading(res):
    """The rule of AMENDMENT-3.md."""
    c, o, m = res["newborn_connections"], res["other_connections"], res["matched"]
    if "slope_b" not in c or "slope_b" not in o or "interval" not in m:
        return {"control_passes": None, "K1": None, "K2": None, "reading": "too few couples"}
    control = o["slope_interval"][0] > 0
    k1 = c["slope_interval"][1] < 0.5
    k2 = m["interval"][0] > 0
    if not control:
        r = "uninformative: the contact tables show no following of contact even where it was expected"
    elif k1 and k2:
        r = "two ways of making synapses are supported in these animals"
    elif k1:
        r = "a set number for the newborn's connections, with no shown difference from the others"
    else:
        r = "the lead is not supported"
    return {"control_passes": bool(control), "K1_newborn_slope_below_one_half": bool(k1), "K2_matched_others_follow_contact_more": bool(k2), "reading": r}


def main():
    single = ONLY is not None
    if not DRY and not single:
        check_freeze()
    dest = pathlib.Path(OUT) if OUT else ROOT / (f"results/contact/dry_run_{DRY}.json" if DRY else "results/contact/test.json")
    if dest.exists() and not DRY:
        sys.exit(f"{dest} exists. It is not written again")
    if single and not OUT:
        sys.exit("--only needs --out")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 29, 9])
    core = D.newborn_core(1)
    names = [ONLY] if single else TEST
    tabs, counts = {}, {}
    for name in names:
        tabs[name], counts[name] = load(name, core, rng)
    out = {"label": "Amendment 3. Does the synapse number of a connection follow the amount of contact?" if not single else f"One animal: {ONLY}",
           "dry_run": DRY, "animals": names, "couples": counts}
    pooled = pd.concat([tabs[q] for q in names], ignore_index=True)
    out["pooled"] = analyse(pooled, rng)
    out["reading"] = reading(out["pooled"])
    out["pooled_bands"] = bands(pooled, rng)
    if not single:
        out["each_animal"] = {q: analyse(tabs[q], rng) for q in names}
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest, "|", out["seconds"], "s")


if __name__ == "__main__":
    main()
