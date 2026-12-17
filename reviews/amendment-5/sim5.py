"""Review of Amendment 5. Synthetic counts only, over the real couples (real totals n) and real measured contact
of the five test animals. Real splits are never loaded: cm_load.couples(drop_split=True) drops x and y at once.

  sim5.py SCENARIO SEEDS OUTDIR
Scenarios
  bin_s{S}          binomial, p = 1/2 + S (c - 1/2)                      (S in 0, 0.25, 0.5, 1)
  und{W}_s{S}       underdispersed: mixture, with prob W a binomial draw, else stochastic rounding of n p
                    (exact mean n p, variance about W times binomial)
  err{L}_w{W}       shared error: true share c_t drawn from c_t | c_obs under classical Gaussian error with
                    reliability L (within animal and group, n-weighted), counts follow c_t fully
                    (p = c_t), analysed with the real measured c. W = 1 binomial, else underdispersed
  errh{L}_w{W}      as err, but counts follow c_t by half (p = 1/2 + (c_t - 1/2)/2)
  clu_w{W}          null (no following) with leans shared by class (sd 0.08) and by connection across animals (sd 0.08)
"""
import json, pathlib, sys, time
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
scen, seeds, outdir = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3])
sys.argv = ["c_test.py", "--synthetic", "equal"]      # only parsed at import; main() is never called
import c_test as T   # noqa
import cm_load as L  # noqa
from c5 import datasets as D  # noqa

B1 = json.loads((ROOT / "results/contact2/v2/rehearsal_proportional.json").read_text())["B1"]
core = D.newborn_core(1)
tabs, infos = {}, {}
for a in L.TEST:
    tabs[a], infos[a] = L.couples(a, core, drop_split=True)
    assert "x" not in tabs[a].columns and "y" not in tabs[a].columns


def cobs(t, a):
    r = infos[a]["primary_reach_voxels"]
    a1, a2 = t[f"a1_r{r}_all"].values, t[f"a2_r{r}_all"].values
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where((a1 > 0) & (a2 > 0), a1 / (a1 + a2), 0.5), (a1 > 0) & (a2 > 0)


def counts(n, p, w, rng):
    p = np.clip(p, 0, 1)
    b = rng.binomial(n, p)
    if w >= 1:
        return b
    np_ = n * p
    fl = np.floor(np_)
    r = fl + (rng.random(len(n)) < (np_ - fl))
    use_b = rng.random(len(n)) < w
    return np.where(use_b, b, r).astype(int)


def ctrue(t, a, lam, rng):
    c, ok = cobs(t, a)
    n = t["n"].values.astype(float)
    out = c.copy()
    for g in (True, False):
        m = ok & (t["core"].values == g)
        if m.sum() < 3:
            continue
        mu = np.average(c[m], weights=n[m])
        sd = np.sqrt(np.average((c[m] - mu) ** 2, weights=n[m]))
        out[m] = mu + lam * (c[m] - mu) + np.sqrt(lam * (1 - lam)) * sd * rng.standard_normal(m.sum())
    return np.clip(out, 0.01, 0.99)


rng0 = np.random.default_rng(12345)
lean_cls, lean_conn = {}, {}
res = []
t0 = time.time()
for s in range(seeds):
    rng = np.random.default_rng([555, s, sum(map(ord, scen))])
    dt = {}
    for a, t in tabs.items():
        n = t["n"].values.astype(int)
        c, ok = cobs(t, a)
        if scen.startswith("bin_s") or scen.startswith("und"):
            if scen.startswith("bin_s"):
                S, w = float(scen[5:]), 1.0
            else:
                w, S = scen[3:].split("_s"); w, S = float(w), float(S)
            p = 0.5 + S * (c - 0.5)
        elif scen.startswith("errh"):
            lam, w = scen[4:].split("_w"); lam, w = float(lam), float(w)
            p = 0.5 + 0.5 * (ctrue(t, a, lam, rng) - 0.5)
        elif scen.startswith("err"):
            lam, w = scen[3:].split("_w"); lam, w = float(lam), float(w)
            p = ctrue(t, a, lam, rng)
        elif scen.startswith("clu"):
            w = float(scen.split("_w")[1])
            cl = [lean_cls.setdefault(k, rng0.normal(0, 0.08)) for k in t["cluster"]]
            cn = [lean_conn.setdefault((pp, qq), rng0.normal(0, 0.08)) for pp, qq in zip(t["pre"], t["post"])]
            p = 0.5 + np.array(cl) + np.array(cn)
        x = counts(n, p, w, rng)
        d = t.copy(); d["x"] = x; d["y"] = n - x
        dt[a] = d
    out, rows = T.analyse(dt, infos, rng, scen)
    rd = T.reading(out, B1, 5)
    res.append({"b_n": float(rows["b_newborn"][0]), "b_o": float(rows["b_other"][0]),
                "iv_n": out["primary"]["newborn"]["b"]["interval"], "C1": rd["C1_interval_below_half_B1"],
                "C2": rd["C2_interval_above_0"], "key": rd["reading_key"],
                "S1": out["S1_newborn_b_minus_gamma"]["value"], "g_n": float(rows["gamma_newborn"][0]),
                "disp_eq": out["S4_newborn_dispersion"]["equal_split"]["value"],
                "S3iv": out["S3_b_other_minus_newborn"]["interval"]})
bn = np.array([r["b_n"] for r in res]); bo = np.array([r["b_o"] for r in res])
summ = {"scenario": scen, "seeds": seeds, "B1_file": B1, "b_n_mean": bn.mean(), "b_n_sd": bn.std(), "b_o_mean": bo.mean(), "b_o_sd": bo.std(),
        "iv_n_upper_mean": float(np.mean([r["iv_n"][1] for r in res])), "iv_n_width_mean": float(np.mean([r["iv_n"][1] - r["iv_n"][0] for r in res])),
        "share_C1": float(np.mean([r["C1"] for r in res])), "share_C2": float(np.mean([r["C2"] for r in res])),
        "share_iv_n_below_0": float(np.mean([r["iv_n"][1] < 0 for r in res])),
        "readings": {k: float(np.mean([r["key"] == k for r in res])) for k in T.READINGS},
        "S1_raw_mean": float(np.mean([r["S1"] for r in res])), "S1_scaled_mean": float(np.mean([r["b_n"] / B1 - r["g_n"] for r in res])),
        "gamma_n_mean": float(np.mean([r["g_n"] for r in res])), "disp_equal_newborn_mean": float(np.mean([r["disp_eq"] for r in res])),
        "seconds": round(time.time() - t0, 1)}
outdir.mkdir(parents=True, exist_ok=True)
(outdir / f"{scen}.json").write_text(json.dumps(summ, indent=1))
print(json.dumps(summ))
