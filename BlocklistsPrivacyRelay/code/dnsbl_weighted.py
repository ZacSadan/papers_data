"""Address-weighted DNSBL estimate (referee point A1).

The sample takes one random IPv4 address per /24 of each set (every address for sets under 2,000).
The plain hit share weights every /24 equally. Here each sampled /24 is weighted by the number of
the set's addresses in it, which gives the per-address listed share; 95% intervals come from 2,000
bootstrap resamples of the /24 blocks. Also reported: the weighted share without the s5h zone.

Usage: python -I dnsbl_weighted.py <relay sets dir> <dnsbl sample dir> <out.md> <out.tsv>
"""
import csv
import ipaddress
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipsets  # noqa: E402

POLICY = {"spfbl": {"127.0.0.4", "127.0.0.5"}}


def zone_key(zone):
    return "spfbl" if "spfbl" in zone else zone


def listed(zone, ans):
    if not ans or not ans.startswith("127."):
        return False
    return any(c not in POLICY.get(zone_key(zone), set()) for c in ans.split(","))


def block_weights(path):
    iv, _ = ipsets.load_cidr_file(path)
    w = defaultdict(int)
    for a, b in iv:
        x = a
        while x <= b:
            blk = x >> 8
            end = min(b, (blk << 8) | 255)
            w[blk] += end - x + 1
            x = end + 1
    return w, ipsets.size(iv)


def main():
    rel_dir, smp, out_md, out_tsv = sys.argv[1:5]
    tg = defaultdict(list)
    for row in csv.reader(open(os.path.join(smp, "targets.tsv"), encoding="utf-8"), delimiter="\t"):
        if len(row) >= 3 and row[2] == "v4":
            tg[row[0]].append(row[1])
    hit_all, hit_no_s5h = defaultdict(set), defaultdict(set)
    for row in csv.reader(open(os.path.join(smp, "answers.tsv"), encoding="utf-8"), delimiter="\t"):
        if len(row) < 4 or ":" in row[1]:
            continue
        if listed(row[2], row[3]):
            hit_all[row[0]].add(row[1])
            if "s5h" not in row[2]:
                hit_no_s5h[row[0]].add(row[1])
    rng = np.random.default_rng(20261213)
    rows = []
    for s in sorted(tg):
        w, n_addr = block_weights(os.path.join(rel_dir, s + ".txt"))
        ips = tg[s]
        census = n_addr < 2000
        if census:
            wt = np.ones(len(ips))
        else:
            wt = np.array([w[int(ipaddress.IPv4Address(ip)) >> 8] for ip in ips], dtype=float)
        y = np.array([ip in hit_all[s] for ip in ips], dtype=float)
        y2 = np.array([ip in hit_no_s5h[s] for ip in ips], dtype=float)
        unw = y.mean() if len(y) else 0.0
        est = (wt * y).sum() / wt.sum() if len(y) else 0.0
        est2 = (wt * y2).sum() / wt.sum() if len(y) else 0.0
        if census:
            lo = hi = est  # complete enumeration: the observed share, no interval
        elif y.sum() == 0:
            # no hits among k sampled /24s: exact (Clopper-Pearson) 95% upper bound on the share of /24s
            lo, hi = 0.0, 1 - 0.025 ** (1 / len(y))
        else:
            idx = rng.integers(0, len(y), size=(2000, len(y)))
            bs = (wt[idx] * y[idx]).sum(1) / wt[idx].sum(1)
            lo, hi = np.percentile(bs, [2.5, 97.5])
        rows.append((s, n_addr, len(ips), int(y.sum()), unw, est, lo, hi, est2, census))
    with open(out_tsv, "w", encoding="utf-8", newline="\n") as f:
        f.write("set\taddresses\tsampled\thits\tunweighted\tweighted\tlo\thi\tweighted_no_s5h\tcensus\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    L = ["# DNSBL listed share: unweighted vs address-weighted (2026-12-13)", "",
         "Sample: `data/public/dnsbl_sample_2026-12-13` (one random IPv4 per /24; every address for sets < 2,000). "
         "Listed = abuse answer on any of 8 zones (SPFBL .4/.5 are policy, not counted). "
         "Weighted = each sampled /24 weighted by the set's addresses in it (per-address estimate); "
         "Interval = 2,000 bootstrap resamples of the sampled /24 blocks (seed 20261213), a robustness interval "
         "across blocks; with no hits, the exact 95% upper bound 1 - 0.025^(1/k) for k sampled /24s. "
         "Census sets are complete enumerations: observed share, no interval. "
         "Code: `code/dnsbl_weighted.py`.", "",
         "| Set | IPv4 addresses | Sampled | Hits | Unweighted | Weighted (interval) | Weighted without s5h |",
         "|---|---|---|---|---|---|---|"]
    for s, n, k, h, u, e, lo, hi, e2, c in rows:
        ci = "census" if c else f"{lo*100:.2f}–{hi*100:.2f}"
        L.append(f"| {s} | {n:,} | {k:,} | {h} | {u*100:.2f}% | {e*100:.2f}% ({ci}) | {e2*100:.2f}% |")
    vpn = [r for r in rows if r[0].startswith("vendor_vpn_")]
    if vpn:
        ws = sorted(r[5] for r in vpn)
        L += ["", f"Commercial VPN sets: {len(vpn)}; weighted median {np.median(ws)*100:.1f}%, "
              f"range {ws[0]*100:.1f}–{ws[-1]*100:.1f}%."]
    open(out_md, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L[-len(rows) - 3:]))


if __name__ == "__main__":
    main()
