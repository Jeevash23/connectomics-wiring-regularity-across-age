"""Amendment 5. Among connections present on both sides, does the synapse number follow the amount of contact?

The plan is AMENDMENT-5.md. Contact is our own measure (code/cm_measure.py, results/contact2/measure_*).
The joined table of counts and contact is built inside this script at run time and is never saved.

  python -I code/c_test.py                                   the test. Needs frozen_amendment5.json, reads the gates from
                                                             results/contact2/v3/gates.json and the benchmarks from
                                                             results/contact2/v3/rehearsal_proportional.json, writes
                                                             results/contact2/test.json once
  python -I code/c_test.py --synthetic MODE --seeds 200      rehearsal. MODE is equal, proportional or planted. The two
                                                             copies' counts are dropped when the table is loaded and drawn
                                                             again (binomial with the real total; p = 1/2, p = c, or
                                                             p = 1/2 + 0.25 (c - 1/2)) before rules 1 to 4. Every stage runs
                                                             for every seed. Writes the full output of seed 0 and a summary
  python -I code/c_test.py --only dataset6 --out FILE        the development animal with its real counts

Quantities (AMENDMENT-5.md). For a couple with counts x, y (n = x + y) and contact A1, A2 at the primary reach:
  c   A1 / (A1 + A2), centred at its n-weighted mean inside each animal and group
  b   slope through the origin, weighted by n, of (x/n - share of first copies in that animal and group) on centred c,
      pooled over animals. In sums per animal a: b = sum_a (Sxc - Sx Snc / Sn) / sum_a (Sncc - Snc^2 / Sn)
  g   gamma, slope of log n on log (A1 + A2) with an intercept per animal
Intervals: middle 95% of 2,000 resamples of presynaptic cell classes. A class is drawn with all its couples in
every animal and in both groups, and every statistic of one output uses the same draws, so that differences
between groups are resampled jointly. Each animal alone resamples the classes of that animal.

Version 2 (30 November 2026, before any freeze; version 1 is kept as code/c_test_draft1.py). Rule 1 trims the
two groups differently, so b under full following differs between them. Each group gets its own benchmark for
full following from the proportional rehearsal (B1 for the newborn's connections, B1_other for the others,
each the mean b of that group over the draws). S3 and the S2 contrast are read on b divided by the group's
benchmark. The raw values stay in the output. C1, C2 and the reading rule are unchanged. Rehearsal outputs
go to results/contact2/v2/.

Version 3 (30 November 2026, after the review of draft 2, REVIEW-amendment-5.md; version 2 is kept as
code/c_test_draft2.py). C1, C2, the couples, the measure and the gates' thresholds are unchanged.
  fault 1  sigma_C1 = s_c * sqrt(1 - 2U/B1) and its per-side equivalent sigma_C1 / (sqrt 2 * mean c(1 - c)),
           s_c the n-weighted sd of the centred c over the newborn primary couples (pooled), U the upper limit of
           b, mean c(1 - c) n-weighted over the same couples. Its interval resamples s_c with U fixed. Shown next
           to each animal's error bounds (odd against even, and the authors' table)
  fault 2  S1 is read on b / B1 - gamma. Raw b - gamma is kept as description
  fault 3  the readings of the review, with sigma_C1 and the per-side share in the first one
  fault 5  S5 line on couples whose four cells all have calibration names (the 5-vote condition of the
           hidden-name check is in code/cm_names.py)
  fault 6  S6 also gives the plain Pearson reliability that the gate uses, as description. S5 line without the
           5% of couples with the largest n (c - c_bar)^2 in each animal. Each animal's S3 on values scaled by that
           animal's own benchmarks from the proportional rehearsal
Gates are read from results/contact2/v3/gates.json and rehearsal outputs go to results/contact2/v3/.
"""
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cm_load as L  # noqa: E402
import c_gates as G  # noqa: E402
from c5 import datasets as D  # noqa: E402

ROOT = L.ROOT
N_BOOT = 2000
FREEZE = ROOT / "frozen_amendment5.json"
V3 = L.C2 / "v3"
BENCH = V3 / "rehearsal_proportional.json"
GATES = V3 / "gates.json"
TEST_OUT = L.C2 / "test.json"
NEEDED_IN_FREEZE = ("results/contact2/v3/rehearsal_proportional.json", "results/contact2/v3/gates.json")
MODES = ("equal", "proportional", "planted")
ARGS = sys.argv[1:]
SYN = ARGS[ARGS.index("--synthetic") + 1] if "--synthetic" in ARGS else None
SEEDS = int(ARGS[ARGS.index("--seeds") + 1]) if "--seeds" in ARGS else 200
ONLY = ARGS[ARGS.index("--only") + 1] if "--only" in ARGS else None
OUT = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else None
PRE = "Among the newborn's connections present on both sides, "
READINGS = {
    "follows_weakly": PRE + "the count follows the measured contact. It follows by less than half of what counts drawn in proportion to the measured contact give. A shared error of tracing with an sd of {sigma} or more in the contact share (about {pct}% of each contact) would also produce this.",
    "not_shown_half_excluded": PRE + "the count is not shown to follow the measured contact. Following by half or more of what counts drawn in proportion to the measured contact give is excluded.",
    "fewer_on_more_contact": PRE + "the side with more measured contact holds fewer synapses.",
    "follows_half_not_excluded": PRE + "the count follows the measured contact. That it follows by less than half of what counts drawn in proportion to it give is not shown.",
    "cannot_tell": PRE + "the test cannot tell weak from strong following of the measured contact.",
    "uninformative": "Uninformative.",
}
AS_IN_V2 = {"follows_weakly": "follows_weakly", "not_shown_half_excluded": "not_shown", "fewer_on_more_contact": "not_shown",
            "follows_half_not_excluded": "not_confirmed", "cannot_tell": "not_confirmed", "uninformative": "uninformative"}
SHARED_ERROR = "Error of tracing that all section-based measures share is not bounded by this study."


def check_freeze(path=FREEZE, root=ROOT):
    if not path.exists():
        sys.exit(f"Amendment 5 is not frozen: {path.name} is missing")
    want = json.loads(path.read_text())["files"]
    bad = [p for p, d in want.items() if not (root / p).exists() or hashlib.sha256((root / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))
    return want


# ------------------------------------------------------------------ resampling engine
class Boot:
    """Class multiplicities for N_BOOT resamples, with row 0 the observed data (every class once)."""

    def __init__(self, classes, rng):
        self.names = sorted(set(classes))
        self.pos = {c: i for i, c in enumerate(self.names)}
        k = len(self.names)
        pick = rng.integers(0, k, size=(N_BOOT, k))
        self.M = np.ones((N_BOOT + 1, k))
        for i in range(N_BOOT):
            self.M[i + 1] = np.bincount(pick[i], minlength=k)

    def sums(self, df, **cols):
        """Per resample and animal: weighted sums of each column over the rows of df. Returns name -> (B+1, A)."""
        anim = sorted(df["animal"].unique()) if len(df) else []
        if not anim:
            return {k: np.zeros((N_BOOT + 1, 1)) for k in cols}
        ai = df["animal"].map({a: i for i, a in enumerate(anim)}).values
        ci = df["cluster"].map(self.pos).values
        key = ci * len(anim) + ai
        K = len(self.names)
        return {k: self.M @ np.bincount(key, np.asarray(v, float), K * len(anim)).reshape(K, len(anim)) for k, v in cols.items()}


def _safe(num, den):
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, 0.0)


def b_stat(bt, df):
    x, n, c = df["x"].values.astype(float), df["n"].values.astype(float), df["c"].values
    s = bt.sums(df, Sn=n, Sx=x, Snc=n * c, Sxc=x * c, Sncc=n * c * c)
    num = (s["Sxc"] - _safe(s["Sx"] * s["Snc"], s["Sn"])).sum(1)
    den = (s["Sncc"] - _safe(s["Snc"] ** 2, s["Sn"])).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return num / den


def gamma_stat(bt, df):
    lx, ly = np.log(df["area"].values), np.log(df["n"].values.astype(float))
    s = bt.sums(df, S1=np.ones(len(df)), Sx=lx, Sy=ly, Sxy=lx * ly, Sxx=lx * lx)
    cov = (s["Sxy"] - _safe(s["Sx"] * s["Sy"], s["S1"])).sum(1)
    var = (s["Sxx"] - _safe(s["Sx"] ** 2, s["S1"])).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return cov / var


def disp_stat(bt, df):
    """Dispersion with an equal split (p = share of first copies in the animal and group) and with p = c."""
    x, n, c = df["x"].values.astype(float), df["n"].values.astype(float), df["c"].values
    s = bt.sums(df, Sn=n, Sx=x, Sxx=x * x, Sxn=x * n, Snn=n * n, Cn=(x - n * c) ** 2, Cd=n * c * (1 - c))
    p = _safe(s["Sx"], s["Sn"])
    with np.errstate(invalid="ignore", divide="ignore"):
        eq = (s["Sxx"] - 2 * p * s["Sxn"] + p * p * s["Snn"]).sum(1) / (p * (1 - p) * s["Sn"]).sum(1)
        ct = s["Cn"].sum(1) / s["Cd"].sum(1)
    return eq, ct


def wcorr_stat(bt, df, u, v):
    """Correlation of u and v weighted by n, each centred at its mean inside each animal (and the group of df)."""
    n = df["n"].values.astype(float)
    s = bt.sums(df, Sn=n, Su=n * u, Sv=n * v, Suu=n * u * u, Svv=n * v * v, Suv=n * u * v)
    cov = (s["Suv"] - _safe(s["Su"] * s["Sv"], s["Sn"])).sum(1)
    vu = (s["Suu"] - _safe(s["Su"] ** 2, s["Sn"])).sum(1)
    vv = (s["Svv"] - _safe(s["Sv"] ** 2, s["Sn"])).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return cov / np.sqrt(vu * vv)


def lean_stat(df):
    out = {}
    for a, g in df.groupby("animal"):
        out[a] = float(np.average(g["c"], weights=g["n"]) - 0.5) if len(g) else float("nan")
    return out


def iv(v):
    v = np.asarray(v)[1:]
    v = v[np.isfinite(v)]
    if len(v) < 10:
        return [float("nan"), float("nan")]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def est(v):
    return {"value": float(v[0]), "interval": iv(v)}


# ------------------------------------------------------------------ couples and rules
def with_c(df, a1, a2):
    d = df.copy()
    d["c"] = d[a1] / (d[a1] + d[a2])
    d["area"] = d[a1] + d[a2]
    return d


def draw(t, mode, prim, rng):
    """Synthetic counts at load: binomial with the couple's real total."""
    a1, a2 = t[f"a1_r{prim}_all"].values, t[f"a2_r{prim}_all"].values
    with np.errstate(invalid="ignore", divide="ignore"):
        c = np.where((a1 > 0) & (a2 > 0), a1 / (a1 + a2), 0.5)
    p = {"equal": np.full(len(t), 0.5), "proportional": c, "planted": 0.5 + 0.25 * (c - 0.5)}[mode]
    d = t.copy()
    d["x"] = rng.binomial(d["n"].values.astype(int), p)
    d["y"] = d["n"] - d["x"]
    return d


def rules(t, prim):
    """Rules 1 to 4 in order, with what each removes per group. Returns flags and counts."""
    r1 = ((t["x"] >= 1) & (t["y"] >= 1)).values
    r2 = ~t["same_pair"].values
    r3 = t["all_named"].values
    r4 = ((t[f"a1_r{prim}_all"] > 0) & (t[f"a2_r{prim}_all"] > 0)).values
    counts = {}
    for g, m in (("newborn", t["core"].values), ("other", ~t["core"].values)):
        left = m.copy()
        row = {"couples_no_shared_cell_two_or_more_synapses": int(left.sum())}
        for nm, f in (("removed_by_rule_1_an_empty_copy", r1), ("removed_by_rule_2_same_pair", r2),
                      ("removed_by_rule_3_unnamed_cell", r3), ("removed_by_rule_4_no_contact_on_a_side", r4)):
            row[nm] = int((left & ~f).sum())
            left &= f
        row["primary"] = int(left.sum())
        counts[g] = row
    return r1, r2, r3, r4, counts


# ------------------------------------------------------------------ one analysis
def analyse(tabs, infos, rng, label):
    """tabs: {animal: couple table with x and y (real or synthetic)}. Returns the full output without readings."""
    prim = {a: infos[a]["primary_reach_voxels"] for a in tabs}
    reaches = {a: infos[a]["reach_voxels"] for a in tabs}
    out = {"label": label, "animals": list(tabs), "couples_by_rule": {}, "gates_recomputed_on_these_counts": {}}
    prim_rows, all2_rows, reach_rows = [], [], {j: [] for j in range(1, 4)}
    for a, t in tabs.items():
        r1, r2, r3, r4, cnt = rules(t, prim[a])
        out["couples_by_rule"][a] = cnt
        tg = t.drop(columns=["x", "y"]).assign(rule1=r1)
        out["gates_recomputed_on_these_counts"][a] = {k: v for k, v in G.gate_stats(tg, infos[a]).items() if k in ("coverage", "reliability", "passes_all")}
        p = with_c(t[r1 & r2 & r3 & r4], f"a1_r{prim[a]}_all", f"a2_r{prim[a]}_all")
        o1, o2, e1, e2 = (p[f"{s}_r{prim[a]}_{h}"].values for s, h in (("a1", "odd"), ("a2", "odd"), ("a1", "even"), ("a2", "even")))
        with np.errstate(invalid="ignore", divide="ignore"):
            p["c_odd"], p["c_even"] = np.where((o1 > 0) & (o2 > 0), o1 / (o1 + o2), np.nan), np.where((e1 > 0) & (e2 > 0), e1 / (e1 + e2), np.nan)
        p["small"] = np.minimum(p[f"a1_r{prim[a]}_all"], p[f"a2_r{prim[a]}_all"])
        allc = np.r_[p[f"a1_r{prim[a]}_all"].values, p[f"a2_r{prim[a]}_all"].values]
        p["p5"] = float(np.percentile(allc, 5)) if len(allc) else 0.0
        prim_rows.append(p)
        all2_rows.append(with_c(t[r2 & r3 & r4], f"a1_r{prim[a]}_all", f"a2_r{prim[a]}_all"))
        for j in range(1, 4):
            r = reaches[a][j]
            r4j = ((t[f"a1_r{r}_all"] > 0) & (t[f"a2_r{r}_all"] > 0)).values
            q = with_c(t[r1 & r2 & r3 & r4j], f"a1_r{r}_all", f"a2_r{r}_all")
            reach_rows[j].append(q)
    P = pd.concat(prim_rows, ignore_index=True)
    A2 = pd.concat(all2_rows, ignore_index=True)
    classes = set(P["cluster"]) | set(A2["cluster"]) | {c for j in reach_rows for q in reach_rows[j] for c in q["cluster"]}
    bt = Boot(classes, rng)
    nb, ot = P[P["core"]], P[~P["core"]]

    b_n, b_o = b_stat(bt, nb), b_stat(bt, ot)
    g_n, g_o = gamma_stat(bt, nb), gamma_stat(bt, ot)
    out["primary"] = {"newborn": {"couples": int(len(nb)), "classes": int(nb["cluster"].nunique()), "synapses": int(nb["n"].sum()),
                                  "b": est(b_n), "gamma": est(g_n), "lean_of_c": lean_stat(nb)},
                      "other": {"couples": int(len(ot)), "classes": int(ot["cluster"].nunique()), "synapses": int(ot["n"].sum()),
                                "b": est(b_o), "gamma": est(g_o), "lean_of_c": lean_stat(ot)},
                      "classes_resampled": len(bt.names)}
    out["S1_raw_b_minus_gamma_description"] = est(b_n - g_n)
    out["S2_other"] = {"b": est(b_o), "gamma": est(g_o), "b_minus_gamma": est(b_o - g_o),
                       "contrast_b_minus_gamma_other_minus_newborn": est((b_o - g_o) - (b_n - g_n))}
    out["S3_raw_b_other_minus_newborn_description"] = est(b_o - b_n)
    # fault 1: spread of the centred c over the newborn primary couples, pooled, per resample
    nn_, cc_ = nb["n"].values.astype(float), nb["c"].values
    sc = bt.sums(nb, Sn=nn_, Snc=nn_ * cc_, Sncc=nn_ * cc_ * cc_)
    with np.errstate(invalid="ignore", divide="ignore"):
        s_c = np.sqrt((sc["Sncc"] - _safe(sc["Snc"] ** 2, sc["Sn"])).sum(1) / sc["Sn"].sum(1))
    mean_cc = float(np.sum(nn_ * cc_ * (1 - cc_)) / np.sum(nn_)) if len(nb) else float("nan")
    eq, ct = disp_stat(bt, nb)
    out["S4_newborn_dispersion"] = {"equal_split": est(eq), "split_in_proportion_to_contact": est(ct), "contact_minus_equal": est(ct - eq)}

    s5 = {}
    for j in range(1, 4):
        R = pd.concat(reach_rows[j], ignore_index=True)
        rn, ro = R[R["core"]], R[~R["core"]]
        s5[f"reach_{infos[next(iter(tabs))]['reach_nm'][j]:.0f}_nm"] = {
            "reach_voxels": {a: reaches[a][j] for a in tabs}, "couples": {"newborn": int(len(rn)), "other": int(len(ro))},
            "b_newborn": est(b_stat(bt, rn)), "b_other": est(b_stat(bt, ro)), "gamma_newborn": est(gamma_stat(bt, rn)), "gamma_other": est(gamma_stat(bt, ro))}
    au = P[(P["a1_auth"] > 0) & (P["a2_auth"] > 0)]
    au = with_c(au, "a1_auth", "a2_auth")
    an_, ao_ = au[au["core"]], au[~au["core"]]
    s5["authors_table_same_couples"] = {"couples": {"newborn": int(len(an_)), "other": int(len(ao_))},
                                        "b_newborn": est(b_stat(bt, an_)), "b_other": est(b_stat(bt, ao_)),
                                        "gamma_newborn": est(gamma_stat(bt, an_)), "gamma_other": est(gamma_stat(bt, ao_))}
    a2n, a2o = A2[A2["core"]], A2[~A2["core"]]
    s5["all_couples_including_an_empty_copy"] = {"couples": {"newborn": int(len(a2n)), "other": int(len(a2o))},
                                                 "b_newborn": est(b_stat(bt, a2n)), "b_other": est(b_stat(bt, a2o)),
                                                 "gamma_newborn": est(gamma_stat(bt, a2n)), "gamma_other": est(gamma_stat(bt, a2o))}
    big = P[P["small"] >= P["p5"]]
    bn_, bo_ = big[big["core"]], big[~big["core"]]
    s5["without_smaller_contact_below_5th_percentile"] = {"couples": {"newborn": int(len(bn_)), "other": int(len(bo_))},
                                                         "b_newborn": est(b_stat(bt, bn_)), "b_other": est(b_stat(bt, bo_))}
    cal = P[P["all_named_by_calibration"].values.astype(bool)]
    cn_, co_ = cal[cal["core"]], cal[~cal["core"]]
    s5["calibration_names_only"] = {"couples": {"newborn": int(len(cn_)), "other": int(len(co_))},
                                    "b_newborn": est(b_stat(bt, cn_)), "b_other": est(b_stat(bt, co_))}
    lev = np.zeros(len(P))
    for (a_, g_), idx in P.groupby(["animal", "core"]).groups.items():
        sub = P.loc[idx]
        cbar = np.average(sub["c"], weights=sub["n"])
        lev[P.index.get_indexer(idx)] = sub["n"].values * (sub["c"].values - cbar) ** 2
    keep = np.ones(len(P), bool)
    for a_ in P["animal"].unique():
        m_ = (P["animal"] == a_).values
        keep[m_] = lev[m_] <= np.quantile(lev[m_], 0.95)
    lv = P[keep]
    ln_, lo_ = lv[lv["core"]], lv[~lv["core"]]
    s5["without_top_5_percent_leverage"] = {"couples": {"newborn": int(len(ln_)), "other": int(len(lo_))},
                                            "b_newborn": est(b_stat(bt, ln_)), "b_other": est(b_stat(bt, lo_)),
                                            "note": "in each animal, couples with n (c - c_bar)^2 above its 95th percentile are left out, c_bar the n-weighted mean of the animal and group"}
    each, each_rows = {}, {}
    for a in tabs:
        Pa = P[P["animal"] == a]
        if len(Pa) == 0:
            each[a] = {"couples": 0}
            continue
        ba = Boot(set(Pa["cluster"]), rng)
        na, oa = Pa[Pa["core"]], Pa[~Pa["core"]]
        bna, boa = b_stat(ba, na), b_stat(ba, oa)
        gna, goa = gamma_stat(ba, na), gamma_stat(ba, oa)
        each[a] = {"couples": {"newborn": int(len(na)), "other": int(len(oa))}, "b_newborn": est(bna), "b_other": est(boa),
                   "gamma_newborn": est(gna), "gamma_other": est(goa), "b_newborn_minus_gamma_raw": est(bna - gna),
                   "b_other_minus_newborn_raw": est(boa - bna)}
        each_rows[a] = (bna, boa, gna)
    s5["each_animal_alone"] = each
    out["S5_robustness"] = s5

    s6 = {}
    for g, d, bv in (("newborn", nb, b_n), ("other", ot, b_o)):
        h = d[np.isfinite(d["c_odd"]) & np.isfinite(d["c_even"])]
        r = wcorr_stat(bt, h, h["c_odd"].values, h["c_even"].values)
        lam_lo = 2 * r / (1 + r)
        ha = d[(d["a1_auth"] > 0) & (d["a2_auth"] > 0)]
        ca = (ha["a1_auth"] / (ha["a1_auth"] + ha["a2_auth"])).values
        ra = wcorr_stat(bt, ha, ha["c"].values, ca)
        lam_up = ra ** 2
        rp = float(np.corrcoef(h["c_odd"].values, h["c_even"].values)[0, 1]) if len(h) >= 3 else float("nan")
        lam_plain = 2 * rp / (1 + rp)
        with np.errstate(invalid="ignore", divide="ignore"):
            s6[g] = {"couples_with_both_halves": int(len(h)), "couples_with_authors_contact": int(len(ha)),
                     "reliability_odd_even": est(lam_lo), "b_over_reliability_odd_even": est(bv / lam_lo),
                     "reliability_upper_bound_from_authors_table": est(lam_up), "b_over_reliability_upper_bound": est(bv / lam_up),
                     "reliability_odd_even_plain_pearson_as_the_gate_description": lam_plain,
                     "b_over_plain_reliability_description": float(bv[0] / lam_plain),
                     "note": "the reliabilities used here are n-weighted and centred in each animal, as the slope b is. The gate uses the plain Pearson correlation, given beside them"}
    out["S6_corrected_for_attenuation"] = s6
    # fault 1: each animal's error bounds of c among its newborn primary couples (point values)
    bounds = {}
    for a in tabs:
        d = nb[nb["animal"] == a]
        if len(d) < 3:
            bounds[a] = None
            continue
        sca = float(np.sqrt(np.average((d["c"] - np.average(d["c"], weights=d["n"])) ** 2, weights=d["n"])))
        h = d[np.isfinite(d["c_odd"]) & np.isfinite(d["c_even"])]
        r = wcorr_stat(bt, h, h["c_odd"].values, h["c_even"].values)[0]
        lam = 2 * r / (1 + r)
        ha = d[(d["a1_auth"] > 0) & (d["a2_auth"] > 0)]
        ra = wcorr_stat(bt, ha, ha["c"].values, (ha["a1_auth"] / (ha["a1_auth"] + ha["a2_auth"])).values)[0]
        bounds[a] = {"sd_of_c_n_weighted": sca, "error_sd_odd_even": float(sca * np.sqrt(max(1 - lam, 0))),
                     "error_sd_upper_bound_authors_table": float(sca * np.sqrt(max(1 - ra ** 2, 0)))}
    out["error_bounds_by_animal"] = bounds
    return out, {"b_newborn": b_n, "b_other": b_o, "gamma_newborn": g_n, "gamma_other": g_o, "s_c": s_c, "mean_cc": mean_cc, "each": each_rows}


def scaled(out, rows, bn_bench, bo_bench, by_animal=None):
    """S1, S2 and S3 on b divided by its group's benchmark from the proportional rehearsal (versions 2 and 3)."""
    rn, ro = rows["b_newborn"] / bn_bench, rows["b_other"] / bo_bench
    gn, go = rows["gamma_newborn"], rows["gamma_other"]
    out["S1_newborn_b_over_B1_minus_gamma"] = est(rn - gn)
    out["S3_b_over_benchmark_other_minus_newborn"] = est(ro - rn)
    out["benchmark_scaled"] = {"benchmark_newborn_B1": bn_bench, "benchmark_other": bo_bench,
                               "b_newborn_over_benchmark": est(rn), "b_other_over_benchmark": est(ro),
                               "S3_scaled_other_minus_newborn": est(ro - rn),
                               "S2_scaled_other": {"b_over_benchmark": est(ro), "gamma": est(go), "b_over_benchmark_minus_gamma": est(ro - go)},
                               "S1_scaled_newborn_b_over_benchmark_minus_gamma": est(rn - gn),
                               "S2_scaled_contrast_other_minus_newborn_description": est((ro - go) - (rn - gn)),
                               "note": "S1 and S3 are read on these values. S2 and its contrast are description. Raw values are description. gamma is computed on couples chosen by rule 1."}
    if by_animal is not None:
        ea = out["S5_robustness"]["each_animal_alone"]
        for a, (bna, boa, gna) in rows["each"].items():
            bb = by_animal.get(a)
            if bb is None or a not in ea or not isinstance(ea[a].get("couples"), dict):
                continue
            ea[a]["benchmarks_of_this_animal"] = {"newborn": bb[0], "other": bb[1]}
            ea[a]["S3_b_over_benchmark_other_minus_newborn"] = est(boa / bb[1] - bna / bb[0])
            ea[a]["S1_b_over_benchmark_minus_gamma"] = est(bna / bb[0] - gna)


def sigma_c1(out, rows, b1):
    """Fault 1. The sd of shared error in c at which the claim "less than half" would just fail."""
    U = out["primary"]["newborn"]["b"]["interval"][1]
    q = 1 - 2 * U / b1 if np.isfinite(U) else float("nan")
    res = {"U_upper_limit_of_b": U, "B1": b1, "s_c_n_weighted_centred": est(rows["s_c"]), "mean_c_one_minus_c_n_weighted": rows["mean_cc"]}
    if not np.isfinite(q) or q <= 0:
        res.update({"sigma_C1": None, "per_side": None, "note": "2U/B1 >= 1, so there is no such error"})
    else:
        sig = rows["s_c"] * np.sqrt(q)
        side = sig / (np.sqrt(2) * rows["mean_cc"])
        res.update({"sigma_C1": est(sig), "per_side_relative_error": est(side),
                    "note": "the interval resamples s_c with U fixed"})
    out["sigma_C1"] = res
    out["sigma_C1"]["error_bounds_by_animal"] = out.get("error_bounds_by_animal")


def reading(out, b1, n_pass):
    iv_ = out["primary"]["newborn"]["b"]["interval"]
    c1 = bool(np.isfinite(iv_[1]) and iv_[1] < b1 / 2)
    c2 = bool(np.isfinite(iv_[0]) and iv_[0] > 0)
    below0 = bool(np.isfinite(iv_[1]) and iv_[1] < 0)
    if c1 and c2:
        key = "follows_weakly"
    elif c1 and below0:
        key = "fewer_on_more_contact"
    elif c1:
        key = "not_shown_half_excluded"
    elif c2:
        key = "follows_half_not_excluded"
    else:
        key = "cannot_tell"
    pool_ok = n_pass >= 3
    final = key if pool_ok else "uninformative"

    def text(k):
        if k != "follows_weakly":
            return READINGS[k]
        sg = out["sigma_C1"]
        return READINGS[k].format(sigma=f"{sg['sigma_C1']['value']:.3f}", pct=f"{100 * sg['per_side_relative_error']['value']:.0f}")
    return {"B1": b1, "half_of_B1": b1 / 2, "C1_interval_below_half_B1": c1, "C2_interval_above_0": c2, "interval_below_0": below0,
            "animals_passing_gates": n_pass, "reading_key": final, "reading": text(final), "note": SHARED_ERROR,
            "reading_key_if_the_three_animal_rule_were_ignored": key, "reading_if_the_three_animal_rule_were_ignored": text(key)}


def write_once(dest, obj):
    if dest.exists():
        sys.exit(f"{dest} exists. It is not written again")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(obj, indent=1))
    print("wrote", dest, flush=True)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    if SYN is not None and SYN not in MODES:
        sys.exit(f"--synthetic takes one of {MODES}")
    if ONLY is not None and not OUT:
        sys.exit("--only needs --out")
    real = SYN is None and ONLY is None
    if real:
        frozen = check_freeze()
        dest = TEST_OUT
        if dest.exists():
            sys.exit(f"{dest} exists. It is not written again")
        for need in NEEDED_IN_FREEZE:
            if need not in frozen:
                sys.exit(f"{need} is not in the freeze record")
        bj = json.loads(BENCH.read_text())
        B1, B1o, BA = bj["B1"], bj["B1_other"], bj["benchmarks_by_animal"]
    elif SYN is not None:
        dests = [V3 / f"rehearsal_{SYN}_full_output_seed0.json", V3 / f"rehearsal_{SYN}.json"]
        for d in dests:
            if d.exists():
                sys.exit(f"{d} exists. It is not written again")
        if SYN != "proportional":
            if not BENCH.exists():
                sys.exit("run --synthetic proportional first: it gives the benchmarks")
            bj = json.loads(BENCH.read_text())
            B1, B1o, BA = bj["B1"], bj["B1_other"], bj["benchmarks_by_animal"]
    else:
        dest = pathlib.Path(OUT)
        if dest.exists():
            sys.exit(f"{dest} exists. It is not written again")

    gates = json.loads(GATES.read_text())
    if ONLY:
        pool = [ONLY]
        n_pass = 1
    else:
        pool = gates["passing_test_animals"]
        n_pass = len(pool)
        if n_pass == 0:
            pool = []
    core = D.newborn_core(1)
    tabs, infos = {}, {}
    for a in (pool if pool else L.TEST):
        tabs[a], infos[a] = L.couples(a, core, drop_split=SYN is not None)
    if not pool:          # no animal passes: the reading is uninformative, but every stage still runs on all five
        pool = list(L.TEST)
    tabs = {a: tabs[a] for a in pool}
    label = "Amendment 5" + (f", rehearsal with synthetic counts ({SYN})" if SYN else (f", one animal with real counts: {ONLY} (exploratory)" if ONLY else ", the test"))
    meta = {"pool": pool, "passing_test_animals_from_gates_json": gates["passing_test_animals"],
            "measure": {a: {k: infos[a][k] for k in ("voxel_nm", "section_nm", "reach_nm", "reach_voxels")} for a in pool},
            "names": {a: {k: infos[a]["names"][k] for k in ("from_calibration", "added_by_the_rule")} for a in pool}}

    if SYN is None:
        rng = np.random.default_rng([2026, 11, 30, 5])
        out, rows = analyse(tabs, infos, rng, label)
        if ONLY:
            # B1 of this animal alone, by the plan's recipe (200 draws in proportion to contact)
            br = np.random.default_rng([2026, 11, 30, 50])
            bs, bso = [], []
            for _ in range(200):
                dt = {a: draw(tabs[a].drop(columns=["x", "y"]), "proportional", infos[a]["primary_reach_voxels"], br) for a in tabs}
                o, rw = analyse(dt, infos, br, "B1 draw")
                bs.append(rw["b_newborn"][0]); bso.append(rw["b_other"][0])
            B1, B1o = float(np.mean(bs)), float(np.mean(bso))
            BA = {ONLY: [B1, B1o]}
            meta["B1_note"] = "both benchmarks for this animal alone, from 200 draws in proportion to contact"
        else:
            g_now = out["gates_recomputed_on_these_counts"]
            for a in pool:
                for k in ("coverage", "reliability"):
                    if abs(g_now[a][k] - gates["animals"][a][k]) > 1e-12:
                        sys.exit(f"gate {k} of {a} differs from gates.json")
        scaled(out, rows, B1, B1o, BA)
        sigma_c1(out, rows, B1)
        out["reading"] = reading(out, B1, n_pass)
        out.update(meta)
        out["seconds"] = round(time.time() - t0, 1)
        out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
        write_once(dest, out)
        return

    # synthetic rehearsal: every stage for every seed
    per_seed, seed0, all_rows = [], None, []
    for s in range(SEEDS):
        rng = np.random.default_rng([2026, 11, 30, 100, s])
        dt = {a: draw(tabs[a], SYN, infos[a]["primary_reach_voxels"], rng) for a in tabs}
        out, rows = analyse(dt, infos, rng, label + f", seed {s}")
        per_seed.append(out)
        all_rows.append(rows)
        if s == 0:
            seed0 = out
        if s % 20 == 0:
            print(f"seed {s} done, {time.time() - t0:.0f} s", flush=True)
    bn = np.array([o["primary"]["newborn"]["b"]["value"] for o in per_seed])
    bo = np.array([o["primary"]["other"]["b"]["value"] for o in per_seed])
    if SYN == "proportional":
        B1, B1o = float(np.mean(bn)), float(np.mean(bo))
        BA = {}
        for a in pool:
            vn = [o["S5_robustness"]["each_animal_alone"][a]["b_newborn"]["value"] for o in per_seed if isinstance(o["S5_robustness"]["each_animal_alone"][a].get("couples"), dict)]
            vo = [o["S5_robustness"]["each_animal_alone"][a]["b_other"]["value"] for o in per_seed if isinstance(o["S5_robustness"]["each_animal_alone"][a].get("couples"), dict)]
            BA[a] = [float(np.nanmean(vn)), float(np.nanmean(vo))]
    for o, rw in zip(per_seed, all_rows):
        scaled(o, rw, B1, B1o, BA)
        sigma_c1(o, rw, B1)
    reads = [reading(o, B1, n_pass) for o in per_seed]
    seed0["reading"] = reads[0]
    seed0.update(meta)
    seed0["seconds"] = round(time.time() - t0, 1)
    seed0["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    write_once(dests[0], seed0)
    keys = list(READINGS)
    summ = {"label": label + ", summary over seeds", "mode": SYN, "seeds": SEEDS, "pool": pool,
            "b_newborn": {"mean": float(np.mean(bn)), "sd": float(np.std(bn))}, "b_other": {"mean": float(np.mean(bo)), "sd": float(np.std(bo))},
            "gamma_newborn_mean": float(np.mean([o["primary"]["newborn"]["gamma"]["value"] for o in per_seed])),
            "b_newborn_interval_width_mean": float(np.mean([np.diff(o["primary"]["newborn"]["b"]["interval"])[0] for o in per_seed])),
            "share_C1": float(np.mean([r["C1_interval_below_half_B1"] for r in reads])),
            "share_C2": float(np.mean([r["C2_interval_above_0"] for r in reads])),
            "share_of_seeds_per_reading": {k: float(np.mean([r["reading_key"] == k for r in reads])) for k in keys},
            "share_of_seeds_per_reading_if_three_animal_rule_ignored": {k: float(np.mean([r["reading_key_if_the_three_animal_rule_were_ignored"] == k for r in reads])) for k in keys},
            "share_of_seeds_per_reading_in_the_keys_of_version_2": {v: float(np.mean([AS_IN_V2[r["reading_key"]] == v for r in reads])) for v in sorted(set(AS_IN_V2.values()))},
            "S1_scaled_mean": float(np.mean([o["S1_newborn_b_over_B1_minus_gamma"]["value"] for o in per_seed])),
            "S1_raw_mean": float(np.mean([o["S1_raw_b_minus_gamma_description"]["value"] for o in per_seed])),
            "sigma_C1_mean_when_defined": float(np.mean([o["sigma_C1"]["sigma_C1"]["value"] for o in per_seed if o["sigma_C1"]["sigma_C1"]])) if any(o["sigma_C1"]["sigma_C1"] for o in per_seed) else None,
            "share_of_seeds_with_sigma_C1_defined": float(np.mean([bool(o["sigma_C1"]["sigma_C1"]) for o in per_seed])),
            "S3_mean": float(np.mean([o["S3_raw_b_other_minus_newborn_description"]["value"] for o in per_seed])),
            "S3_share_interval_excludes_0": float(np.mean([(o["S3_raw_b_other_minus_newborn_description"]["interval"][0] > 0) or (o["S3_raw_b_other_minus_newborn_description"]["interval"][1] < 0) for o in per_seed])),
            "S4_contact_minus_equal_mean": float(np.mean([o["S4_newborn_dispersion"]["contact_minus_equal"]["value"] for o in per_seed])),
            "S3_scaled_mean": float(np.mean([o["benchmark_scaled"]["S3_scaled_other_minus_newborn"]["value"] for o in per_seed])),
            "S3_scaled_share_interval_excludes_0": float(np.mean([(o["benchmark_scaled"]["S3_scaled_other_minus_newborn"]["interval"][0] > 0) or (o["benchmark_scaled"]["S3_scaled_other_minus_newborn"]["interval"][1] < 0) for o in per_seed])),
            "S2_contrast_mean": float(np.mean([o["S2_other"]["contrast_b_minus_gamma_other_minus_newborn"]["value"] for o in per_seed])),
            "S2_contrast_scaled_mean": float(np.mean([o["benchmark_scaled"]["S2_scaled_contrast_other_minus_newborn_description"]["value"] for o in per_seed])),
            "S2_contrast_scaled_share_interval_excludes_0": float(np.mean([(o["benchmark_scaled"]["S2_scaled_contrast_other_minus_newborn_description"]["interval"][0] > 0) or (o["benchmark_scaled"]["S2_scaled_contrast_other_minus_newborn_description"]["interval"][1] < 0) for o in per_seed])),
            "gamma_other_mean": float(np.mean([o["primary"]["other"]["gamma"]["value"] for o in per_seed])),
            "B1_used": B1, "B1_other_used": B1o, "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    if SYN == "proportional":
        summ["B1"] = B1
        summ["B1_other"] = B1o
        summ["benchmarks_by_animal"] = BA
        summ["B1_note"] = "mean b of each group over the seeds, counts drawn with p = c, rules 1 to 4 applied. B1 is the newborn's"
    write_once(dests[1], summ)


if __name__ == "__main__":
    main()
