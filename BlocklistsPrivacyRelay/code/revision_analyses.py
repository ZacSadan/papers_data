"""Analyses for the referee revision (referee_reports/response_plan.md), public data only, offline.

Usage: python -I revision_analyses.py <public_dir> <relay_sets_dir> <apple_city_csv.gz> <out_md>

Sections:
  B4/B5  abuse-union share without FireHOL level 4, without StopForumSpam, without both
  A3-i   before/after: Apple addresses that joined in 2025, on StopForumSpam 365d before joining (2024-12-07
         capture) and now; the 2023 cohort as reference
  A3-ii  addresses that left the relay, by time since leaving
  A3-iii logistic regression: listed ~ operator + log2 pool size + cohort + country (cluster-robust SE by /24)
  A3-iv  bootstrap CIs for the cohort table and for the per-operator neighbour ratios
  A5     city pools with normalised names (case, spaces); blank cities flagged
"""
import csv
import glob
import gzip
import ipaddress
import os
import sys
from collections import defaultdict
from datetime import date

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_lists as cl  # noqa: E402
import deep_findings as df  # noqa: E402
import ipsets  # noqa: E402
import summarize_cross as sc  # noqa: E402

SNAP = date(2026, 12, 13)
B = 2000
rng = np.random.default_rng(20261213)


def abuse_lists(pub):
    out = []
    for name, kind, cat, path in [*cl.firehol_lists(pub), *cl.direct_lists(pub)]:
        if sc.FAMILY.get(cat) != "abuse" or name.startswith(sc.EXCLUDE):
            continue
        ranges = any(k in name or k in os.path.basename(path) for k in cl.RANGE_FILES)
        out.append((name, ipsets.parse_text(ipsets.read_bytes(path), ranges=ranges)[0]))
    return out


def union(lists, drop=lambda n: False):
    iv = []
    for n, x in lists:
        if not drop(n):
            iv.extend(x)
    return ipsets.merge(iv)


def expand(iv):
    return np.concatenate([np.arange(a, b + 1, dtype=np.int64) for a, b in iv]) if iv else np.zeros(0, np.int64)


def member(addrs, iv):
    if not iv:
        return np.zeros(len(addrs), bool)
    s = np.array([a for a, _ in iv], np.int64)
    e = np.array([b for _, b in iv], np.int64)
    i = np.searchsorted(s, addrs, side="right") - 1
    ok = i >= 0
    res = np.zeros(len(addrs), bool)
    res[ok] = addrs[ok] <= e[i[ok]]
    return res


def boot_share_blocks(addrs, y):
    """Share and 95% CI, resampling /24 blocks."""
    blk = addrs >> 8
    u, inv = np.unique(blk, return_inverse=True)
    t = np.bincount(inv).astype(float)
    h = np.bincount(inv, weights=y.astype(float))
    if len(u) < 2:
        return y.mean(), np.nan, np.nan
    idx = rng.integers(0, len(u), size=(B, len(u)))
    s = h[idx].sum(1) / t[idx].sum(1)
    return h.sum() / t.sum(), np.percentile(s, 2.5), np.percentile(s, 97.5)


def blocks(iv, ab):
    t, h = df.per24(iv), df.per24(ipsets.intersect(iv, ab))
    k = sorted(t)
    return np.array([t[x] for x in k], float), np.array([h.get(x, 0) for x in k], float)


def boot_ratio(t1, h1, t2, h2):
    i1 = rng.integers(0, len(t1), size=(B, len(t1)))
    i2 = rng.integers(0, len(t2), size=(B, len(t2)))
    r = (h1[i1].sum(1) / t1[i1].sum(1)) / np.maximum(h2[i2].sum(1) / t2[i2].sum(1), 1e-12)
    return (h1.sum() / t1.sum()) / (h2.sum() / t2.sum()), np.percentile(r, 2.5), np.percentile(r, 97.5)


def logit(X, y, groups, ridge=1e-3, iters=50):
    b = np.zeros(X.shape[1])
    pen = np.full(X.shape[1], ridge)
    pen[0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(X @ b)))
        w = p * (1 - p)
        H = (X * w[:, None]).T @ X + np.diag(pen)
        g = X.T @ (y - p) - pen * b
        step = np.linalg.solve(H, g)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    p = 1 / (1 + np.exp(-(X @ b)))
    Hinv = np.linalg.inv((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen))
    sc_ = X * (y - p)[:, None]
    _, inv = np.unique(groups, return_inverse=True)
    S = np.zeros((inv.max() + 1, X.shape[1]))
    np.add.at(S, inv, sc_)
    V = Hinv @ (S.T @ S) @ Hinv
    return b, np.sqrt(np.diag(V))


def vdate(path):
    return date.fromisoformat(os.path.basename(path)[:10])


def main():
    pub, rel_dir, city_csv, out = sys.argv[1:5]
    L = ["# Referee-revision analyses (2026-12-13, public data)", "",
         "Code: `code/revision_analyses.py`. Abuse = the same 113-list union as the paper. "
         f"Bootstrap: {B} resamples of /24 blocks, seed 20261213.", ""]
    print("lists ...", flush=True)
    lists = abuse_lists(pub)
    is_l4 = lambda n: n == "firehol__firehol_level4"  # noqa: E731
    is_sfs = lambda n: "stopforumspam" in n or n.startswith("direct__sfs_")  # noqa: E731
    ab = union(lists)
    variants = [("All abuse lists", ab), ("Without FireHOL level 4", union(lists, is_l4)),
                ("Without StopForumSpam", union(lists, is_sfs)),
                ("Without both", union(lists, lambda n: is_l4(n) or is_sfs(n)))]
    sets = ["relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_relay_google_vpn",
            "vendor_relay_chrome_ip_protection", "vendor_swg_zscaler", "vendor_swg_cisco_umbrella_sig",
            "asn_swg__iboss", "vendor_swg_netskope_shared", "vendor_swg_ms_global_secure_access",
            "vendor_swg_fortisase", "vendor_control_starlink", "vendor_tor_exits_bulk"]
    rel = {k: df.load_rel(rel_dir, k)[0] for k in sets}
    L += ["## B4 / B5. Abuse-union share with and without the dominant lists", "",
          f"Lists in the union: {len(lists)} ({sum(is_l4(n) for n, _ in lists)} FireHOL level 4, "
          f"{sum(is_sfs(n) for n, _ in lists)} StopForumSpam variants: "
          + ", ".join(n for n, _ in lists if is_sfs(n)) + ").", "",
          "| Set | IPv4 | " + " | ".join(v for v, _ in variants) + " |", "|---|---|" + "---|" * len(variants)]
    for k in sets:
        n = ipsets.size(rel[k])
        cells = [f"{ipsets.size(ipsets.intersect(rel[k], u)) / n:.3%}" for _, u in variants]
        L.append(f"| {k} | {n:,} | " + " | ".join(cells) + " |")

    # Apple per-address frame
    print("apple history ...", flush=True)
    apple = rel["relay_apple_icloud"]
    A = expand(apple)
    listed = member(A, ab)
    vers = sorted(glob.glob(os.path.join(pub, "feeds/git_history/relay_apple_hroost/*.txt")))
    vsets = [(vdate(p), ipsets.parse_text(ipsets.read_bytes(p))[0]) for p in vers]
    vsets = [(d, s) for d, s in vsets if ipsets.size(s) > 10000]
    ever = ipsets.merge([x for _, s in vsets for x in s])
    U = expand(ever)
    first = np.full(len(U), -1)
    last = np.full(len(U), -1)
    for i, (_, s) in enumerate(vsets):
        m = member(U, s)
        first[(first < 0) & m] = i
        last[m] = i
    dates = [d for d, _ in vsets]
    pos = np.searchsorted(U, A)
    a_first = first[pos]
    cohort_year = np.array([dates[i].year for i in a_first])

    sfs_now_path = os.path.join(pub, "feeds/firehol/blocklist-ipsets/stopforumspam_365d.ipset")
    sfs_now = ipsets.parse_text(ipsets.read_bytes(sfs_now_path))[0]
    cap = sorted(glob.glob(os.path.join(pub, "feeds/wayback_monthly/sfs_listed_365/*.bin")))[0]
    sfs_then = ipsets.parse_text(ipsets.read_bytes(cap))[0]
    cap_d = os.path.basename(cap)[:8]
    then_A, now_A = member(A, sfs_then), member(A, sfs_now)
    L += ["", f"## A3-i. Before / after joining: StopForumSpam 365d on {cap_d[:4]}-{cap_d[4:6]}-{cap_d[6:]} vs {SNAP}", "",
          "Current Apple IPv4 addresses by the year they first appear in the mirror (versions with > 10,000 addresses). "
          "For the 2025 cohort the archived capture predates joining (its 365-day window covers the year before), "
          "and the current list's window (2025-12 to 2026-12) falls after joining.", "",
          "| Cohort | IPv4 | Listed then | Listed now | then & now | then only | now only |", "|---|---|---|---|---|---|---|"]
    for y in sorted(set(cohort_year)):
        m = cohort_year == y
        t, nw = then_A[m], now_A[m]
        L.append(f"| {y} | {m.sum():,} | {t.sum():,} ({t.mean():.2%}) | {nw.sum():,} ({nw.mean():.2%}) | "
                 f"{(t & nw).sum():,} | {(t & ~nw).sum():,} | {(~t & nw).sum():,} |")

    # A3-ii leavers
    cur = member(U, apple)
    gone = ~cur & (first >= 0)
    left_idx = last[gone] + 1  # first version without it
    left_date = np.array([dates[min(i, len(dates) - 1)] for i in left_idx])
    months = np.array([(SNAP - d).days / 30.44 for d in left_date])
    G = U[gone]
    g_ab, g_sfs = member(G, ab), member(G, sfs_now)
    L += ["", "## A3-ii. Addresses that left the relay, by time since leaving", "",
          "Leaving date = the first mirror version without the address. On a 365-day list, an address that left more "
          "than 12 months ago can be listed only for reports made after it left.", "",
          "| Left | IPv4 | Abuse union | StopForumSpam 365d |", "|---|---|---|---|"]
    for lo, hi, lab in [(0, 6, "< 6 months ago"), (6, 12, "6–12 months"), (12, 24, "12–24 months"), (24, 999, "> 24 months")]:
        m = (months >= lo) & (months < hi)
        if m.sum():
            L.append(f"| {lab} | {m.sum():,} | {g_ab[m].sum():,} ({g_ab[m].mean():.2%}) | {g_sfs[m].sum():,} ({g_sfs[m].mean():.2%}) |")
    L.append(f"| All leavers | {gone.sum():,} | {g_ab.sum():,} ({g_ab.mean():.2%}) | {g_sfs.sum():,} ({g_sfs.mean():.2%}) |")

    # A3-iv cohort CIs
    L += ["", "## A3-iv. Cohort shares (abuse union) with bootstrap CIs over /24 blocks", "",
          "| Cohort | IPv4 | Listed | 95% CI |", "|---|---|---|---|"]
    for y in sorted(set(cohort_year)):
        m = cohort_year == y
        s, lo, hi = boot_share_blocks(A[m], listed[m])
        L.append(f"| {y} | {m.sum():,} | {s:.2%} | {lo:.2%}–{hi:.2%} |")
    s, lo, hi = boot_share_blocks(G, g_ab)
    L.append(f"| Left | {len(G):,} | {s:.2%} | {lo:.2%}–{hi:.2%} |")

    print("asn ...", flush=True)
    asn = df.load_asn(pub)
    allrelay = ipsets.merge(apple + rel["relay_cloudflare_egress_not_apple"] + rel["vendor_relay_google_vpn"])
    L += ["", "## A3-iv. Relay vs rest of the same ASN, ratio with 95% CI", "", "| Comparison | Relay | Rest | Ratio | 95% CI |",
          "|---|---|---|---|---|"]
    for label, num, rk in [("Apple on Cloudflare AS13335", 13335, "relay_apple_icloud"),
                           ("Apple on Fastly AS54113", 54113, "relay_apple_icloud"),
                           ("Apple on Akamai AS36183", 36183, "relay_apple_icloud")]:
        sp = df.asn_space(asn, num)
        r = ipsets.intersect(rel[rk], sp)
        nb = ipsets.subtract(sp, allrelay)
        t1, h1 = blocks(r, ab)
        t2, h2 = blocks(nb, ab)
        x, lo, hi = boot_ratio(t1, h1, t2, h2)
        L.append(f"| {label} | {h1.sum() / t1.sum():.2%} | {h2.sum() / t2.sum():.3%} | {x:.0f}× | {lo:.0f}×–{hi:.0f}× |")

    # operator per address
    op = np.full(len(A), "other", dtype=object)
    for (num, nm), iv in df.split_by_asn(apple, asn).items():
        lab = {36183: "Akamai AS36183", 20940: "Akamai AS20940", 13335: "Cloudflare", 54113: "Fastly"}.get(num, "other")
        op[member(A, iv)] = lab

    # A5 city pools
    print("cities ...", flush=True)
    rows = []
    with gzip.open(city_csv, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["AddressFamily"] != "InterNetwork":
                continue
            n = ipaddress.IPv4Network(r["IPRange"], strict=False)
            rows.append((int(n.network_address), int(n.broadcast_address), r["Country"], r["LanguageCode"], r["City"]))
    raw_keys, norm_keys = set(), set()
    pool_of = {}
    for lo, hi, c, reg, ci in rows:
        raw_keys.add((c, reg, ci))
        nk = (c.strip().upper(), " ".join(reg.split()).casefold(), " ".join(ci.split()).casefold() or "(blank)")
        norm_keys.add(nk)
        pool_of[(lo, hi)] = nk
    rows.sort()
    starts = np.array([r[0] for r in rows], np.int64)
    ends = np.array([r[1] for r in rows], np.int64)
    i = np.searchsorted(starts, A, side="right") - 1
    inpool = (i >= 0) & (A <= ends[np.maximum(i, 0)])
    pool_key = np.empty(len(A), dtype=object)
    for n_, (j, ok) in enumerate(zip(i, inpool)):
        pool_key[n_] = pool_of[(rows[j][0], rows[j][1])] if ok else None
    tot, hit = defaultdict(int), defaultdict(int)
    for k, y in zip(pool_key[inpool], listed[inpool]):
        tot[k] += 1
        hit[k] += int(y)
    shares = np.array([hit[k] / tot[k] for k in tot])
    blank = [k for k in tot if k[2] == "(blank)"]
    L += ["", "## A5. Apple IPv4 city pools with normalised names", "",
          f"Pools before normalisation (country, region, city as written): {len(raw_keys):,}; after case and space "
          f"normalisation: {len(norm_keys):,}. Pools with a blank city: {len(blank)} "
          f"({sum(tot[k] for k in blank):,} addresses). Apple addresses inside a city-CSV prefix: {inpool.sum():,} of {len(A):,}.", "",
          f"Listed share of a pool (current addresses only): median {np.median(shares):.2%}, p90 {np.percentile(shares, 90):.2%}, "
          f"p99 {np.percentile(shares, 99):.2%}; pools with ≥ 1 listed: {(shares > 0).sum():,} of {len(shares):,}.", "",
          "| Addresses per pool | Pools | Listed share | Pools ≥ 5% | Pools ≥ 20% |", "|---|---|---|---|---|"]
    for a, b in [(1, 2), (3, 8), (9, 32), (33, 128), (129, 512), (513, 10 ** 9)]:
        ks = [k for k in tot if a <= tot[k] <= b]
        if ks:
            n = sum(tot[k] for k in ks); h = sum(hit[k] for k in ks)
            L.append(f"| {a}–{b if b < 10 ** 9 else '∞'} | {len(ks):,} | {h / n:.2%} | "
                     f"{sum(hit[k] / tot[k] >= 0.05 for k in ks):,} | {sum(hit[k] / tot[k] >= 0.2 for k in ks):,} |")

    # A5b: from addresses to sessions (illustration; assumes each session draws an exit uniformly and
    # independently from its city pool; real selection is not uniform and exits persist across sessions)
    keys = list(tot)
    sz = np.array([tot[k] for k in keys], float)
    sh = np.array([hit[k] / tot[k] for k in keys])
    L += ["", "## A5b. From listed addresses to sessions (illustration)", "",
          "Assumption: every session draws its exit uniformly and independently from the user's city pool. "
          "Real selection is not uniform and an exit is kept for a while, so read this as an order of magnitude. "
          "Pool weight: equal per pool, or by addresses (if Apple sizes pools by demand, a proxy for users).", "",
          f"One session: {sh.mean():.2%} (pools equal), {(sh * sz).sum() / sz.sum():.2%} (address-weighted) "
          f"= about 1 in {1 / ((sh * sz).sum() / sz.sum()):.0f}.", "",
          "| Independent exits drawn | P(≥ 1 listed exit), pools equal | address-weighted | pools where P ≥ 50% |",
          "|---|---|---|---|"]
    for n in (1, 10, 30, 100, 365):
        p = 1 - (1 - sh) ** n
        L.append(f"| {n} | {p.mean():.1%} | {(p * sz).sum() / sz.sum():.1%} | {(p >= 0.5).mean():.1%} |")

    # A3-iii regression
    print("regression ...", flush=True)
    m = inpool
    size = np.array([tot[k] for k in pool_key[m]], float)
    ctry = np.array([k[0] for k in pool_key[m]], dtype=object)
    top = [c for c, _ in sorted(defaultdict(int, {c: (ctry == c).sum() for c in set(ctry)}).items(), key=lambda kv: -kv[1])[:10]]
    coh = cohort_year[m]
    cols, names = [np.ones(m.sum())], ["intercept"]
    for lab in ["Akamai AS20940", "Cloudflare", "Fastly"]:
        cols.append((op[m] == lab).astype(float)); names.append(f"operator: {lab} (vs Akamai AS36183)")
    cols.append(np.log2(size)); names.append("log2 pool size (addresses)")
    for y, lab in [(2024, "2024"), (2025, "2025–2026")]:
        cols.append(((coh == y) | ((coh == 2026) & (y == 2025))).astype(float)); names.append(f"cohort {lab} (vs 2023)")
    base = top[0]
    for c in top[1:]:
        cols.append((ctry == c).astype(float)); names.append(f"country {c} (vs {base})")
    cols.append((~np.isin(ctry, top)).astype(float)); names.append(f"country: other (vs {base})")
    keep = op[m] != "other"
    X = np.column_stack(cols)[keep]
    y = listed[m][keep].astype(float)
    grp = (A[m] >> 8)[keep]
    b, se = logit(X, y, grp)
    L += ["", "## A3-iii. Logistic regression: abuse-listed ~ operator + pool size + cohort + country", "",
          f"Apple IPv4 addresses in a city pool with a known operator: {len(y):,}; listed: {int(y.sum()):,}. "
          f"Countries: the 10 with most addresses (base {base}) and 'other'. Cluster-robust standard errors by /24; "
          "ridge 1e-3 on the slopes for stability. Odds ratios with 95% Wald intervals.", "",
          "| Term | Odds ratio | 95% CI |", "|---|---|---|"]
    for nm, bb, s in zip(names, b, se):
        if nm == "intercept":
            continue
        L.append(f"| {nm} | {np.exp(bb):.2f} | {np.exp(bb - 1.96 * s):.2f}–{np.exp(bb + 1.96 * s):.2f} |")

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
