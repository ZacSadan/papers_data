"""T6 bootstrap CIs over /24 pools, and T1 Apple city pools (public f-bader CSV with cities).

Usage: python -I robustness.py <public_dir> <relay_sets_dir> <apple_city_csv.gz> <out_md>
"""
import csv
import gzip
import ipaddress
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_lists as cl  # noqa: E402
import deep_findings as df  # noqa: E402
import ipsets  # noqa: E402

B = 2000
rng = np.random.default_rng(7)


def pools(iv, ab):
    tot = df.per24(iv)
    hit = df.per24(ipsets.intersect(iv, ab))
    keys = sorted(tot)
    return np.array([tot[k] for k in keys], float), np.array([hit.get(k, 0) for k in keys], float)


def boot_share(t, h):
    idx = rng.integers(0, len(t), size=(B, len(t)))
    s = h[idx].sum(1) / t[idx].sum(1)
    return h.sum() / t.sum(), np.percentile(s, 2.5), np.percentile(s, 97.5)


def boot_ratio(t1, h1, t2, h2):
    i1 = rng.integers(0, len(t1), size=(B, len(t1)))
    i2 = rng.integers(0, len(t2), size=(B, len(t2)))
    r = (h1[i1].sum(1) / t1[i1].sum(1)) / np.maximum(h2[i2].sum(1) / t2[i2].sum(1), 1e-12)
    return (h1.sum() / t1.sum()) / (h2.sum() / t2.sum()), np.percentile(r, 2.5), np.percentile(r, 97.5)


def main():
    pub, rel_dir, city_csv, out = sys.argv[1:5]
    ab = df.abuse_union(pub)
    abc = cl.coverage_fn(ab)
    asn = df.load_asn(pub)
    rel = {k: df.load_rel(rel_dir, k)[0] for k in df.FOCUS}
    L = ["# Robustness (T6) and Apple city pools (T1)", "", f"Bootstrap: {B} resamples of /24 pools; 95% percentile intervals.", "",
         "## T6. Abuse-union share with 95% CI", "", "| Set | /24 pools | Share | 95% CI |", "|---|---|---|---|"]
    for k in df.FOCUS:
        t, h = pools(rel[k], ab)
        s, lo, hi = boot_share(t, h)
        L.append(f"| {df.SHORT[k]} | {len(t):,} | {s:.2%} | {lo:.2%} – {hi:.2%} |")
    parts = df.split_by_asn(rel["relay_apple_icloud"], asn)
    for (num, nm), iv in sorted(parts.items(), key=lambda kv: -ipsets.size(kv[1])):
        if ipsets.size(iv) < 1000:
            continue
        t, h = pools(iv, ab)
        s, lo, hi = boot_share(t, h)
        L.append(f"| Apple on AS{num} ({nm.split(' ')[0]}) | {len(t):,} | {s:.2%} | {lo:.2%} – {hi:.2%} |")
    L += ["", "## T6. Relay vs neighbours in the same /16s, ratio with 95% CI", "",
          "| Set | Ratio | 95% CI |", "|---|---|---|"]
    allrelay = ipsets.merge(rel["relay_apple_icloud"] + rel["relay_cloudflare_egress_not_apple"] + rel["vendor_relay_google_vpn"])
    for k in ["relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_relay_google_vpn"]:
        r = rel[k]
        s16 = ipsets.merge([((lo >> 16) << 16, ((hi >> 16) << 16) | 0xFFFF) for lo, hi in r])
        nb = ipsets.subtract(s16, allrelay)
        t1, h1 = pools(r, ab)
        t2, h2 = pools(nb, ab)
        x, lo, hi = boot_ratio(t1, h1, t2, h2)
        L.append(f"| {df.SHORT[k]} | {x:.1f}× | {lo:.1f}× – {hi:.1f}× |")

    # T1: city pools
    rows = []
    with gzip.open(city_csv, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["AddressFamily"] != "InterNetwork":
                continue
            n = ipaddress.IPv4Network(r["IPRange"], strict=False)
            rows.append((int(n.network_address), int(n.broadcast_address), r["Country"], r["LanguageCode"], r["City"]))
    city = defaultdict(lambda: [0, 0])
    country = defaultdict(lambda: [0, 0, set()])
    for lo, hi, c, reg, ci in rows:
        n = hi - lo + 1
        h = cl.overlap_v4(abc, np.array([[lo, hi]], dtype=np.int64))
        key = (c, reg, ci or "(none)")
        city[key][0] += n; city[key][1] += h
        country[c][0] += n; country[c][1] += h; country[c][2].add(key)
    tot = sum(v[0] for v in city.values()); hit = sum(v[1] for v in city.values())
    L += ["", "## T1. Apple relay pools by city (public CSV with cities, f-bader mirror)", "",
          f"IPv4 prefixes: {len(rows):,}; addresses: {tot:,}; listed (abuse union): {hit:,} ({hit / tot:.2%}); "
          f"cities (country, region, city): {len(city):,}; countries: {len(country)}.", "",
          "A relay user in a city exits from that city's pool, and the egress rotates inside it. "
          "So the listed share of a city's pool is the chance that a session gets a listed exit.", "",
          "| Pool size (IPv4 addresses per city) | Cities | Addresses | Listed share | Cities with ≥ 1 listed | Cities ≥ 5% listed | Cities ≥ 20% listed |",
          "|---|---|---|---|---|---|---|"]
    bins = [(1, 2), (3, 8), (9, 32), (33, 128), (129, 512), (513, 10 ** 9)]
    for a, b in bins:
        cs = [v for v in city.values() if a <= v[0] <= b]
        if not cs:
            continue
        n = sum(v[0] for v in cs); h = sum(v[1] for v in cs)
        L.append(f"| {a}–{b if b < 10 ** 9 else '∞'} | {len(cs):,} | {n:,} | {h / n:.2%} | {sum(1 for v in cs if v[1]):,} | "
                 f"{sum(1 for v in cs if v[1] / v[0] >= 0.05):,} | {sum(1 for v in cs if v[1] / v[0] >= 0.2):,} |")
    shares = np.array([v[1] / v[0] for v in city.values()])
    L += ["", f"Per-city chance of a listed exit: median {np.median(shares):.2%}, p90 {np.percentile(shares, 90):.2%}, "
          f"p99 {np.percentile(shares, 99):.2%}, max {shares.max():.2%}. "
          f"Cities with any listed address: {(shares > 0).sum():,} of {len(shares):,}.", ""]
    L += ["| Country | IPv4 | Listed share | Cities |", "|---|---|---|---|"]
    for c, v in sorted(country.items(), key=lambda kv: -kv[1][0])[:15]:
        L.append(f"| {c} | {v[0]:,} | {v[1] / v[0]:.2%} | {len(v[2]):,} |")
    top = sorted(((v[1] / v[0], v[0], k) for k, v in city.items() if v[0] >= 8), reverse=True)[:10]
    L += ["", "Most exposed city pools (≥ 8 addresses):", "", "| City | Pool | Listed share |", "|---|---|---|"]
    for s, n, k in top:
        L.append(f"| {k[2]}, {k[1]} ({k[0]}) | {n} | {s:.1%} |")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
