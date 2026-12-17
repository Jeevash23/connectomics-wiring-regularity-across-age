"""Machine scoring of a hand-scored worm, part 1: run the public synapse detector over the nerve ring.

Animal. Witvliet Dataset 6 (third larval stage, transmission electron microscopy, 50 nm sections).
Detector. Cnapse (Bae and colleagues), published weights, no retraining. Images are resampled from
1.536 nm to 2 nm in the plane, the resolution the detector was trained at.
Region. The 5 x 5 block of 512-cells (at 6.144 nm) that holds every hand-marked synapse, over
sections 0 to 319. Read from the public BossDB bucket and not kept on disk.

Output, one file per 16 sections under data/machine/dataset6/:
  prob  the detector's probability, as the maximum inside each 6.144 nm voxel, 0 to 255
  seg   the authors' cell segmentation at 6.144 nm
  lab   the authors' hand-marked synapse volumes at 6.144 nm
No count of any connection and no left-right statistic is computed here.

  <python with torch> -I code/machine_detect.py
"""
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pilot_detector as PD  # noqa: E402

ROOT = PD.ROOT
OUT = ROOT / "data/machine/dataset6"
X0, Y0, NCELL = 1024, 1024, 5              # block origin and width in 512-cells, on the 6.144 nm grid
ZS = list(range(0, 320, 16))
SEG = "Dataset_6_Segmentation/segmentation"
PATCH, OVERLAP = 576, 64


def fetch_raw(path, key, size, x, y, z, dtype):
    """Like PD.chunk but without the disk cache."""
    import gzip
    import urllib.error
    import urllib.request
    x1, y1, z1 = min(x + 512, size[0]), min(y + 512, size[1]), min(z + 16, size[2])
    url = f"{PD.BUCKET}/{path}/{key}/{x}-{x1}_{y}-{y1}_{z}-{z1}"
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=PD.UA), timeout=180) as r:
                raw = r.read()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            return np.frombuffer(raw, dtype=dtype).reshape((z1 - z, y1 - y, x1 - x)).transpose(2, 1, 0)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return np.zeros((x1 - x, y1 - y, z1 - z), dtype=dtype)
            time.sleep(3 * (attempt + 1))
        except Exception:
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("could not fetch " + url)


def block(path, key, size, scale, z, dtype, threads):
    """The whole 5 x 5 block for one run of 16 sections. scale is 4 for the images and 1 for the 6.144 nm volumes."""
    n = NCELL * scale
    jobs = [(i, j) for i in range(n) for j in range(n)]
    out = np.zeros((n * 512, n * 512, 16), dtype=dtype)
    with ThreadPoolExecutor(threads) as ex:
        for (i, j), a in zip(jobs, ex.map(lambda q: fetch_raw(path, key, size, X0 * scale + q[0] * 512, Y0 * scale + q[1] * 512, z, dtype), jobs)):
            out[i * 512:i * 512 + a.shape[0], j * 512:j * 512 + a.shape[1], :a.shape[2]] = a
    return out


def predict_section(net, sec, dev):
    """Detector output for one section, pooled to the 6.144 nm grid (uint8)."""
    h = sec.shape[0]
    t = torch.from_numpy(sec).to(dev).float()[None, None]
    small = int(round(h * 1.536 / 2.0))
    t2 = F.interpolate(t, size=(small, small), mode="bilinear", antialias=True, align_corners=False) / 255.0
    del t
    out = torch.zeros((small, small), device=dev)
    step = PATCH - OVERLAP
    pos = sorted(set(list(range(0, small - PATCH + 1, step)) + [small - PATCH]))
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=dev.type == "cuda"):
        for a in pos:
            for b in pos:
                p = t2[:, :, a:a + PATCH, b:b + PATCH]
                if float(p.max()) == 0.0:
                    continue
                q = torch.sigmoid(net(p))[0, 0].float()
                out[a:a + PATCH, b:b + PATCH] = torch.maximum(out[a:a + PATCH, b:b + PATCH], q)
    up = F.interpolate(out[None, None], size=(h, h), mode="bilinear", align_corners=False)
    pooled = F.max_pool2d(up, 4)[0, 0]
    return (pooled * 255).round().clamp(0, 255).to(torch.uint8).cpu().numpy()


def main():
    dev = torch.device("cuda")
    sd = torch.load(PD.WEIGHTS, map_location="cpu", weights_only=True)
    net = PD.UNet()
    net.load_state_dict({k.replace("module.", ""): v for k, v in sd.items()}, strict=True)
    net = net.to(dev).eval()
    OUT.mkdir(parents=True, exist_ok=True)
    for z in ZS:
        dest = OUT / f"z{z:03d}.npz"
        if dest.exists():
            print("have", dest.name, flush=True)
            continue
        t0 = time.time()
        em = block(PD.EM, PD.EM_KEY, PD.EM_SIZE, 4, z, "u1", 48)
        t1 = time.time()
        prob = np.zeros((NCELL * 512, NCELL * 512, 16), np.uint8)
        for k in range(16):
            if z + k >= PD.EM_SIZE[2] or em[:, :, k].max() == 0:
                continue
            prob[:, :, k] = predict_section(net, np.ascontiguousarray(em[:, :, k]), dev)
        blank = float((em == 0).mean())
        del em
        t2 = time.time()
        seg = block(SEG, PD.LAB_KEY, PD.LAB_SIZE, 1, z, "<u8", 25)
        lab = block(PD.LAB, PD.LAB_KEY, PD.LAB_SIZE, 1, z, "<u8", 25)
        assert seg.max() < 2 ** 32 and lab.max() < 2 ** 32
        tmp = dest.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, prob=prob, seg=seg.astype(np.uint32), lab=lab.astype(np.uint32))
        tmp.rename(dest)
        print(f"z {z:3d}: images {t1 - t0:5.0f} s, detector {t2 - t1:5.0f} s, labels {time.time() - t2:4.0f} s | blank image share {blank:.2f} | "
              f"voxels at 0.5 or more {int((prob >= 128).sum())} | hand-marked voxels {int((lab > 0).sum())}", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
