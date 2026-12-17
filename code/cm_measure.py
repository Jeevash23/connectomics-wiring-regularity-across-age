"""Amendment 5. Our contact measure on one animal (pass 1, the volume). Reads the cell segmentation and the
hand-mark volume and nothing else. No synapse count, record or table is read here.

The method is that of NOTE-own-contact-measure.md (code/contact_measure_dataset6.py), with the reach fixed
in nanometres and converted to the animal's grid, rounded to whole voxels (halves round up):
  31 nm primary, 18, 49 and 141 nm for sensitivity.
In each section every trace is grown into label 0 by at most r voxels (nearest trace by Euclidean
distance). The border length of a pair is the number of 4-neighbour adjacencies between the two grown
labels. Area = length x voxel size (nm) x section thickness (nm).

Saved per reach: one row per (section, label pair) with its border length, so that the totals over all,
odd and even sections (cm_load.py) and any other split can be formed. Also saved: the widths of label-0
runs between two different labels, and for every hand mark its voxels per section, the cells under it and
the cells within the shell distance in the plane (the partner rule's k of the animal's grid, 16 voxels on
the grid of Dataset 6). Those are used to name cells later.

  .venv/bin/python -I code/cm_measure.py dataset2      writes results/contact2/measure_dataset2.{npz,json}
"""
import json
import math
import pathlib
import sys
import time

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c5x import animals as AN  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "results/contact2"
REACH_NM = (31.0, 18.0, 49.0, 141.0)       # the first is the primary


def to_vox(nm, vox_nm):
    return int(math.floor(nm / vox_nm + 0.5))


def gap_hist(s, cap=40):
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
    keys = []
    for a, b in ((e[:-1, :], e[1:, :]), (e[:, :-1], e[:, 1:])):
        m = (a != b) & (a > 0) & (b > 0)
        x, y = a[m].astype(np.uint64), b[m].astype(np.uint64)
        keys.append(np.minimum(x, y) << np.uint64(32) | np.maximum(x, y))
    k = np.concatenate(keys)
    if len(k) == 0:
        return np.zeros(0, np.uint64), np.zeros(0, np.int64)
    return np.unique(k, return_counts=True)


def disc(k):
    yy, xx = np.ogrid[-k:k + 1, -k:k + 1]
    return (xx * xx + yy * yy) <= k * k


class Measure:
    def __init__(self, a):
        self.a = a
        self.vox = a["lab_nm"]
        self.R = [to_vox(nm, self.vox) for nm in REACH_NM]
        self.shell = a["ks"][2]                  # the partner rule's largest distance, 16 voxels on Dataset 6's grid
        self.margin = max(self.R) + self.shell + 2
        self.rows = {r: [] for r in self.R}
        self.marks, self.sec = {}, {}
        self.D = disc(self.shell)

    def section(self, s, lab, z):
        nz = np.nonzero(s)
        if len(nz[0]) == 0:
            self.sec[z] = {"nonzero_voxels": 0, "labels": 0}
            return
        x0, x1 = max(nz[0].min() - self.margin, 0), min(nz[0].max() + self.margin + 1, s.shape[0])
        y0, y1 = max(nz[1].min() - self.margin, 0), min(nz[1].max() + self.margin + 1, s.shape[1])
        s = s[x0:x1, y0:y1]
        lab = lab[x0:x1, y0:y1]
        self.sec[z] = {"nonzero_voxels": int(len(nz[0])), "labels": int(len(np.unique(s)) - 1), "gap_hist": gap_hist(s).tolist()}
        d, idx = ndimage.distance_transform_edt(s == 0, return_indices=True)
        nearest = s[idx[0], idx[1]]
        del idx
        for r in self.R:
            e = s if r == 0 else np.where(d <= r, nearest, 0)
            u, c = pair_lengths(e)
            self.rows[r].append((np.full(len(u), z, np.int16), u, c.astype(np.int32)))
        del d, nearest
        lz = np.nonzero(lab)
        if len(lz[0]) == 0:
            return
        vals = lab[lz]
        order = np.argsort(vals, kind="stable")
        vs = vals[order]
        starts = np.r_[0, np.nonzero(np.diff(vs))[0] + 1]
        ends = np.r_[starts[1:], len(vs)]
        K = self.shell
        for st, en in zip(starts, ends):
            vid = int(vs[st])
            sel = order[st:en]
            xs, ys = lz[0][sel], lz[1][sel]
            u_, c_ = np.unique(s[xs, ys], return_counts=True)
            bx0, bx1 = max(xs.min() - K, 0), min(xs.max() + K + 1, s.shape[0])
            by0, by1 = max(ys.min() - K, 0), min(ys.max() + K + 1, s.shape[1])
            m = np.zeros((bx1 - bx0, by1 - by0), bool)
            m[xs - bx0, ys - by0] = True
            ring = ndimage.binary_dilation(m, structure=self.D) & ~m
            sv = s[bx0:bx1, by0:by1][ring]
            sv = sv[sv > 0]
            su, sc = np.unique(sv, return_counts=True)
            rec = self.marks.setdefault(vid, {"sections": {}, "under": {}, "shell": {}, "sx": 0.0, "sy": 0.0, "n": 0})
            rec["sections"][int(z)] = int(len(sel))
            for p, q in zip(u_.tolist(), c_.tolist()):
                rec["under"][p] = rec["under"].get(p, 0) + q
            for p, q in zip(su.tolist(), sc.tolist()):
                rec["shell"][p] = rec["shell"].get(p, 0) + q
            rec["sx"] += float((xs + x0).sum()); rec["sy"] += float((ys + y0).sum()); rec["n"] += int(len(sel))


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in AN.ANIMALS:
        sys.exit("usage: cm_measure.py <animal>   one of " + ", ".join(AN.ANIMALS))
    name = sys.argv[1]
    a = AN.ANIMALS[name]
    f_npz, f_json = OUTDIR / f"measure_{name}.npz", OUTDIR / f"measure_{name}.json"
    for f in (f_npz, f_json):
        if f.exists():
            sys.exit(f"{f} exists. It is not written again")
    OUTDIR.mkdir(parents=True, exist_ok=True)
    folder = AN.folder(ROOT, a)
    chunks = list(a["zs"])
    missing = [zc for zc in chunks if not (folder / f"z{zc:03d}.npz").exists()]
    if missing:
        sys.exit(f"missing chunks for {name}: {missing}")
    t0 = time.time()
    M = Measure(a)
    print(f"{name}: grid {a['lab_nm']} nm x {a['sec_nm']} nm, reaches {dict(zip(REACH_NM, M.R))} voxels, shell {M.shell}", flush=True)
    for zc in chunks:
        with np.load(folder / f"z{zc:03d}.npz") as f:
            seg = f["seg"]
            lab = f["lab"]
        assert seg.shape[:2] == (a["nx"], a["ny"]) and lab.shape == seg.shape, (seg.shape, lab.shape)
        for k in range(seg.shape[2]):
            M.section(np.ascontiguousarray(seg[:, :, k]), np.ascontiguousarray(lab[:, :, k]), zc + k)
        del seg, lab
        print(f"chunk z{zc:03d} done, {time.time() - t0:.0f} s", flush=True)
    out = {}
    for r in M.R:
        rows = M.rows[r]
        z = np.concatenate([q[0] for q in rows]) if rows else np.zeros(0, np.int16)
        k = np.concatenate([q[1] for q in rows]) if rows else np.zeros(0, np.uint64)
        c = np.concatenate([q[2] for q in rows]) if rows else np.zeros(0, np.int32)
        out[f"r{r}_z"], out[f"r{r}_a"] = z, (k >> np.uint64(32)).astype(np.uint32)
        out[f"r{r}_b"], out[f"r{r}_len"] = (k & np.uint64(0xFFFFFFFF)).astype(np.uint32), c
    np.savez_compressed(f_npz, R=np.array(M.R), reach_nm=np.array(REACH_NM), **out)
    for rec in M.marks.values():
        rec["cx"], rec["cy"] = rec["sx"] / rec["n"], rec["sy"] / rec["n"]
        del rec["sx"], rec["sy"]
        for key in ("under", "shell", "sections"):
            rec[key] = {str(p): q for p, q in rec[key].items()}
    f_json.write_text(json.dumps({
        "label": "Amendment 5. Our contact measure, pass 1 (volume only, no counts).", "animal": name,
        "voxel_nm": a["lab_nm"], "section_nm": a["sec_nm"], "reach_nm": list(REACH_NM), "reach_voxels": M.R,
        "primary_reach_voxels": M.R[0], "shell_voxels": M.shell, "chunks": chunks,
        "sections": {str(z): v for z, v in M.sec.items()}, "marks": {str(k): v for k, v in M.marks.items()},
        "seconds": round(time.time() - t0, 1), "run_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}))
    print("wrote", f_npz, f_json, f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
