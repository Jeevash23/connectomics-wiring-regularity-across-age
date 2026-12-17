"""Review of Amendment 6. Can pairing or typing by wiring push the dispersion below 1 from pure chance?

Uses ONLY the real couple totals (n = x + y) and the type/segment/class of each pair, as structure.
No real split is read: the loader's _couple_rows gives totals, and all splits here are synthetic.

Model. Every cell-to-cell edge is Poisson with a mean fixed by the real couple totals (half the total
to each copy), so the left and right copies of a connection are identical in expectation and the
dispersion is 1 under the true pairing.

Mechanism A, filter. Pairs whose two cells look least alike in wiring are dropped (as if typing had put
dissimilar mirror cells into different types). Share q of pairs dropped.

Mechanism B, matching. Pairs are grouped into families of k look-alike pairs within the same class and
segment, whose cells are exchangeable in expectation. Within each family the right cells are assigned
to the left cells by the most similar wiring (by counts, or by presence of partners only), as if the
authors had split a look-alike group into types by connectivity.
"""
import sys, pathlib, itertools, json, collections
import numpy as np
STUDY = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(STUDY / "code"))
from p5 import platy as P
from c5 import measure as M

mate, info, _, _, edges, types, sf1 = P.partners()
rows = P._couple_rows(mate, info, edges, types, sf1)
Ls = sorted([c for c in mate if info[c]["side"] == "L"], key=int)
pid = {c: k for k, c in enumerate(Ls)}
for c in Ls: pid[mate[c]] = pid[c]
NP = len(Ls)
T = np.zeros((2, NP, NP))   # [orientation ipsi=0 contra=1, sender pair, receiver pair] couple totals
for r in rows:
    if r["autapse"]: continue
    o = 0 if info[r["post"]]["side"] == "L" else 1
    T[o, pid[r["pre"]], pid[r["post"]]] = r["n"]           # total only
del rows, edges                                              # nothing per copy is kept
cls = [sf1.loc[info[c]["type"]]["Sensory/inter/motor neuron"] if info[c]["type"] in sf1.index else "other" for c in Ls]
seg = [info[c]["segment"] for c in Ls]
typ = [info[c]["type"] for c in Ls]

def lam_matrix(fam):
    """2NP x 2NP Poisson means. Cell index: L of pair p = p, R of pair p = NP + p. fam: list of lists of pairs."""
    A = T / 2.0
    if fam is not None:
        A = A.copy()
        for F in fam:
            for G in fam:
                for o in (0, 1):
                    blk = A[o][np.ix_(F, G)]
                    if F is G and o == 0 and len(F) > 1:
                        off = ~np.eye(len(F), dtype=bool)
                        v = blk[off].mean(); nb = np.full_like(blk, v); np.fill_diagonal(nb, 0.0)
                    else:
                        nb = np.full_like(blk, blk.mean())
                    A[o][np.ix_(F, G)] = nb
    L = np.zeros((2 * NP, 2 * NP))
    L[:NP, :NP] = A[0]; L[NP:, NP:] = A[0]       # ipsi: Lp->Lq and Rp->Rq
    L[:NP, NP:] = A[1]; L[NP:, :NP] = A[1].T * 0 + A[1]  # contra: Lp->Rq and Rp->Lq, same mean
    return L

def couples(C, m):
    """m[p] = index of the right cell paired with left cell p (cell index NP..2NP-1). Returns x, y, cluster."""
    R = np.asarray(m)
    xi = C[:NP, :NP]; yi = C[np.ix_(R, R)]               # Lp->Lq vs mate(p)->mate(q)
    xc = C[:NP][:, R]; yc = C[R][:, :NP]                 # Lp->mate(q) vs mate(p)->Lq
    off = ~np.eye(NP, dtype=bool)
    x = np.concatenate([xi[off], xc.ravel()]); y = np.concatenate([yi[off], yc.ravel()])
    snd = np.concatenate([np.repeat(np.arange(NP), NP).reshape(NP, NP)[off], np.repeat(np.arange(NP), NP)])
    rcv = np.concatenate([np.tile(np.arange(NP), NP).reshape(NP, NP)[off], np.tile(np.arange(NP), NP)])
    return x.astype(float), y.astype(float), snd, rcv

def D_of(x, y, keep=None):
    n = x + y; s = n >= 2
    if keep is not None: s &= keep
    p = M.share(x[s], n[s]); return M.dispersion(x[s], n[s], p), int(s.sum())

def profile_cost(C, m, p, rcell, presence):
    """Dissimilarity between left cell p and candidate right cell rcell, partners mirrored by pairing m."""
    R = np.asarray(m); mirror = np.concatenate([R, np.arange(NP)])   # left q -> mate(q); right -> left
    # outputs of p to all cells, against outputs of rcell to mirrored cells
    out_l = C[p, :]; out_r = C[rcell, mirror]
    in_l = C[:, p]; in_r = C[mirror, rcell]
    a = np.concatenate([out_l, in_l]); b = np.concatenate([out_r, in_r])
    if presence:
        a, b = a >= 1, b >= 1
        u = (a | b).sum(); return 1.0 - ((a & b).sum() / u if u else 1.0)
    return float(((a - b) ** 2).sum())

def match(C, fam, presence, sweeps=3):
    m = list(range(NP, 2 * NP))
    for _ in range(sweeps):
        for F in fam:
            if len(F) < 2: continue
            rc = [m[p] for p in F]
            best, bestc = None, None
            for perm in itertools.permutations(rc):
                cost = sum(profile_cost(C, m, p, r_, presence) for p, r_ in zip(F, perm))
                if bestc is None or cost < bestc: best, bestc = perm, cost
            for p, r_ in zip(F, best): m[p] = r_
    return m

def families(k, share_in_families, rng):
    groups = collections.defaultdict(list)
    for p in range(NP): groups[(cls[p], seg[p])].append(p)
    fam = []
    for g in groups.values():
        g = list(rng.permutation(g))
        nfam = int(round(share_in_families * len(g))) // k * k
        for i in range(0, nfam, k): fam.append([int(v) for v in g[i:i + k]])
        for v in g[nfam:]: fam.append([int(v)])
    return fam

def g2_like_keep(snd, rcv, n_tot_by):
    """Drop couples whose receiver pair is among the 2 strongest receivers of the sender pair, or whose sender
    is among the 2 strongest senders of the receiver (by the model's expected totals). A stand-in for G2."""
    top_r = {p: set(np.argsort(-n_tot_by[p, :])[:2]) for p in range(NP)}
    top_s = {q: set(np.argsort(-n_tot_by[:, q])[:2]) for q in range(NP)}
    return np.array([not (r in top_r[s] or s in top_s[r]) for s, r in zip(snd, rcv)])

res = {}
rng = np.random.default_rng(20261130)
SEEDS = int(sys.argv[3]) if len(sys.argv) > 3 else 100

# baseline and mechanism A (filter)
L0 = lam_matrix(None)
for q in (0.0, 0.05, 0.1, 0.2, "soft0.1", "soft0.2"):
    ds, ns, verd = [], [], []
    for s in range(SEEDS):
        C = rng.poisson(L0)
        m = list(range(NP, 2 * NP))
        x, y, snd, rcv = couples(C, m)
        if q != 0.0:
            nn = x + y; z = np.where(nn >= 1, (x - y) ** 2 / np.maximum(nn, 1), 0.0)
            score = np.zeros(NP); cnt = np.zeros(NP)
            for arr in (snd, rcv):
                np.add.at(score, arr, z); np.add.at(cnt, arr, (nn >= 1).astype(float))
            score = score / np.maximum(cnt, 1)
            if isinstance(q, str):
                qs = float(q[4:]); pr = np.minimum(1.0, qs * score / score.mean())
                drop = set(np.flatnonzero(rng.random(NP) < pr))
            else:
                drop = set(np.argsort(-score)[:int(round(q * NP))])
            keep = np.array([(a not in drop) and (b not in drop) for a, b in zip(snd, rcv)])
        else:
            keep = np.ones(len(x), bool)
        d, nc = D_of(x, y, keep); ds.append(d); ns.append(nc)
        if s < 60:
            sel = keep & ((x + y) >= 2)
            g = M.group_stats(x[sel], y[sel], snd[sel], np.random.default_rng([s, 7]), n_boot=1000, n_sim=1000, classes=False)
            verd.append(g["verdict"])
    res[f"A_filter_drop_{q}"] = {"D_mean": float(np.mean(ds)), "D_sd": float(np.std(ds)), "couples_mean": float(np.mean(ns)),
                                 "share_more_regular_verdict": float(np.mean([v == "more regular than chance" for v in verd])), "verdict_seeds": len(verd)}
    print(f"A q={q}", res[f"A_filter_drop_{q}"], flush=True)

# mechanism B (matching within look-alike families)
for k, share_f, presence in ((2, 1.0, False), (2, 1.0, True), (2, 0.4, False), (2, 0.4, True), (3, 1.0, False), (3, 1.0, True)):
    ds_t, ds_m, ds_m_g2, ns, verd = [], [], [], [], []
    for s in range(SEEDS):
        fam = families(k, share_f, rng)
        Lf = lam_matrix(fam)
        C = rng.poisson(Lf)
        ident = list(range(NP, 2 * NP))
        x, y, snd, rcv = couples(C, ident); ds_t.append(D_of(x, y)[0])
        m = match(C, fam, presence)
        x, y, snd, rcv = couples(C, m)
        d, nc = D_of(x, y); ds_m.append(d); ns.append(nc)
        exp_tot = Lf[:NP, :NP] + Lf[:NP, NP:]
        ds_m_g2.append(D_of(x, y, g2_like_keep(snd, rcv, exp_tot))[0])
        if s < 40:
            sel = (x + y) >= 2
            g = M.group_stats(x[sel], y[sel], snd[sel], np.random.default_rng([s, 8]), n_boot=1000, n_sim=1000, classes=False)
            verd.append(g["verdict"])
    key = f"B_match_k{k}_share{share_f}_{'presence' if presence else 'counts'}"
    res[key] = {"D_true_pairing_mean": float(np.mean(ds_t)), "D_matched_mean": float(np.mean(ds_m)), "D_matched_sd": float(np.std(ds_m)),
                "D_matched_after_G2_like_removal_mean": float(np.mean(ds_m_g2)), "couples_mean": float(np.mean(ns)),
                "share_more_regular_verdict": float(np.mean([v == "more regular than chance" for v in verd])), "verdict_seeds": len(verd)}
    print(key, res[key], flush=True)
OUT.write_text(json.dumps(res, indent=1))
