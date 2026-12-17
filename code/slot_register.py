"""Slots look, step 1. A mirror map for Dataset 6 and its error on held-out landmarks (EXPLORATORY).

Label. Exploratory, 30 November 2026. Dataset 6 only. No synapse is used here at all: every landmark
comes from the cell segmentation. No count, match or dispersion is computed.

Question. Can the left half of the nerve ring be brought onto the right half well enough that the
mirror image of a left synapse can be compared with right synapses of the same connection? How large
is the error, in nm, on landmarks that played no part in the fit?

Landmarks (segmentation only).
  slab centroids  for every left/right pair of named cells (worm.mirror rule on the 154 calibration
                  names), the centroid of each cell's voxels in each slab of 8 sections (400 nm),
                  where both cells have at least 500 voxels in that slab. Left slab k pairs with right
                  slab k.
  point clouds    occupied bins of 98 x 98 nm x 100 nm of each named cell.

Maps compared.
  A0  affine (12 parameters) fitted by least squares on the slab-centroid pairs
  A1  A0 refined by trimmed ICP: mirrored left cloud points to the nearest point of the right partner
      cell, 80% closest kept, affine refitted, 15 rounds
  B_h A1 followed by a smooth correction: Gaussian kernel regression (bandwidth h = 1, 2, 4 um) of the
      residual vectors of the ICP correspondences of the other pairs

Held-out error (planned statistics). Leave one pair out: refit A0, A1 and the field without that
pair, then measure on that pair
  e1  distance between the mirrored left slab centroid and the right slab centroid (nm), per landmark
  e2  distance from mirrored left cloud points to the nearest right cloud point of the partner (nm),
      median per pair. e2 sees only error across the process, not along it.
Reported: median, 75th and 90th percentiles of e1 over all held-out landmarks, per-axis RMS, the median
of e2 over pairs. As a reference, e1 with no map (half the left-right separation is not meaningful, so
the raw distance between left and right slab centroids is given).

Rule fixed here, before any matching is run.
  The map used for matching is the one with the lowest median held-out e1 (A0, A1, B_1, B_2, B_4).
  The tolerance tau is the 75th percentile of that map's held-out e1, rounded up to a multiple of
  50 nm. Sensitivity at tau/2 and 2 tau. The failure rate f(t) used later is the share of that map's
  held-out e1 above t.

Output: results/exploratory/slots/register/registration.json (refuses to overwrite).
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import slot_common as S  # noqa: E402

H = (1000.0, 2000.0, 4000.0)


def stats(e):
    e = np.asarray(e)
    return {"n": int(len(e)), "median": float(np.median(e)), "p75": float(np.percentile(e, 75)),
            "p90": float(np.percentile(e, 90)), "mean": float(e.mean())}


def main():
    out = S.out_dir("register")
    t0 = time.time()
    cells = S.Cells()
    prs = S.pairs(cells)
    L, R, P = S.slab_landmarks(cells, prs)
    used = sorted(set(P.tolist()))
    res = {"label": "EXPLORATORY. Dataset 6 only. Landmarks from the segmentation only, no synapse used.",
           "pairs": [list(prs[k]) for k in used], "n_pairs": len(used), "n_slab_landmarks": int(len(L))}

    # full fits (descriptive)
    A0 = S.fit_affine(L, R)
    A1 = S.icp(cells, prs, A0, used)
    for nm_, A in (("A0", A0), ("A1", A1)):
        M = A[:3].T
        res[f"full_fit_{nm_}"] = {"matrix_rows_x_y_z": M.tolist(), "offset_nm": A[3].tolist(),
                                  "determinant": float(np.linalg.det(M)), "singular_values": np.linalg.svd(M)[1].tolist(),
                                  "in_sample_e1": stats(np.linalg.norm(S.apply_affine(A, L) - R, axis=1))}
    res["no_map_e1"] = stats(np.linalg.norm(L - R, axis=1))

    # leave one pair out
    errs = {k: [] for k in ["A0", "A1"] + [f"B_{int(h)}" for h in H]}
    e2 = {k: [] for k in errs}
    axis_sq = {k: [] for k in errs}
    per_landmark = {k: [] for k in errs}
    rng = np.random.default_rng(7)
    for k in used:
        keep = [q for q in used if q != k]
        sel = P != k
        a0 = S.fit_affine(L[sel], R[sel])
        a1 = S.icp(cells, prs, a0, keep)
        fp, fv, fk = S.field_points(cells, prs, a1, keep)
        fields = {f"B_{int(h)}": S.Field(fp, fv, fk, h) for h in H}
        Lk, Rk = L[P == k], R[P == k]
        a, b = prs[k]
        cl = cells.cloud[a]
        cl = cl[rng.permutation(len(cl))[:400]]
        maps = {"A0": lambda Q: S.apply_affine(a0, Q), "A1": lambda Q: S.apply_affine(a1, Q)}
        for nm_, F in fields.items():
            maps[nm_] = (lambda F: (lambda Q: F(S.apply_affine(a1, Q))))(F)
        for nm_, f in maps.items():
            d = f(Lk) - Rk
            errs[nm_] += np.linalg.norm(d, axis=1).tolist()
            axis_sq[nm_] += (d ** 2).tolist()
            per_landmark[nm_] += [[int(k), float(v)] for v in np.linalg.norm(d, axis=1)]
            if len(cl):
                dd, _ = cells.tree(b).query(f(cl))
                e2[nm_].append(float(np.median(dd)))
    res["held_out"] = {}
    for nm_ in errs:
        res["held_out"][nm_] = {"e1": stats(errs[nm_]), "e1_rms_per_axis_x_y_z": np.sqrt(np.mean(axis_sq[nm_], axis=0)).tolist(),
                                "e2_median_over_pairs": float(np.median(e2[nm_])), "e2_p75_over_pairs": float(np.percentile(e2[nm_], 75))}
    best = min(errs, key=lambda q: np.median(errs[q]))
    tau = float(np.ceil(np.percentile(errs[best], 75) / 50.0) * 50.0)
    e = np.array(errs[best])
    res["chosen"] = {"map": best, "tau_nm": tau,
                     "failure_rate": {str(t): float((e > t).mean()) for t in (tau / 2, tau, 2 * tau)},
                     "rule": "lowest median held-out e1; tau = 75th percentile of its held-out e1 rounded up to 50 nm"}
    res["held_out_e1_per_landmark"] = per_landmark
    res["seconds"] = round(time.time() - t0, 1)
    (out / "registration.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k not in ("held_out_e1_per_landmark", "pairs")}, indent=1))


if __name__ == "__main__":
    main()
