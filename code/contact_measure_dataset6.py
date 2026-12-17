"""Exploratory. Our own measure of membrane contact between cells, from the public cell segmentation of
Witvliet Dataset 6 only (the development animal). Pass 1: the volume.

Nothing here reads any other animal. Nothing here uses synapse counts.

What the segmentation looks like (checked first, see NOTE-own-contact-measure.md). Every cell is traced
inside its membrane, and neighbouring traces are separated by a band of label 0 that is usually 3 to 10
voxels wide (about 20 to 60 nm). Direct 4-neighbour adjacency between two different labels almost never
occurs. Contact is therefore measured after growing every trace into label 0, in the plane of its own
section, by at most r voxels. Each voxel of label 0 within r of a trace takes the label of the nearest
trace (Euclidean distance). Two cells touch where their grown traces meet, which happens across gaps of up
to about 2r voxels. This is the authors' method (two-dimensional dilation across extracellular space, they
used a reach of 70 pixels, 140 to 280 nm) with the reach as a parameter.

For every section z and every r in R, the border length between every pair of labels is the number of
4-neighbour voxel adjacencies between the two grown labels. Area = length x 6.144 nm x 50 nm.

Also recorded, per section: the widths of label-0 runs between two different labels along rows and
columns (the gap distribution), and for every hand-marked synapse (lab volume): its voxels per section,
the cell under it, and the cells within 16 voxels of it in the plane (used later to name cells that hold
no presynaptic mark).

  .venv/bin/python -I code/contact_measure_dataset6.py            full block, writes results/exploratory/contact_measure/pass1_*.{npz,json}
  .venv/bin/python -I code/contact_measure_dataset6.py --test DIR one chunk (z160), writes into DIR (a scratch folder)
"""
import json
import pathlib
import sys
import time

import numpy as np
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[1]
VOL = ROOT / "data/machine/dataset6"
OUTDIR = ROOT / "results/exploratory/contact_measure"
R = (0, 1, 2, 3, 4, 5, 6, 8, 12, 23)    # growth reach in voxels (6.144 nm). 23 voxels = 141 nm, the low end of the authors' reach
SHELL = 16                               # in-plane distance for the cells around a hand mark (the partner rule's k)
MARGIN = max(R) + SHELL + 2
CHUNKS = list(range(0, 320, 16))


def gap_hist(s, cap=40):
    """Widths of runs of label 0 between two different nonzero labels, along rows and along columns."""
    out = np.zeros(cap + 1, np.int64)
    for a in (s, s.T):
        r, c = np.nonzero(a)
        same_row = r[1:] == r[:-1]
        g = c[1:] - c[:-1] - 1
        lab = a[r, c]
        m = same_row & (lab[1:] != lab[:-1])
        out += np.bincount(np.minimum(g[m], cap), minlength=cap + 1)
    return out


def pair_lengths(e):
    """4-neighbour adjacencies between different nonzero labels, as (key, count), key = lo << 32 | hi."""
    keys = []
    for a, b in ((e[:-1, :], e[1:, :]), (e[:, :-1], e[:, 1:])):
        m = (a != b) & (a > 0) & (b > 0)
        x, y = a[m].astype(np.uint64), b[m].astype(np.uint64)
        keys.append(np.minimum(x, y) << np.uint64(32) | np.maximum(x, y))
    k = np.concatenate(keys)
    if len(k) == 0:
        return np.zeros(0, np.uint64), np.zeros(0, np.int64)
    u, c = np.unique(k, return_counts=True)
    return u, c


def disc(k):
    yy, xx = np.ogrid[-k:k + 1, -k:k + 1]
    return (xx * xx + yy * yy) <= k * k


def do_section(s, lab, z, rows, marks, sec_info):
    nz = np.nonzero(s)
    if len(nz[0]) == 0:
        sec_info[z] = {"nonzero_voxels": 0, "labels": 0}
        return
    x0, x1 = max(nz[0].min() - MARGIN, 0), min(nz[0].max() + MARGIN + 1, s.shape[0])
    y0, y1 = max(nz[1].min() - MARGIN, 0), min(nz[1].max() + MARGIN + 1, s.shape[1])
    s = s[x0:x1, y0:y1]
    lab = lab[x0:x1, y0:y1]
    sec_info[z] = {"nonzero_voxels": int(len(nz[0])), "labels": int(len(np.unique(s)) - 1), "gap_hist": gap_hist(s).tolist()}
    d, idx = ndimage.distance_transform_edt(s == 0, return_indices=True)
    nearest = s[idx[0], idx[1]]
    del idx
    for r in R:
        e = s if r == 0 else np.where(d <= r, nearest, 0)
        u, c = pair_lengths(e)
        rows[r].append((np.full(len(u), z, np.int16), u, c.astype(np.int32)))
    # hand marks in this section
    lz = np.nonzero(lab)
    if len(lz[0]) == 0:
        return
    vals = lab[lz]
    order = np.argsort(vals, kind="stable")
    vs = vals[order]
    starts = np.r_[0, np.nonzero(np.diff(vs))[0] + 1]
    ends = np.r_[starts[1:], len(vs)]
    D = disc(SHELL)
    for st, en in zip(starts, ends):
        vid = int(vs[st])
        sel = order[st:en]
        xs, ys = lz[0][sel], lz[1][sel]
        under = s[xs, ys]
        u_, c_ = np.unique(under, return_counts=True)
        bx0, bx1 = max(xs.min() - SHELL, 0), min(xs.max() + SHELL + 1, s.shape[0])
        by0, by1 = max(ys.min() - SHELL, 0), min(ys.max() + SHELL + 1, s.shape[1])
        m = np.zeros((bx1 - bx0, by1 - by0), bool)
        m[xs - bx0, ys - by0] = True
        ring = ndimage.binary_dilation(m, structure=D) & ~m
        sv = s[bx0:bx1, by0:by1][ring]
        sv = sv[sv > 0]
        su, sc = np.unique(sv, return_counts=True)
        rec = marks.setdefault(vid, {"sections": {}, "under": {}, "shell": {}, "sx": 0.0, "sy": 0.0, "n": 0})
        rec["sections"][int(z)] = int(len(sel))
        for a, b in zip(u_.tolist(), c_.tolist()):
            rec["under"][a] = rec["under"].get(a, 0) + b
        for a, b in zip(su.tolist(), sc.tolist()):
            rec["shell"][a] = rec["shell"].get(a, 0) + b
        rec["sx"] += float((xs + x0).sum()); rec["sy"] += float((ys + y0).sum()); rec["n"] += int(len(sel))


def main():
    test = "--test" in sys.argv
    outdir = pathlib.Path(sys.argv[sys.argv.index("--test") + 1]) if test else OUTDIR
    chunks = [160] if test else CHUNKS
    f_pairs, f_info = outdir / "pass1_pairs.npz", outdir / "pass1_sections_and_marks.json"
    for f in (f_pairs, f_info):
        if f.exists():
            sys.exit(f"{f} exists. It is not written again")
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rows = {r: [] for r in R}
    marks, sec_info = {}, {}
    for zc in chunks:
        with np.load(VOL / f"z{zc:03d}.npz") as f:
            seg = f["seg"]
            lab = f["lab"]
        for k in range(seg.shape[2]):
            do_section(np.ascontiguousarray(seg[:, :, k]), np.ascontiguousarray(lab[:, :, k]), zc + k, rows, marks, sec_info)
        del seg, lab
        print(f"chunk z{zc:03d} done, {time.time() - t0:.0f} s", flush=True)
    out = {}
    for r in R:
        z = np.concatenate([q[0] for q in rows[r]]) if rows[r] else np.zeros(0, np.int16)
        k = np.concatenate([q[1] for q in rows[r]]) if rows[r] else np.zeros(0, np.uint64)
        c = np.concatenate([q[2] for q in rows[r]]) if rows[r] else np.zeros(0, np.int32)
        out[f"r{r}_z"], out[f"r{r}_a"], out[f"r{r}_b"], out[f"r{r}_len"] = z, (k >> np.uint64(32)).astype(np.uint32), (k & np.uint64(0xFFFFFFFF)).astype(np.uint32), c
    np.savez_compressed(f_pairs, R=np.array(R), **out)
    for rec in marks.values():
        rec["cx"], rec["cy"] = rec["sx"] / rec["n"], rec["sy"] / rec["n"]
        del rec["sx"], rec["sy"]
        rec["under"] = {str(a): b for a, b in rec["under"].items()}
        rec["shell"] = {str(a): b for a, b in rec["shell"].items()}
        rec["sections"] = {str(a): b for a, b in rec["sections"].items()}
    f_info.write_text(json.dumps({"label": "Exploratory, Dataset 6 only. Pass 1 of our own contact measure.",
                                  "voxel_nm": 6.144, "section_nm": 50.0, "R": list(R), "shell_voxels": SHELL, "chunks": chunks,
                                  "sections": {str(z): v for z, v in sec_info.items()}, "marks": {str(k): v for k, v in marks.items()},
                                  "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}))
    print("wrote", f_pairs, f_info, f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
