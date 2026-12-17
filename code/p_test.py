"""Amendment 6. The test in the three-day Platynereis larva. The plan in force is AMENDMENT-6.md (the final text,
also AMENDMENT-6-final.md). Draft 1 is kept as p_test_draft1.py and draft 2 as p_test_draft2.py. Their rehearsals
are in results/platynereis/ and results/platynereis/v2/. This version only changes reading strings to the final
text, adds the named-set note to reading 3, and reads and writes results/platynereis/v3/.

  python -I code/p_test.py
        The test. Runs once. Needs frozen_amendment6.json with unchanged digests and
        results/platynereis/v3/gates.json. Writes results/platynereis/test.json and refuses to overwrite.
  python -I code/p_test.py --synthetic MODE --seeds 200 [--workers 4]
        Rehearsal on the real couples and totals, with every count replaced INSIDE the loader:
          coin            binomial split with p = 1/2;
          d06, d075       rounded normal split around n/2 with variance 0.6 n / 4 or 0.75 n / 4, clipped;
          typing_presence the review's matching model under chance. Every edge is Poisson with half the
                          couple total as mean, pairs fall into look-alike families of two within one
                          class and segment, and inside each family right cells are given to left cells
                          by the most similar presence of partners (sim_typing.py, k = 2, all pairs);
          typing_counts   the same, matching by synapse counts. In both typing modes the table lists
                          every ordered couple among paired cells, as the review's model does, because
                          the model puts synapses on couples that have none in the data;
          lopsided_null   coin split, then each cell keeps its synapses with a retention drawn per cell
                          and role (mean 0.83 overall, sd 0.10), as in sim_lopsided.py;
          lopsided_d062   the same after a split planted at 0.62.
        Every stage runs. Seed 0 is written in full in the format of the real output.

Measure, interval, chance test and verdict are those of code/c5/measure.py, unchanged, with the stage A
defaults (2,000 resamples, 2,000 chance draws). The cluster is the sending cell's type.
"""
import hashlib
import itertools
import json
import multiprocessing as mp
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import measure as M  # noqa: E402
from p5 import platy as P  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results/platynereis"
V3 = RES / "v3"
MODES = {"coin": 0, "d06": 1, "d075": 2, "typing_presence": 3, "typing_counts": 4, "lopsided_null": 5, "lopsided_d062": 6}
BAR = 0.80
MR = "more regular than chance"

R_STRONG = ("In the Platynereis larva, the left and right copies of connections between cells that the authors "
            "identified as counterparts are more alike than binomial chance, by more than a moderate typing step "
            "produced from pure chance in our models. A stronger typing step, or hand tracing reviewed type by type, "
            "could still produce this.")
R_WEAK = ("Not established beyond the typing risk. In the Platynereis larva, copies of connections between cells "
          "paired through the authors' cell types are more alike than binomial chance, but by no more than pairing "
          "through wiring-based types produced from pure chance in our models. This is not evidence that the "
          "regularity seen in C. elegans is present in an annelid.")
R_NOT_ESTABLISHED = ("Not established in this animal. The main set of couples is more regular than chance, but the "
                     "full set, which adds the pairs that the published graph left out, is not.")
R_NOT_DETECTED = "Not detected in this animal."
R_LESS = ("The two sides differ more than chance, as uneven tracing or real differences between the sides "
          "would make them.")
R_UNINFORMATIVE = "Uninformative."
POWER = ("The test had about even odds (43% to 56% in three sets of 200 simulations) at a dispersion near 0.8 "
         "with even tracing, and uneven tracing of single cells, which loose fragments make likely here, lowers that "
         "further (34% at a planted 0.62 in the rehearsal). So this does not show that the regularity is absent.")
G3_TYPING = ("Cells were paired through cell types that the authors defined partly by wiring, "
             "which can make the two sides look alike.")
G3_ANNOT = ("Each cell type, both sides together, was reviewed as a unit by the tracing team, "
            "which could make the sides alike.")
N_RECEIVER = ("The interval from resampling receiving types reaches 1, so the result may rest on a few "
              "receiving cells.")
N_CONTRAST = ("Couples whose connection is named among the main partners of a type are tighter than the others "
              "at matched totals, which points to the grouping into types.")
N_NAMED = ("Without the 31 named types the couples are not told apart from chance, so the result may rest on "
           "types whose pairing could have used wiring.")
N_GATE = "The count-unit gate was not run, because the authors' database could not be reached."
SHORT = {R_STRONG: "more regular, beyond a moderate typing step", R_WEAK: "more regular than chance, not beyond the typing risk",
         R_NOT_ESTABLISHED: "not established (main set only)", R_NOT_DETECTED: "not detected",
         R_LESS: "less regular than chance", R_UNINFORMATIVE: "uninformative"}


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def check_freeze():
    f = ROOT / "frozen_amendment6.json"
    if not f.exists():
        sys.exit("Amendment 6 is not frozen: frozen_amendment6.json is missing")
    want = json.loads(f.read_text())["files"]
    bad = [p for p, d in want.items() if not (ROOT / p).exists() or hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != d]
    if bad:
        sys.exit("frozen files have changed: " + ", ".join(bad))


# ---------------------------------------------------------------- synthetic counts (rehearsal only)

def _normal_split(n, d, rng):
    return np.clip(np.rint(rng.normal(n / 2.0, np.sqrt(d * n / 4.0))), 0, n).astype(int)


def _beta(mean, sd, size, rng):
    v = sd ** 2
    k = mean * (1 - mean) / v - 1
    return rng.beta(mean * k, (1 - mean) * k, size)


def _lopsided(n, rng, ctx, d):
    x0 = rng.binomial(n, 0.5) if d is None else _normal_split(n, d, rng)
    y0 = n - x0
    cells = sorted(ctx["mate"], key=int)
    ci = {c: k for k, c in enumerate(cells)}
    rp, rq = _beta(0.83 ** 0.5, 0.10, len(cells), rng), _beta(0.83 ** 0.5, 0.10, len(cells), rng)
    idx = lambda a: np.array([ci[c] for c in a])  # noqa: E731
    r1 = rp[idx(ctx["pre"])] * rq[idx(ctx["post"])]
    r2 = rp[idx(ctx["pre2"])] * rq[idx(ctx["post2"])]
    return rng.binomial(x0, r1), rng.binomial(y0, r2)


def _typing(n, rng, ctx, presence):
    """The review's matching model (sim_typing.py), applied to the couples of the table."""
    lefts, mate = ctx["lefts"], ctx["mate"]
    NP = len(lefts)
    pid = {c: k for k, c in enumerate(lefts)}
    for c in lefts:
        pid[mate[c]] = pid[c]
    p_ = np.array([pid[c] for c in ctx["pre"]])
    q_ = np.array([pid[c] for c in ctx["post"]])
    o_ = (ctx["orientation"] == "cross").astype(int)
    T = np.zeros((2, NP, NP))
    for p, q, o, nn in zip(p_, q_, o_, n):
        if o == 0 and p == q:
            continue
        T[o, p, q] = nn
    groups = {}
    for k, c in enumerate(lefts):
        groups.setdefault((ctx["pair_class"][c], ctx["pair_segment"][c]), []).append(k)
    fam = []
    for g in groups.values():
        g = list(rng.permutation(g))
        nf = len(g) // 2 * 2
        fam += [[int(g[i]), int(g[i + 1])] for i in range(0, nf, 2)] + [[int(v)] for v in g[nf:]]
    A = T / 2.0
    for F in fam:
        for G in fam:
            for o in (0, 1):
                blk = A[o][np.ix_(F, G)]
                if F is G and o == 0 and len(F) > 1:
                    off = ~np.eye(len(F), dtype=bool)
                    nb = np.full_like(blk, blk[off].mean())
                    np.fill_diagonal(nb, 0.0)
                else:
                    nb = np.full_like(blk, blk.mean())
                A[o][np.ix_(F, G)] = nb
    Lm = np.zeros((2 * NP, 2 * NP))
    Lm[:NP, :NP] = A[0]
    Lm[NP:, NP:] = A[0]
    Lm[:NP, NP:] = A[1]
    Lm[NP:, :NP] = A[1]
    C = rng.poisson(Lm)
    m = list(range(NP, 2 * NP))

    def cost(p, r):
        R = np.asarray(m)
        mirror = np.concatenate([R, np.arange(NP)])
        a = np.concatenate([C[p, :], C[:, p]])
        b = np.concatenate([C[r, mirror], C[mirror, r]])
        if presence:
            a, b = a >= 1, b >= 1
            u = (a | b).sum()
            return 1.0 - ((a & b).sum() / u if u else 1.0)
        return float(((a - b) ** 2).sum())

    for _ in range(3):
        for F in fam:
            if len(F) < 2:
                continue
            rc = [m[p] for p in F]
            best, bc = None, None
            for perm in itertools.permutations(rc):
                c = sum(cost(p, r) for p, r in zip(F, perm))
                if bc is None or c < bc:
                    best, bc = perm, c
            for p, r in zip(F, best):
                m[p] = r
    mm = np.asarray(m)
    x = np.where(o_ == 0, C[p_, q_], C[p_, mm[q_]])
    y = np.where(o_ == 0, C[mm[p_], mm[q_]], C[mm[p_], q_])
    return x, y


def synthetic(mode):
    if mode == "coin":
        return lambda n, rng, ctx: rng.binomial(n, 0.5)
    if mode in ("d06", "d075"):
        d = 0.6 if mode == "d06" else 0.75
        return lambda n, rng, ctx: _normal_split(n, d, rng)
    if mode == "typing_presence":
        return lambda n, rng, ctx: _typing(n, rng, ctx, True)
    if mode == "typing_counts":
        return lambda n, rng, ctx: _typing(n, rng, ctx, False)
    if mode == "lopsided_null":
        return lambda n, rng, ctx: _lopsided(n, rng, ctx, None)
    if mode == "lopsided_d062":
        return lambda n, rng, ctx: _lopsided(n, rng, ctx, 0.62)
    raise ValueError(mode)


# ---------------------------------------------------------------- analysis

def gs(u, rng, lo=2, hi=10 ** 9, classes=False, cluster="cluster", strata=None):
    return M.group_stats(u["x"].values, u["y"].values, u[cluster].values, rng, lo=lo, hi=hi, classes=classes,
                         strata=None if strata is None else u[strata].values)


def grp(u):
    return {"x": u["x"].values, "y": u["y"].values, "cluster": u["cluster"].values}


def bar_met(g):
    return g.get("verdict") == MR and g["interval"][1] < BAR


def cell_totals(u):
    """Descriptive diagnostic after the test. Every paired cell's synapses over the couples of the set,
    and the dispersion of the split of each pair's two cell totals against binomial chance."""
    mate = P.partners()[0]
    info = P.partners()[1]
    tot = {}
    for pre, post, x, y in zip(u["pre"].values, u["post"].values, u["x"].values, u["y"].values):
        for c, v in ((pre, x), (post, x), (mate[pre], y), (mate[post], y)):
            tot[c] = tot.get(c, 0) + int(v)
    L = [c for c in tot if info[c]["side"] == "L"]
    xs = np.array([tot.get(c, 0) for c in L], float)
    ns = xs + np.array([tot.get(mate[c], 0) for c in L], float)
    s = ns >= 2
    if s.sum() < 20:
        return {"pairs": int(s.sum())}
    p = M.share(xs[s], ns[s])
    return {"pairs": int(s.sum()), "share_left": p, "dispersion_of_cell_totals": M.dispersion(xs[s], ns[s], p)}


def set_report(u, rng, classes=True):
    r = {"sender_type_clusters": gs(u, rng, classes=classes)}
    rr = gs(u, rng, cluster="post_type")
    r["receiver_type_clusters"] = {k: rr[k] for k in ("n_couples", "n_clusters", "interval", "verdict") if k in rr}
    r["second_bar_met"] = bar_met(r["sender_type_clusters"])
    return r


def reading(main, full, desc, gates):
    st = gates.get("structure", {}).get("result")
    cu = gates.get("count_unit", {}).get("result", "not run")
    notes = []
    if st != "passes" or (cu or "").startswith("fails"):
        return {"reading": R_UNINFORMATIVE, "short": SHORT[R_UNINFORMATIVE], "why": f"structure gate {st}, count-unit gate {cu}", "notes": notes}
    if cu == "not run":
        notes.append(N_GATE)
    m, f = main["sender_type_clusters"], full["sender_type_clusters"]
    if m["verdict"] == "less regular than chance":
        r = R_LESS
    elif m["verdict"] == MR and f["verdict"] == MR:
        r = R_STRONG if (main["second_bar_met"] and full["second_bar_met"]) else R_WEAK
        notes += [G3_TYPING, G3_ANNOT]
        if main["receiver_type_clusters"].get("interval", [0, 0])[1] >= 1:
            notes.append(N_RECEIVER)
        if desc["listed_against_unlisted_matched_totals"].get("verdict") == "b tighter than a":
            notes.append(N_CONTRAST)
        if desc["named_set_without_listed_types"].get("verdict") != MR:
            notes.append(N_NAMED)
    elif m["verdict"] == MR:
        r = R_NOT_ESTABLISHED
        notes += [G3_TYPING, G3_ANNOT]
    else:
        r = R_NOT_DETECTED
        notes.append(POWER)
        p = desc["share_of_first_copy_all_couples"]
        if not 0.40 <= p <= 0.60:
            notes.append(f"The first copies hold a share of {p:.2f} of the synapses, outside 0.40 to 0.60, "
                         "which points to one side traced more fully.")
    return {"reading": r, "short": SHORT[r], "notes": notes}


def analyse(t, rng, gates):
    t = t[~t["shared_cell"] & ~t["autapse"]]
    u = t[t["in_main"]]
    out = {"main_set": set_report(u, rng), "full_set": set_report(t, rng, classes=False)}
    unl, lst = u[~u["g2_listed"]], u[u["g2_listed"]]
    d = {"published_earlier_same_reconstruction": gs(u[u["published_earlier"]], rng),
         "named_set_without_listed_types": gs(u[~u["named_left_out"]], rng),
         "without_couples_listed_as_main_partners": gs(unl, rng),
         "listed_against_unlisted_matched_totals": M.contrast(grp(unl), grp(lst), rng, match_totals=True),
         "total_2_to_4": gs(u, rng, lo=2, hi=4), "total_5_up": gs(u, rng, lo=5),
         "episphere": gs(u[u["region"] == "episphere"], rng), "trunk": gs(u[u["region"] == "trunk"], rng),
         "between_episphere_and_trunk": gs(u[u["region"] == "between"], rng),
         "share_by_orientation": gs(u, rng, strata="orientation"),
         "without_couples_between_the_two_cells_of_one_pair": gs(u[~u["within_pair"]], rng),
         "two_sided_evenness": M.two_sided_evenness(u["x"].values, u["y"].values, u["cluster"].values, rng)}
    x, n = u["x"].values.astype(float), (u["x"] + u["y"]).values.astype(float)
    d["share_of_first_copy_all_couples"] = M.share(x[n >= 1], n[n >= 1])
    d["sides_evenly_complete"] = bool(0.40 <= d["share_of_first_copy_all_couples"] <= 0.60)
    d["diagnostic_cell_totals_main_set"] = cell_totals(u)
    out["descriptive"] = d
    out["reading"] = reading(out["main_set"], out["full_set"], d, gates)
    return out


def load_gates():
    f = V3 / "gates.json"
    return json.loads(f.read_text()) if f.exists() else None


# ---------------------------------------------------------------- rehearsal

def one_seed(job):
    mode, seed, gates = job
    k = MODES[mode]
    split_rng = np.random.default_rng([2026, 11, 30, 62, k, seed, 0])
    rng = np.random.default_rng([2026, 11, 30, 62, k, seed, 1])
    t, meta = P.couples(synthetic=synthetic(mode), rng=split_rng, all_couples=mode.startswith("typing"))
    v = t[~t["autapse"] & t["in_main"]]
    xx, nn = v["x"].values.astype(float), (v["x"] + v["y"]).values.astype(float)
    s = nn >= 2
    planted = float(((xx[s] - nn[s] / 2) ** 2).sum() / (nn[s] / 4).sum())     # synthetic counts only
    t0 = time.time()
    out = analyse(t, rng, gates)
    out["seconds"] = round(time.time() - t0, 2)
    out["synthetic"] = {"mode": mode, "seed": seed, "main_set_dispersion_against_one_half": planted}
    out["structure"] = {"pairs": meta["pairs"], "cells_left_out": meta["cells_left_out"]}
    return out


def rehearse(mode, seeds, workers):
    V3.mkdir(parents=True, exist_ok=True)
    full = V3 / f"rehearsal_{mode}_full_output_seed0.json"
    summ = V3 / f"rehearsal_{mode}.json"
    for f in (full, summ):
        if f.exists():
            sys.exit(f"{f} exists. Delete it to rehearse again")
    gates = load_gates()
    if gates is None:
        sys.exit("results/platynereis/v3/gates.json is missing. Run code/p_gates.py first")
    t0 = time.time()
    jobs = [(mode, s, gates) for s in range(seeds)]
    if workers > 1:
        with mp.get_context("fork").Pool(workers) as pool:
            res = pool.map(one_seed, jobs, chunksize=1)
    else:
        res = [one_seed(j) for j in jobs]
    r0 = dict(res[0])
    r0["rehearsal"] = True
    r0["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    full.write_text(json.dumps(r0, indent=1))

    def frac(fn):
        vals = [fn(r) for r in res]
        return {str(v): vals.count(v) / len(vals) for v in sorted(set(vals), key=str)}

    def disp(g):
        return [x["dispersion"] for x in g if "dispersion" in x]

    summary = {"mode": mode, "seeds": seeds, "workers": workers, "seconds_wall": round(time.time() - t0, 1),
               "seconds_per_seed_mean": float(np.mean([r["seconds"] for r in res])),
               "main_set_dispersion_against_one_half_mean": float(np.mean([r["synthetic"]["main_set_dispersion_against_one_half"] for r in res])),
               "readings": frac(lambda r: r["reading"]["short"]),
               "notes_receiver_interval_reaches_1": float(np.mean([N_RECEIVER in r["reading"]["notes"] for r in res])),
               "notes_listed_tighter": float(np.mean([N_CONTRAST in r["reading"]["notes"] for r in res])),
               "notes_named_set_not_regular": float(np.mean([N_NAMED in r["reading"]["notes"] for r in res])),
               "gates_used": {"structure": gates["structure"]["result"], "count_unit": gates["count_unit"]["result"]}}
    for s_ in ("main_set", "full_set"):
        g = [r[s_]["sender_type_clusters"] for r in res]
        summary[s_] = {"verdicts": frac(lambda r, s_=s_: r[s_]["sender_type_clusters"]["verdict"]),
                       "second_bar_met": float(np.mean([r[s_]["second_bar_met"] for r in res])),
                       "receiver_interval_below_1": float(np.mean([r[s_]["receiver_type_clusters"].get("interval", [9, 9])[1] < 1 for r in res])),
                       "dispersion_mean": float(np.mean(disp(g))), "dispersion_sd": float(np.std(disp(g))),
                       "interval_upper_mean": float(np.mean([x["interval"][1] for x in g if "interval" in x])),
                       "n_couples_seed0": int(g[0]["n_couples"])}
    summary["both_sets_more_regular"] = float(np.mean([r["main_set"]["sender_type_clusters"]["verdict"] == MR and r["full_set"]["sender_type_clusters"]["verdict"] == MR for r in res]))
    summary["both_sets_second_bar"] = float(np.mean([r["main_set"]["second_bar_met"] and r["full_set"]["second_bar_met"] for r in res]))
    summary["descriptive"] = {}
    for k in ("published_earlier_same_reconstruction", "named_set_without_listed_types", "without_couples_listed_as_main_partners",
              "total_2_to_4", "total_5_up", "episphere", "trunk", "share_by_orientation",
              "without_couples_between_the_two_cells_of_one_pair"):
        g = [r["descriptive"][k] for r in res]
        summary["descriptive"][k] = {"more_regular": float(np.mean([x.get("verdict") == MR for x in g])),
                                     "dispersion_mean": float(np.mean(disp(g))) if disp(g) else None,
                                     "n_couples_seed0": int(g[0]["n_couples"])}
    summary["descriptive"]["listed_against_unlisted_matched_totals"] = frac(lambda r: r["descriptive"]["listed_against_unlisted_matched_totals"]["verdict"])
    ev = [r["descriptive"]["two_sided_evenness"] for r in res]
    summary["descriptive"]["two_sided_evenness_ratio_mean"] = float(np.mean([e["ratio_to_chance"] for e in ev if "ratio_to_chance" in e]))
    ct = [r["descriptive"]["diagnostic_cell_totals_main_set"] for r in res]
    summary["descriptive"]["cell_totals_dispersion_mean"] = float(np.mean([c["dispersion_of_cell_totals"] for c in ct if "dispersion_of_cell_totals" in c]))
    summary["descriptive"]["share_of_first_copy_mean"] = float(np.mean([r["descriptive"]["share_of_first_copy_all_couples"] for r in res]))
    summ.write_text(json.dumps(summary, indent=1))
    print(mode, "wall", summary["seconds_wall"], "| readings", summary["readings"])
    print("  main", summary["main_set"]["verdicts"], "bar", summary["main_set"]["second_bar_met"], "| both sets MR", summary["both_sets_more_regular"], "both bar", summary["both_sets_second_bar"])


# ---------------------------------------------------------------- the test

def real_test():
    check_freeze()
    gates = load_gates()
    if gates is None:
        sys.exit("results/platynereis/v3/gates.json is missing. The gates run first")
    dest = RES / "test.json"
    if dest.exists():
        sys.exit(f"{dest} exists. The test has run. It is not run again")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 30, 6, 2])
    t, meta = P.couples()
    out = analyse(t, rng, gates)
    out["post_test_only"] = {"pairs_with_a_cell_absent_from_graph": P.absent_breakdown()}
    out["structure"] = {"pairs": meta["pairs"], "cells_left_out": meta["cells_left_out"], "inputs": meta["meta"]}
    out["gates"] = {"structure": gates["structure"]["result"], "count_unit": gates["count_unit"]["result"]}
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)


def main():
    mode = arg("--synthetic")
    if mode is None:
        if len(sys.argv) > 1:
            sys.exit("usage: p_test.py  |  p_test.py --synthetic MODE --seeds N [--workers K]")
        real_test()
        return
    if mode not in MODES:
        sys.exit("synthetic mode must be one of " + ", ".join(MODES))
    rehearse(mode, int(arg("--seeds", "200")), int(arg("--workers", "4")))


if __name__ == "__main__":
    main()
