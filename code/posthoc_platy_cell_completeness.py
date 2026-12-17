"""POST HOC, EXPLORATORY. Amendment 6 follow-up on the Platynereis larva, after the one-shot test.

The test (results/platynereis/test.json, frozen, read-only) gave "less regular than chance" in both sets
(dispersion 2.85) and a dispersion of 3.95 for the totals of a cell against its partner. This script was
written after that result was seen. The model below was chosen after the result was seen. A cell's totals
may themselves be wrong for the same reason its connections are (uneven tracing), so a model that gives each
cell its own size can absorb real differences as well as tracing differences.

Data. The main set of the test (couples whose two pairs both have both cells in the published graph), from
the frozen loader code/p5/platy.py, couples of the graph among paired cells. Sending and receiving totals of a
cell are all the synapses it sends or receives in the graph, to any cell.

Questions, fixed before the script was run.
  Q1. Where does the excess sit? Dispersion of cell totals, partner against partner, for the paired cells:
      sending totals and receiving totals separately (the protocol's dispersion with one shared share, pairs
      whose two totals sum to 2 or more). Description.
  Q2. A chance model that gives each cell its own size. For a couple (i to j against i' to j'), the expected
      share of the first copy is p = s_i r_j / (s_i r_j + s_i' r_j'), with s the sending and r the receiving
      total, each computed WITHOUT this couple's synapses (x is taken off s_i and r_j, y off s_i' and r_j').
      A pseudo-count of 0.5 is added to every leave-out total so that p never reaches 0 or 1. The protocol's
      dispersion with that p per couple, sum (x - n p)^2 / sum n p (1 - p), over couples of 2 or more, with the
      interval from 2,000 resamples of sending types. Also the two half models, p = s_i / (s_i + s_i') and
      p = r_j / (r_j + r_j').
  Q3. Is the full model level? Calibration by simulation, 500 draws. The truth is the full model with the
      factors of the real graph (all synapses, pseudo-count 0.5). Every couple keeps its total n (couples of
      1 included). Its split is drawn as Binomial(n, p_true) ("counts at chance"), or as a rounded normal around
      n p_true with variance 0.6 n p_true (1 - p_true), clipped to 0..n ("regular at 0.6"). Synapses of a cell
      that are not in any couple are held fixed. The cell totals, the leave-out shares and the dispersion are
      then recomputed exactly as for the real data. Reported, the middle 95% of the simulated dispersions and
      where the real value sits.
  Q4. The same (real value, interval, calibrated range) for totals 2 to 4, totals 5 or more, couples inside
      the episphere, and couples in the trunk.

Reading, fixed before the run, for the full model in Q2 against the "counts at chance" range of Q3, overall
and in each Q4 subset: "tighter than the model's chance" if the real value is below the range, "at the model's
chance" if inside it, "still looser" if above it.

  python -I code/posthoc_platy_cell_completeness.py   writes results/platynereis/posthoc/cell_completeness.json
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5 import measure as M  # noqa: E402
from p5 import platy as P  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "results/platynereis/posthoc/cell_completeness.json"
PSEUDO = 0.5
N_SIM, N_BOOT = 500, 2000


def dispersion_p(x, n, p):
    return float(((x - n * p) ** 2).sum() / (n * p * (1 - p)).sum())


def interval(x, n, p, cluster, rng):
    ids, inv = np.unique(cluster, return_inverse=True)
    k = len(ids)
    num, den = np.bincount(inv, (x - n * p) ** 2, k), np.bincount(inv, n * p * (1 - p), k)
    pick = rng.integers(0, k, size=(N_BOOT, k))
    b = num[pick].sum(axis=1) / den[pick].sum(axis=1)
    return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))], int(k)


def main():
    if OUT.exists():
        sys.exit(f"{OUT} exists. Not run again")
    t0 = time.time()
    mate, info, *_ = P.partners()
    edges = P.partners()[4]
    t, _ = P.couples()
    t = t[t["in_main"] & ~t["autapse"] & ~t["shared_cell"]].reset_index(drop=True)
    cells = sorted({c for e in edges for c in e}, key=int)
    ci = {c: k for k, c in enumerate(cells)}
    S = np.zeros(len(cells))
    R = np.zeros(len(cells))
    for (a, b), w in edges.items():
        S[ci[a]] += w
        R[ci[b]] += w
    pre1 = np.array([ci[c] for c in t["pre"]])
    post1 = np.array([ci[c] for c in t["post"]])
    pre2 = np.array([ci[mate[c]] for c in t["pre"]])
    post2 = np.array([ci[mate[c]] for c in t["post"]])
    x_real = t["x"].values.astype(float)
    y_real = t["y"].values.astype(float)
    n_all = x_real + y_real
    cluster = t["cluster"].values
    region = t["region"].values
    # synapses of each cell that lie outside every couple stay fixed in the simulation
    S_fix, R_fix = S.copy(), R.copy()
    np.subtract.at(S_fix, pre1, x_real)
    np.subtract.at(R_fix, post1, x_real)
    np.subtract.at(S_fix, pre2, y_real)
    np.subtract.at(R_fix, post2, y_real)

    def totals(x, y):
        s, r = S_fix.copy(), R_fix.copy()
        np.add.at(s, pre1, x)
        np.add.at(r, post1, x)
        np.add.at(s, pre2, y)
        np.add.at(r, post2, y)
        return s, r

    def shares(x, y, s, r):
        si, rj = s[pre1] - x + PSEUDO, r[post1] - x + PSEUDO
        si2, rj2 = s[pre2] - y + PSEUDO, r[post2] - y + PSEUDO
        full = si * rj / (si * rj + si2 * rj2)
        send = si / (si + si2)
        recv = rj / (rj + rj2)
        return full, send, recv

    sel2 = n_all >= 2
    subsets = {"all": sel2, "total_2_to_4": sel2 & (n_all <= 4), "total_5_up": n_all >= 5,
               "episphere": sel2 & (region == "episphere"), "trunk": sel2 & (region == "trunk")}
    rng = np.random.default_rng([2026, 11, 30, 7, 1])
    out = {"label": "POST HOC, EXPLORATORY",
           "caveats": ["This analysis was written after the one-shot test result was seen.",
                       "The model that gives each cell its own size was chosen after the result was seen.",
                       "A cell's totals may be wrong for the same reason its connections are, so the model can absorb real differences between the sides as well as differences of tracing."],
           "data": "main set of the test (couples among pairs wholly in the published graph), couples of 2 or more",
           "pseudo_count": PSEUDO}

    # Q1
    L = sorted([c for c in mate if info[c]["side"] == "L"], key=int)
    q1 = {}
    for nm, V in (("sending_totals", S), ("receiving_totals", R)):
        xs = np.array([V[ci[c]] if c in ci else 0 for c in L])
        ns = xs + np.array([V[ci[mate[c]]] if mate[c] in ci else 0 for c in L])
        s = ns >= 2
        p = M.share(xs[s], ns[s])
        q1[nm] = {"pairs": int(s.sum()), "share_left": p, "dispersion": M.dispersion(xs[s], ns[s], p)}
    out["Q1_cell_totals_partner_against_partner"] = q1

    # Q2 and Q4, real values
    s, r = totals(x_real, y_real)
    pf, ps, pr = shares(x_real, y_real, s, r)
    q2 = {}
    for name, sel in subsets.items():
        e = {"n_couples": int(sel.sum())}
        for mname, p in (("full_model", pf), ("sending_only", ps), ("receiving_only", pr)):
            d = dispersion_p(x_real[sel], n_all[sel], p[sel])
            iv, k = interval(x_real[sel], n_all[sel], p[sel], cluster[sel], rng)
            e[mname] = {"dispersion": d, "interval": iv, "n_clusters": k}
        e["protocol_one_share"] = M.dispersion(x_real[sel], n_all[sel], M.share(x_real[sel], n_all[sel]))
        q2[name] = e
    out["Q2_Q4_real"] = q2

    # Q3, calibration
    s_true, r_true = S + PSEUDO, R + PSEUDO
    p_true = s_true[pre1] * r_true[post1] / (s_true[pre1] * r_true[post1] + s_true[pre2] * r_true[post2])
    ni = n_all.astype(int)
    cal = {}
    for regime in ("counts_at_chance", "regular_at_0.6"):
        sims = {k: [] for k in subsets}
        for _ in range(N_SIM):
            if regime == "counts_at_chance":
                xs = rng.binomial(ni, p_true).astype(float)
            else:
                v = rng.normal(n_all * p_true, np.sqrt(0.6 * n_all * p_true * (1 - p_true)))
                xs = np.clip(np.rint(v), 0, n_all)
            ys = n_all - xs
            ss, rr = totals(xs, ys)
            pfs = shares(xs, ys, ss, rr)[0]
            for k, sel in subsets.items():
                sims[k].append(dispersion_p(xs[sel], n_all[sel], pfs[sel]))
        cal[regime] = {k: {"middle_95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
                           "median": float(np.median(v))} for k, v in sims.items()}
        if regime == "counts_at_chance":
            cal[regime]["_raw_for_rank"] = sims
    raw = cal["counts_at_chance"].pop("_raw_for_rank")
    out["Q3_calibration"] = cal
    reading = {}
    for k in subsets:
        real = q2[k]["full_model"]["dispersion"]
        lo, hi = cal["counts_at_chance"][k]["middle_95"]
        reading[k] = {"real_full_model": real, "calibrated_chance_range": [lo, hi],
                      "share_of_simulations_at_or_above_real": float(np.mean(np.asarray(raw[k]) >= real)),
                      "reading": "tighter than the model's chance" if real < lo else "still looser" if real > hi else "at the model's chance"}
    out["reading"] = reading
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(reading, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
