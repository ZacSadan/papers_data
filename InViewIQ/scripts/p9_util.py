"""Shared statistics helpers for the referee re-analysis (domain bootstrap, sign-flip test, Holm)."""
import itertools
import numpy as np


def cluster_boot(diff, cl, B=2000, seed=0):
    rs = np.random.default_rng(seed); u = np.unique(cl); idx = {g: np.where(cl == g)[0] for g in u}
    bs = [diff[np.concatenate([idx[g] for g in rs.choice(u, len(u))])].mean() for _ in range(B)]
    return [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]


def signflip_p(diff, cl, B=20000, seed=0):
    """paired permutation test over clusters: H0 = the sign of each cluster's summed difference is exchangeable."""
    u = np.unique(cl); D = np.array([diff[cl == g].sum() for g in u]); T = abs(D.sum())
    if len(u) <= 16:
        sims = np.array([abs((np.array(s) * D).sum()) for s in itertools.product([-1, 1], repeat=len(u))])
    else:
        rs = np.random.default_rng(seed); sims = np.abs((rs.choice([-1, 1], size=(B, len(u))) * D).sum(1))
    return float(np.mean(sims >= T - 1e-12))


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); k = len(ps); adj = np.empty(k); run = 0
    for r, i in enumerate(o): run = max(run, min(1, (k - r) * ps[i])); adj[i] = run
    return adj
