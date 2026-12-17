"""FEASIBILITY PILOT, 29 November 2026, after the test of stage A. Not a test of any hypothesis.

Question. Does the public synapse detector that scored the dauer (Cnapse, Bae and colleagues, MIT
licence, weights from github.com/jabae/Cnapse at commit ddccfea) find the synapses that people marked
in a hand-scored worm? If it does not, the deciding experiment cannot use it as it stands.

What. A few cut-outs of Witvliet Dataset 6 (third larval stage, transmission electron microscopy,
50 nm sections), read from the public BossDB bucket. The detector is run on each section. Its output
is compared with the hand-marked synapse volumes of the same cut-outs. Only agreement between the
detector and the hand marks is computed. No left-right statistic is computed here.

The network definition below follows detectEM/EMDetector/nets/detect_net.py of that repository.

  <python with torch> -I code/pilot_detector.py

Writes results/posthoc/pilot_detector.json. Caches cut-outs under data/cache/bossdb/.
"""
import gzip
import json
import pathlib
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/cache/bossdb"
BUCKET = "https://bossdb-open-data.s3.amazonaws.com/witvliet2020"
UA = {"User-Agent": "research-data-script/1.0"}
EM, EM_KEY, EM_SIZE = "Dataset_6/em", "1.536_1.536_50.0", (18176, 17152, 432)
LAB, LAB_KEY, LAB_SIZE = "Dataset_6_Segmentation/synapses", "6.144_6.144_50.0", (5120, 5120, 448)
COARSE_KEY, COARSE_SIZE = "24.576_24.576_50.0", (1280, 1280, 448)
Z0 = 208
WEIGHTS = ROOT / "third_party/Cnapse/Cnapse/models/model206000.chkpt"


def chunk(path, key, size, x, y, z, dtype):
    x1, y1, z1 = min(x + 512, size[0]), min(y + 512, size[1]), min(z + 16, size[2])
    name = f"{x}-{x1}_{y}-{y1}_{z}-{z1}"
    f = CACHE / path.replace("/", "_") / key / (name + ".npy")
    if f.exists():
        return np.load(f)
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{BUCKET}/{path}/{key}/{name}", headers=UA), timeout=180) as r:
            raw = r.read()
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        a = np.frombuffer(raw, dtype=dtype).reshape((z1 - z, y1 - y, x1 - x)).transpose(2, 1, 0)   # precomputed raw is x fastest; return [x, y, z]
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        a = np.zeros((x1 - x, y1 - y, z1 - z), dtype=dtype)      # a chunk that is not stored is empty
    f.parent.mkdir(parents=True, exist_ok=True)
    np.save(f, a)
    return a


def conv3(i, o):
    return nn.Conv2d(i, o, 3, 1, 1, bias=True)


class UpConv2x2(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.conv = nn.Conv2d(c, c // 2, 2, 1, 0, bias=True)

    def forward(self, x):
        return self.conv(F.pad(F.interpolate(x, scale_factor=2, mode="nearest"), (0, 1, 0, 1)))


class Block(nn.Module):
    def __init__(self, i, o, pool=False, up=False):
        super().__init__()
        if pool:
            self.maxpool = nn.MaxPool2d(2, 2, 0)
        if up:
            self.upconv = UpConv2x2(i)
        self.conv1, self.conv2, self.conv3 = conv3(i, o), conv3(o, o), conv3(o, o)
        self.norm = nn.BatchNorm2d(o, track_running_stats=False)
        self.pool, self.up = pool, up

    def forward(self, x, xv=None):
        if self.pool:
            x = self.maxpool(x)
        if self.up:
            x = torch.cat([x, self.upconv(xv)], dim=1)
        for c in (self.conv1, self.conv2, self.conv3):
            x = F.relu(self.norm(c(x)))
        return x


class UNet(nn.Module):
    def __init__(self):
        super().__init__()
        fs = [16, 32, 64, 128, 256]
        self.conv_in = Block(1, fs[0])
        self.dconv1, self.dconv2, self.dconv3, self.dconv4 = (Block(fs[k], fs[k + 1], pool=True) for k in range(4))
        self.uconv1, self.uconv2, self.uconv3, self.uconv4 = (Block(fs[4 - k], fs[3 - k], up=True) for k in range(4))
        self.conv_out = conv3(fs[0], 1)

    def forward(self, x):
        x1 = self.conv_in(x)
        x2 = self.dconv1(x1)
        x3 = self.dconv2(x2)
        x4 = self.dconv3(x3)
        x5 = self.dconv4(x4)
        x = self.uconv1(x4, x5)
        x = self.uconv2(x3, x)
        x = self.uconv3(x2, x)
        x = self.uconv4(x1, x)
        return self.conv_out(x)


def predict(net, img, dev, patch=576, overlap=64):
    """Probability map for one section (float32 in 0..1), patches of 576 with overlap, batch of one as in the authors' code."""
    h, w = img.shape
    out = np.zeros((h, w), np.float32)
    step = patch - overlap
    xs = sorted(set(list(range(0, max(h - patch, 0) + 1, step)) + [max(h - patch, 0)]))
    ys = sorted(set(list(range(0, max(w - patch, 0) + 1, step)) + [max(w - patch, 0)]))
    with torch.no_grad():
        for a in xs:
            for b in ys:
                t = torch.from_numpy(img[a:a + patch, b:b + patch].astype(np.float32) / 255.0)[None, None].to(dev)
                p = torch.sigmoid(net(t))[0, 0].float().cpu().numpy()
                out[a:a + patch, b:b + patch] = np.maximum(out[a:a + patch, b:b + patch], p)
    return out


def auc(score, pos):
    from scipy.stats import rankdata
    r = rankdata(score)
    n1 = pos.sum()
    n0 = len(pos) - n1
    return float((r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else float("nan")


def main():
    t0 = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    sd = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
    sd = {k.replace("module.", ""): v for k, v in sd.items()}
    net = UNet()
    missing, unexpected = net.load_state_dict(sd, strict=False)
    net = net.to(dev).eval()
    out = {"label": "FEASIBILITY PILOT. Detector against hand marks on cut-outs of Witvliet Dataset 6. Not a test",
           "device": str(dev), "weights_missing_keys": list(missing), "weights_unexpected_keys": list(unexpected), "regions": [], "variants": {}}

    # 1. pick the cells of the 512-grid (at 6.144 nm) with the most hand-marked synapse voxels in sections 208 to 223
    score = {}
    for cx in range(0, COARSE_SIZE[0], 512):
        for cy in range(0, COARSE_SIZE[1], 512):
            c = chunk(LAB, COARSE_KEY, COARSE_SIZE, cx, cy, Z0, "<u8")
            for i in range(0, c.shape[0], 128):
                for j in range(0, c.shape[1], 128):
                    score[((cx + i) * 4, (cy + j) * 4)] = int((c[i:i + 128, j:j + 128] > 0).sum())
    ok = {k: v for k, v in score.items() if k[0] * 4 + 2048 <= EM_SIZE[0] and k[1] * 4 + 2048 <= EM_SIZE[1]}
    picks = sorted(ok, key=ok.get, reverse=True)[:4]
    out["marked_voxels_in_grid_cells"] = {"cells": len(score), "cells_with_marks": int(sum(v > 0 for v in score.values())), "picked": [[int(a), int(b), ok[(a, b)]] for a, b in picks]}

    def em_region(x, y):
        jobs = [(x * 4 + i * 512, y * 4 + j * 512) for i in range(4) for j in range(4)]
        with ThreadPoolExecutor(16) as ex:
            parts = list(ex.map(lambda q: chunk(EM, EM_KEY, EM_SIZE, q[0], q[1], Z0, "u1"), jobs))
        img = np.zeros((2048, 2048, 16), np.uint8)
        for (i, j), p in zip([(i, j) for i in range(4) for j in range(4)], parts):
            img[i * 512:(i + 1) * 512, j * 512:(j + 1) * 512] = p
        return img

    stats = {v: {"scores": [], "pos": [], "objects": 0, "found": {0.3: 0, 0.5: 0, 0.7: 0}, "pred": {0.5: 0, 0.7: 0}, "pred_on_mark": {0.5: 0, 0.7: 0}} for v in ("native_1.5nm", "resampled_2nm", "coarse_3nm")}
    for (x, y) in picks:
        lab = chunk(LAB, LAB_KEY, LAB_SIZE, x, y, Z0, "<u8")                      # 512 x 512 x 16 at 6.144 nm
        img = em_region(x, y)                                                       # 2048 x 2048 x 16 at 1.536 nm
        out["regions"].append({"x": int(x), "y": int(y), "marked_objects": int(len(np.unique(lab)) - 1), "marked_voxel_share": float((lab > 0).mean()),
                               "em_mean": float(img.mean()), "em_blank_share": float((img == 0).mean())})
        near = ndimage.binary_dilation(lab > 0, iterations=2)
        for v in stats:
            pr = np.zeros((512, 512, 16), np.float32)
            for z in range(16):
                sec = img[:, :, z]
                if v == "native_1.5nm":
                    p = predict(net, sec, dev)
                elif v == "resampled_2nm":
                    s2 = ndimage.zoom(sec.astype(np.float32), 0.768, order=1).astype(np.uint8)
                    p = ndimage.zoom(predict(net, s2, dev), 2048 / s2.shape[0], order=1)[:2048, :2048]
                else:
                    s2 = sec.reshape(1024, 2, 1024, 2).mean(axis=(1, 3)).astype(np.uint8)
                    p = np.repeat(np.repeat(predict(net, s2, dev), 2, 0), 2, 1)
                pr[:, :, z] = p[:2048, :2048].reshape(512, 4, 512, 4).max(axis=(1, 3))   # to the 6.144 nm grid
            s = stats[v]
            pick = np.random.default_rng(1).random(pr.shape) < 0.15
            s["scores"].append(pr[pick])
            s["pos"].append((lab > 0)[pick])
            for oid in np.unique(lab):
                if oid == 0 or (lab == oid).sum() < 15:
                    continue
                s["objects"] += 1
                m = pr[lab == oid].max()
                for thr in s["found"]:
                    s["found"][thr] += int(m >= thr)
            for thr in s["pred"]:
                comp, n = ndimage.label(pr >= thr)
                sizes = ndimage.sum(np.ones_like(comp), comp, range(1, n + 1))
                hit = ndimage.maximum(near, comp, range(1, n + 1))
                keep = sizes >= 15
                s["pred"][thr] += int(keep.sum())
                s["pred_on_mark"][thr] += int((keep & (np.asarray(hit) > 0)).sum())
    for v, s in stats.items():
        sc, po = np.concatenate(s["scores"]), np.concatenate(s["pos"])
        out["variants"][v] = {"pixel_auc": auc(sc, po), "marked_objects": s["objects"],
                              "share_of_marked_objects_found": {str(t): (s["found"][t] / s["objects"] if s["objects"] else None) for t in s["found"]},
                              "predicted_objects": {str(t): s["pred"][t] for t in s["pred"]},
                              "share_of_predicted_objects_on_a_mark": {str(t): (s["pred_on_mark"][t] / s["pred"][t] if s["pred"][t] else None) for t in s["pred"]},
                              "mean_probability_on_marks": float(sc[po].mean()), "mean_probability_off_marks": float(sc[~po].mean())}
    out["seconds"] = round(time.time() - t0, 1)
    (ROOT / "results/posthoc/pilot_detector.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("device", "weights_missing_keys", "weights_unexpected_keys", "marked_voxels_in_grid_cells", "regions", "seconds")}))
    for v, r in out["variants"].items():
        print(v, json.dumps(r))


if __name__ == "__main__":
    main()
