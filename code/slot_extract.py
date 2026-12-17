"""Slots look, step 0. Extract positions from Dataset 6 only (EXPLORATORY, 30 November 2026).

Label. Exploratory. Dataset 6 (the study's development animal) only. No file of Datasets 2, 3, 4, 5
or 8 is opened. This script computes nothing about left against right. It only extracts geometry.

What it writes (results/exploratory/slots/extract/, refuses to overwrite):
  marks.json   one entry per hand mark of the public hand-mark volume (`lab`, label = vast_id):
               centroid in voxels (x, y, z), voxel count, first and last section, the segmentation
               label most common under the mark, and the authors' record for that vast_id
               (presynaptic name, postsynaptic list) from data/raw/witvliet2021-github/Dataset6_synapses.json.
               Partners are the authors' lists, joined by vast_id (preferred by the brief).
  cells.npz    for every segmentation label named by the machine calibration
               (results/machine/calibration.json, 154 presynaptic cells):
               - per section: voxel count, sum of x, sum of y (for section centroids)
               - a coarse point cloud: occupied bins of 16 x 16 voxels in the plane and 2 sections
                 (98 nm x 98 nm x 100 nm) with voxel counts
  summary.json counts and timings

Planned use. The landmarks for the mirror map (cell centroids per slab of sections, cell point
clouds) and the "sending cell's process" for snapping and for the shift null come from cells.npz.
Synapse positions come from marks.json.

Units. Voxels are 6.144 nm in the plane and 50 nm between sections.
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5x import vol as V  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "results/exploratory/slots/extract"
BXY, BZ = 16, 2


def main():
    if OUT.exists() and any(OUT.iterdir()):
        sys.exit(f"{OUT} already holds outputs. Refusing to overwrite.")
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    an = V.Animal("dataset6")
    assert an.a["k"] == 6
    cal = json.loads((ROOT / "results/machine/calibration.json").read_text())
    names = {int(s): n for s, n in cal["names"].items()}
    recs = an.records()

    # ---- hand marks
    hx, hy, hz, hv, hseg = an.sparse_voxels("lab", lambda q: q > 0)
    order, starts, ends = V.group_slices(hv)
    marks = []
    for s, e in zip(starts, ends):
        m = order[s:e]
        vid = int(hv[m[0]])
        r = recs.get(vid)
        marks.append({"vast_id": vid, "x": float(hx[m].mean()), "y": float(hy[m].mean()), "z": float(hz[m].mean()),
                      "n": int(len(m)), "z_first": int(hz[m].min()), "z_last": int(hz[m].max()),
                      "seg": int(V.mode_nonzero(hseg[m])),
                      "pre": None if r is None else r["pre"], "post": None if r is None else list(r["post"])})
    (OUT / "marks.json").write_text(json.dumps(marks))
    t1 = time.time()

    # ---- named cells
    labels = sorted(names)
    lut = np.full(int(max(max(labels) + 1, 70000)), -1, np.int64)
    for i, s in enumerate(labels):
        lut[s] = i
    nc, nz = len(labels), an.z1 - an.z0
    nbx, nby = an.nx // BXY + 1, an.ny // BXY + 1
    cnt = np.zeros((nc, nz)); sx = np.zeros((nc, nz)); sy = np.zeros((nc, nz))
    bins = {}
    X, Y = np.meshgrid(np.arange(an.nx), np.arange(an.ny), indexing="ij")
    BX, BY = (X // BXY).ravel(), (Y // BXY).ravel()
    Xr, Yr = X.ravel().astype(float), Y.ravel().astype(float)
    acc = None
    for zc in an.zs:
        with np.load(an.dir / f"z{zc:03d}.npz") as f:
            seg = f["seg"]
        for k in range(seg.shape[2]):
            z = zc + k
            s = seg[:, :, k].ravel()
            ci = lut[np.minimum(s, len(lut) - 1)]
            ci[s >= len(lut)] = -1
            ok = ci >= 0
            c = ci[ok]
            cnt[:, z - an.z0] = np.bincount(c, minlength=nc)
            sx[:, z - an.z0] = np.bincount(c, Xr[ok], minlength=nc)
            sy[:, z - an.z0] = np.bincount(c, Yr[ok], minlength=nc)
            key = (c * nbx + BX[ok]) * nby + BY[ok]
            b = np.bincount(key, minlength=nc * nbx * nby)
            acc = b if acc is None else acc + b
            if (z - an.z0) % BZ == BZ - 1:
                nzk = np.nonzero(acc)[0]
                bz = (z - an.z0) // BZ
                bins.setdefault("key", []).append(nzk)
                bins.setdefault("bz", []).append(np.full(len(nzk), bz, np.int32))
                bins.setdefault("n", []).append(acc[nzk].astype(np.int32))
                acc = None
    key = np.concatenate(bins["key"])
    cell = key // (nbx * nby)
    bx = (key // nby) % nbx
    by = key % nby
    np.savez_compressed(OUT / "cells.npz", labels=np.array(labels), names=np.array([names[s] for s in labels]),
                        z0=an.z0, count=cnt, sumx=sx, sumy=sy, bin_cell=cell.astype(np.int32), bin_x=bx.astype(np.int32),
                        bin_y=by.astype(np.int32), bin_z=np.concatenate(bins["bz"]), bin_n=np.concatenate(bins["n"]),
                        bxy=BXY, bz=BZ)
    summ = {"label": "EXPLORATORY. Dataset 6 only. Geometry extraction, no left-right comparison.",
            "marks": len(marks), "marks_with_record": sum(m["pre"] is not None for m in marks),
            "records": len(recs), "named_cells": nc, "coarse_bins": int(len(key)),
            "seconds_marks": round(t1 - t0, 1), "seconds_cells": round(time.time() - t1, 1)}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
