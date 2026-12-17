"""Exploratory, Dataset 6 only. Checks added after the first read of analysis.json, to interpret the
split by alternating blocks of 8 sections, which gave a much lower agreement than odd and even sections.

  1. Agreement of c between the two halves when sections are split in alternating blocks of B sections,
     B = 1 (odd/even), 2, 4, 8, 16, 32. Error that is independent from section to section gives the same
     agreement for every B. Real variation of contact along the sections gives agreement that falls as B grows.
  2. How many sections a contact occupies: per couple side, the number of sections with contact and the
     effective number (sum of lengths squared over sum of squared lengths).
  3. A check that the split-half estimate finds error when there is some: independent noise is put on every
     section's border length (log-normal, sd 0.3, 0.6, 1.0) and the true error sd of c is compared with the
     odd/even Spearman-Brown estimate.
  4. The difference of slope b (other minus newborn) on couples with a synapse on both copies, with
     presynaptic classes resampled jointly over both groups (2,000 resamples).

  .venv/bin/python -I code/contact_measure_extra.py     writes results/exploratory/contact_measure/extra.json
"""
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import contact_measure_analysis as A  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "results/exploratory/contact_measure"


def main():
    dest = OUT / "extra.json"
    if dest.exists():
        sys.exit(f"{dest} exists. It is not written again")
    t0 = time.time()
    rng = np.random.default_rng([2026, 11, 30, 7])
    t = pd.read_csv(OUT / "couples_dataset6.csv")
    pairs = np.load(OUT / "pass1_pairs.npz")
    # the names used by the analysis (same rule, same inputs)
    p1 = json.loads((OUT / "pass1_sections_and_marks.json").read_text())
    records = json.loads((ROOT / "data/raw/witvliet2021-github/Dataset6_synapses.json").read_text())
    cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
    names0 = {int(s): n for s, n in cal["names"].items()}
    from c5 import datasets as D
    edges = D.edges_witvliet(6)
    info = D._info({c for e in edges for c in e} | set(names0.values()) | {p for r in records for p in r["post"]})
    added, _ = A.name_cells(p1, records, names0, info)
    names = {**names0, **added}
    cc = A.Contact(pairs, A.PRIMARY, names)
    out = {"label": "Exploratory, Dataset 6 only. Checks on the split by blocks.", "primary_reach_voxels": A.PRIMARY}

    def side_dicts(df):
        return [cc.by.get(A.unordered(p, q), {}) for p, q in zip(df["pre"], df["post"])], \
               [cc.by.get(A.unordered(p, q), {}) for p, q in zip(df["m_pre"], df["m_post"])]

    # 1. block size
    res1 = {}
    for g in ("newborn", "other"):
        s = t[t["core"] == (g == "newborn")]
        d1, d2 = side_dicts(s)
        row = {}
        for B in (1, 2, 4, 8, 16, 32):
            ca, cb = [], []
            for x, y in zip(d1, d2):
                h = [[0.0, 0.0], [0.0, 0.0]]
                for z, v in x.items():
                    h[(z // B) % 2][0] += v
                for z, v in y.items():
                    h[(z // B) % 2][1] += v
                if min(h[0][0], h[0][1], h[1][0], h[1][1]) > 0:
                    ca.append(h[1][0] / sum(h[1])); cb.append(h[0][0] / sum(h[0]))
            ca, cb = np.array(ca), np.array(cb)
            r = float(np.corrcoef(ca, cb)[0, 1])
            row[f"B{B}"] = {"couples": int(len(ca)), "half_correlation": r, "spearman_brown": A.sb(r),
                            "error_sd_of_c_full_if_all_disagreement_were_error": float(np.std(ca - cb) / 2)}
        res1[g] = row
    out["agreement_by_block_size"] = res1

    # 2. sections per contact
    res2 = {}
    for g in ("newborn", "other"):
        s = t[t["core"] == (g == "newborn")]
        d1, d2 = side_dicts(s)
        nsec, neff, span = [], [], []
        for d in d1 + d2:
            v = np.array(list(d.values()))
            zs = np.array(list(d.keys()))
            if len(v) == 0:
                continue
            nsec.append(len(v)); neff.append(v.sum() ** 2 / (v ** 2).sum()); span.append(zs.max() - zs.min() + 1)
        res2[g] = {"sides": len(nsec), "sections_with_contact_median_and_quartiles": [float(np.percentile(nsec, q)) for q in (50, 25, 75)],
                   "effective_sections_median_and_quartiles": [float(np.percentile(neff, q)) for q in (50, 25, 75)],
                   "span_of_sections_median_and_quartiles": [float(np.percentile(span, q)) for q in (50, 25, 75)]}
    out["sections_per_contact"] = res2

    # 3. injected noise
    res3 = {}
    s = t
    d1, d2 = side_dicts(s)
    for sig in (0.3, 0.6, 1.0):
        true_err, est, est_d = [], [], []
        for rep in range(20):
            c_clean, c_noisy, ho, he = [], [], [], []
            for x, y in zip(d1, d2):
                zx, vx = np.array(list(x.keys())), np.array(list(x.values()))
                zy, vy = np.array(list(y.keys())), np.array(list(y.values()))
                if len(vx) == 0 or len(vy) == 0:
                    continue
                nx = vx * rng.lognormal(-sig ** 2 / 2, sig, len(vx))
                ny = vy * rng.lognormal(-sig ** 2 / 2, sig, len(vy))
                o1, o2, e1, e2 = nx[zx % 2 == 1].sum(), ny[zy % 2 == 1].sum(), nx[zx % 2 == 0].sum(), ny[zy % 2 == 0].sum()
                if min(o1, o2, e1, e2) <= 0:
                    continue
                c_clean.append(vx.sum() / (vx.sum() + vy.sum())); c_noisy.append(nx.sum() / (nx.sum() + ny.sum()))
                ho.append(o1 / (o1 + o2)); he.append(e1 / (e1 + e2))
            c_clean, c_noisy, ho, he = map(np.array, (c_clean, c_noisy, ho, he))
            # error relative to the clean measure, against the extra error the split-half estimate sees
            r = np.corrcoef(ho, he)[0, 1]
            true_err.append(float(np.std(c_noisy - c_clean)))
            est.append(float(np.std(c_noisy) * np.sqrt(max(1 - A.sb(r), 0))))
            est_d.append(float(np.std(ho - he) / 2))
        res3[f"sd_{sig}"] = {"true_added_error_sd_of_c": float(np.mean(true_err)), "split_half_estimate_total_error_sd": float(np.mean(est)),
                             "split_half_estimate_from_differences": float(np.mean(est_d))}
    out["injected_noise_check"] = {"note": "split-half estimates include the measure's own odd/even disagreement (about 0.014 to 0.022), so they should be near sqrt(added^2 + base^2)",
                                   **res3}

    # 4. difference of b between groups, two-sided couples, joint class resampling
    s = t[(t["x"] >= 1) & (t["y"] >= 1)].reset_index(drop=True)
    W_, k = A.boot_weights(s["cluster"].values, rng)
    x, n, c = s["x"].values.astype(float), s["n"].values.astype(float), s["c"].values
    core = s["core"].values.astype(bool)
    one = np.ones((1, len(s)))

    def b_of(w, m):
        return A.slope_b(x[m], n[m], c[m], w[:, m])

    def lam(w, m):
        a, b = s["c_odd_even_1"].values[m], s["c_odd_even_0"].values[m]
        okk = np.isfinite(a) & np.isfinite(b)
        return A.wrel(np.where(okk, a, 0.5), np.where(okk, b, 0.5), w[:, m] * n[m] * okk)

    d0 = b_of(one, ~core)[0] - b_of(one, core)[0]
    db = b_of(W_, ~core) - b_of(W_, core)
    dc0 = b_of(one, ~core)[0] / lam(one, ~core)[0] - b_of(one, core)[0] / lam(one, core)[0]
    dcb = b_of(W_, ~core) / lam(W_, ~core) - b_of(W_, core) / lam(W_, core)
    ga = A.gamma(n[~core], s["area"].values[~core], one[:, ~core])[0], A.gamma(n[core], s["area"].values[core], one[:, core])[0]
    gb = A.gamma(n[~core], s["area"].values[~core], W_[:, ~core]) - A.gamma(n[core], s["area"].values[core], W_[:, core])
    out["difference_other_minus_newborn_two_sided"] = {"couples_newborn": int(core.sum()), "couples_other": int((~core).sum()), "classes": int(k),
                                                       "b_difference_as_measured": float(d0), "interval": A.iv(db),
                                                       "b_difference_corrected": float(dc0), "interval_corrected": A.iv(dcb),
                                                       "gamma_difference": float(ga[0] - ga[1]), "gamma_difference_interval": A.iv(gb),
                                                       "difference_of_b_minus_gamma": float(d0 - (ga[0] - ga[1])), "difference_of_b_minus_gamma_interval": A.iv(db - gb)}
    out["seconds"] = round(time.time() - t0, 1)
    out["run_at"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest, out["seconds"], "s")


if __name__ == "__main__":
    main()
