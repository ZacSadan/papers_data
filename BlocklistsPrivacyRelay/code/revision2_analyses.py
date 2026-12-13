"""Analyses for referee round 2 (referee_reports/response_plan.md, Round 2), public data only.

Usage: python -I revision2_analyses.py <public_dir> <relay_sets_dir> <apple_city_csv.gz> <out_md>

Sections:
  R1  exposure by list type: StopForumSpam, network-drop lists (FireHOL levels 1-3, Spamhaus DROP/EDROP),
      all other abuse lists; with the session reading (address-weighted, uniform selection)
  R2  StopForumSpam API confidence thresholds (10 / 25 / 50) and the abuse union with StopForumSpam thresholded
  R3  StopForumSpam 365d list size and control-set shares on the 2024-12-07 capture vs the snapshot
  R4  cohorts: windows, mirror filter, cohort x operator composition, full-window restriction
  R5  routing history (RIPEstat) of the 2025 cohort before joining, and of the leavers now
  R6  logistic regression, full table: variants (baseline, no blank-city pools, full-window cohorts,
      StopForumSpam-only and non-StopForumSpam outcomes), clustering by /24, by city pool and two-way; AUC
  R7  merged union: downloadable abuse lists + abuse-type firewall feeds (UCEPROTECT L1-L3 etc.)
"""
import csv
import glob
import gzip
import ipaddress
import json
import os
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import date

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deep_findings as df  # noqa: E402
import ipsets  # noqa: E402
import revision_analyses as ra  # noqa: E402

SNAP = date(2026, 12, 13)
FH = "feeds/firehol/blocklist-ipsets"
FW = "feeds/firewall_feeds/2026-12-13"


def load(pub, rel):
    return ipsets.parse_text(ipsets.read_bytes(os.path.join(pub, rel)))[0]


def share(iv, u):
    n = ipsets.size(iv)
    return ipsets.size(ipsets.intersect(iv, u)) / n if n else 0.0


def fit(X, y, ridge=1e-3, iters=60):
    b = np.zeros(X.shape[1])
    pen = np.full(X.shape[1], ridge)
    pen[0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(X @ b)))
        H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(pen)
        step = np.linalg.solve(H, X.T @ (y - p) - pen * b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    p = 1 / (1 + np.exp(-(X @ b)))
    Hinv = np.linalg.inv((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen))
    return b, p, Hinv


def meat(X, y, p, groups):
    _, inv = np.unique(groups, return_inverse=True)
    S = np.zeros((inv.max() + 1, X.shape[1]))
    np.add.at(S, inv, X * (y - p)[:, None])
    return S.T @ S


def auc(y, p):
    order = np.argsort(p)
    r = np.empty(len(p))
    r[order] = np.arange(1, len(p) + 1)
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def mcfadden(y, p):
    ll = (y * np.log(p) + (1 - y) * np.log(1 - p)).sum()
    p0 = y.mean()
    ll0 = (y * np.log(p0) + (1 - y) * np.log(1 - p0)).sum()
    return 1 - ll / ll0


def ripestat(prefix, start, end, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    fn = os.path.join(cache_dir, prefix.replace("/", "_") + f"_{start}_{end}.json")
    if not os.path.exists(fn):
        url = (f"https://stat.ripe.net/data/routing-history/data.json?resource={prefix}"
               f"&starttime={start}&endtime={end}&sourceapp=research-blocklist-measurement")
        for k in range(4):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    data = r.read()
                break
            except Exception:
                time.sleep(5 * (k + 1))
        else:
            return None
        open(fn, "wb").write(data)
        time.sleep(0.5)
    return json.load(open(fn, encoding="utf-8"))


def routed(js, block, start, end, min_peers=10):
    """Origins that announced a prefix covering `block` (equal or less specific, /8 or longer) during the window."""
    net = ipaddress.ip_network(block)
    org = set()
    for o in js["data"].get("by_origin", []):
        for pr in o["prefixes"]:
            pn = ipaddress.ip_network(pr["prefix"])
            if pn.version != 4 or pn.prefixlen < 8 or not net.subnet_of(pn):
                continue
            for t in pr["timelines"]:
                if t["starttime"][:10] <= end and t["endtime"][:10] >= start and t["full_peers_seeing"] >= min_peers:
                    org.add(int(o["origin"]))
    return org


def to_cidrs(addrs):
    out = []
    for a, b in ipsets.merge([(int(x), int(x)) for x in addrs]):
        out += [str(n) for n in ipaddress.summarize_address_range(ipaddress.IPv4Address(a), ipaddress.IPv4Address(b))]
    return out


def main():
    pub, rel_dir, city_csv, out = sys.argv[1:5]
    L = ["# Referee round 2 analyses (2026-12-13 snapshot, public data)", "",
         "Code: `code/revision2_analyses.py`. Abuse = the 113-list union used in the paper.", ""]
    lists = ra.abuse_lists(pub)
    is_sfs = lambda n: "stopforumspam" in n or n.startswith("direct__sfs_")  # noqa: E731
    ab = ra.union(lists)
    sfs_u = ra.union(lists, lambda n: not is_sfs(n))
    nonsfs_u = ra.union(lists, is_sfs)
    drop_u = ipsets.merge(load(pub, f"{FH}/spamhaus_drop.netset") + load(pub, f"{FH}/spamhaus_edrop.netset"))
    lvl = {i: load(pub, f"{FH}/firehol_level{i}.netset") for i in (1, 2, 3)}
    net_u = ipsets.merge(lvl[1] + lvl[2] + lvl[3] + drop_u)
    sets = [("Apple", "relay_apple_icloud"), ("Cloudflare WARP / Zero Trust", "relay_cloudflare_egress_not_apple"),
            ("VPN by Google", "vendor_relay_google_vpn"), ("Starlink", "vendor_control_starlink"),
            ("Tor", "vendor_tor_exits_bulk")]
    rel = {k: df.load_rel(rel_dir, k)[0] for _, k in sets}

    # R1
    L += ["## R1. Exposure by list type", "",
          "Network-drop lists = FireHOL levels 1-3 and Spamhaus DROP/EDROP (lists published for firewall use). "
          "Under uniform exit selection the address-weighted share is also the share of sessions.", "",
          "| Set | All abuse (113) | StopForumSpam lists | Abuse without StopForumSpam | Network-drop lists | "
          "1 session in ... (all abuse) | 1 in ... (without StopForumSpam) | 1 in ... (network-drop) |",
          "|---|---|---|---|---|---|---|---|"]
    one_in = lambda x: f"{1 / x:,.0f}" if x > 0 else "never"  # noqa: E731
    for lab, k in sets:
        v = [share(rel[k], u) for u in (ab, sfs_u, nonsfs_u, net_u)]
        L.append(f"| {lab} | {v[0]:.3%} | {v[1]:.3%} | {v[2]:.3%} | {v[3]:.4%} | {one_in(v[0])} | {one_in(v[2])} | {one_in(v[3])} |")
    L += ["", "pfBlockerNG's default (wizard) group: < 0.01% of every relay set (results/firewall_feeds_2026-12-13.md)."]

    # R2 StopForumSpam confidence
    apple = rel["relay_apple_icloud"]
    A = ra.expand(apple)
    nonsfs_A = ra.member(A, nonsfs_u)
    L += ["", "## R2. StopForumSpam API confidence thresholds (lookups of 2026-12-13)", "",
          "Targets: every Apple, WARP and Google VPN address on StopForumSpam's downloadable lists, and samples of "
          "600 Starlink and 200 Tor addresses. Share = addresses at or above the threshold / all addresses of the set "
          "(for Starlink and Tor: share of the sampled listed addresses).", "",
          "| Set | Looked up | Appears | conf ≥ 10 | conf ≥ 25 | conf ≥ 50 | median confidence |", "|---|---|---|---|---|---|---|"]
    conf_ips = {}
    for p in sorted(glob.glob(os.path.join(pub, "sfs_api/sfs_*.tsv"))):
        k = os.path.basename(p)[4:-4]
        r = list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
        hit = [x for x in r if x["appears"] == "1"]
        cf = np.array([float(x["confidence"] or 0) for x in hit])
        conf_ips[k] = {x["ip"]: float(x["confidence"] or 0) for x in hit}
        denom = ipsets.size(df.load_rel(rel_dir, k)[0]) if k in ("relay_apple_icloud", "relay_cloudflare_egress_not_apple",
                                                                  "vendor_relay_google_vpn") else len(r)
        cells = [f"{(cf >= t).sum():,} ({(cf >= t).sum() / denom:.3%})" for t in (10, 25, 50)]
        L.append(f"| {k} | {len(r):,} | {len(hit):,} | " + " | ".join(cells) + f" | {np.median(cf) if len(cf) else 0:.1f} |")
    L += ["", "Apple abuse union with StopForumSpam counted only above a confidence threshold:", "",
          "| StopForumSpam counted | Apple listed | Share | 1 session in ... |", "|---|---|---|---|"]
    ac = conf_ips.get("relay_apple_icloud", {})
    for t in (0, 10, 25, 50, None):
        if t is None:
            m = nonsfs_A
            lab = "not at all"
        else:
            keep = np.array(sorted(ipsets.ip2int(ip) for ip, c in ac.items() if c >= t), np.int64)
            m = nonsfs_A | np.isin(A, keep)
            lab = "all reports (API)" if t == 0 else f"confidence ≥ {t}"
        L.append(f"| {lab} | {m.sum():,} | {m.mean():.3%} | {one_in(m.mean())} |")

    # R3 list growth
    cap = sorted(glob.glob(os.path.join(pub, "feeds/wayback_monthly/sfs_listed_365/*.bin")))[0]
    then = ipsets.parse_text(ipsets.read_bytes(cap))[0]
    now = load(pub, f"{FH}/stopforumspam_365d.ipset")
    cd = os.path.basename(cap)[:8]
    L += ["", f"## R3. StopForumSpam 365d: list size and control shares, {cd[:4]}-{cd[4:6]}-{cd[6:]} vs {SNAP}", "",
          f"List size: {ipsets.size(then):,} IPv4 then, {ipsets.size(now):,} now (×{ipsets.size(now) / ipsets.size(then):.2f}).", "",
          "| Set (current addresses) | Then | Now | Ratio |", "|---|---|---|---|"]
    for lab, k in sets:
        a, b = share(rel[k], then), share(rel[k], now)
        L.append(f"| {lab} | {a:.3%} | {b:.3%} | {b / a if a else float('nan'):.2f} |")

    # Apple history (as in revision_analyses)
    vers = sorted(glob.glob(os.path.join(pub, "feeds/git_history/relay_apple_hroost/*.txt")))
    allv = [(ra.vdate(p), ipsets.parse_text(ipsets.read_bytes(p))[0]) for p in vers]
    vsets = [(d, s) for d, s in allv if ipsets.size(s) > 10000]
    dropped = [(d, ipsets.size(s)) for d, s in allv if ipsets.size(s) <= 10000]
    ever = ipsets.merge([x for _, s in vsets for x in s])
    U = ra.expand(ever)
    first = np.full(len(U), -1)
    last = np.full(len(U), -1)
    for i, (_, s) in enumerate(vsets):
        m = ra.member(U, s)
        first[(first < 0) & m] = i
        last[m] = i
    dates = [d for d, _ in vsets]
    a_first = first[np.searchsorted(U, A)]
    fdate = np.array([dates[i] for i in a_first])
    cohort = np.array([d.year for d in fdate])
    listed = ra.member(A, ab)
    sfs_A = ra.member(A, sfs_u)
    asn = df.load_asn(pub)
    op = np.full(len(A), "other", dtype=object)
    for (num, _), iv in df.split_by_asn(apple, asn).items():
        op[ra.member(A, iv)] = {36183: "Akamai AS36183", 20940: "Akamai AS20940", 13335: "Cloudflare",
                                54113: "Fastly"}.get(num, "other")

    # R4 cohorts
    L += ["", "## R4. Cohorts", "",
          f"Mirror versions: {len(allv)}; used {len(vsets)} with > 10,000 IPv4 addresses (first {dates[0]}, last {dates[-1]}); "
          f"excluded {len(dropped)} partial versions (sizes {', '.join(f'{s:,}' for _, s in dropped[:8])}"
          f"{' ...' if len(dropped) > 8 else ''}). Cohort = year of the first used version that contains the address.", "",
          "| Cohort | First appearance from | to | IPv4 | Listed (abuse) | StopForumSpam | Akamai AS36183 | Akamai AS20940 | Cloudflare | Fastly |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for y in sorted(set(cohort)):
        m = cohort == y
        comp = Counter(op[m])
        L.append(f"| {y} | {min(fdate[m])} | {max(fdate[m])} | {m.sum():,} | {listed[m].sum():,} ({listed[m].mean():.2%}) | "
                 f"{sfs_A[m].sum():,} | " + " | ".join(f"{comp[o] / m.sum():.0%}" for o in
                                                       ("Akamai AS36183", "Akamai AS20940", "Cloudflare", "Fastly")) + " |")
    L += ["", "Listed share by cohort and operator (listed / IPv4):", "",
          "| Cohort | Akamai AS36183 | Akamai AS20940 | Cloudflare | Fastly |", "|---|---|---|---|---|"]
    for y in sorted(set(cohort)):
        cells = []
        for o in ("Akamai AS36183", "Akamai AS20940", "Cloudflare", "Fastly"):
            m = (cohort == y) & (op == o)
            cells.append(f"{listed[m].sum():,} / {m.sum():,} ({listed[m].mean():.2%})" if m.sum() else "–")
        L.append(f"| {y} | " + " | ".join(cells) + " |")
    full = fdate <= date(2025, 12, 13)
    L += ["", f"Full-window restriction (first appearance on or before 2025-12-13, so the whole current 365-day window "
          f"falls inside relay service): {full.sum():,} of {len(A):,} addresses.", "",
          "| Cohort | IPv4 | Listed |", "|---|---|---|"]
    for y in sorted(set(cohort[full])):
        m = full & (cohort == y)
        L.append(f"| {y} | {m.sum():,} | {listed[m].sum():,} ({listed[m].mean():.2%}) |")

    # R5 routing history
    cache = os.path.join(pub, "ripestat_2026-12-13")
    c25 = A[cohort == 2025]
    blocks = sorted(set(int(x) >> 8 for x in c25))
    w0, w1 = "2023-12-08", "2024-12-07"
    res = Counter()
    org_ct = Counter()
    addr_res = Counter()
    for blk in blocks:
        b = str(ipaddress.IPv4Network((blk << 8, 24)))
        js = ripestat(b, w0, w1, cache)
        n_addr = int(((c25 >> 8) == blk).sum())
        if js is None:
            res["query failed"] += 1
            addr_res["query failed"] += n_addr
            continue
        org = routed(js, b, w0, w1)
        cur_op = Counter(op[(A >> 8) == blk]).most_common(1)[0][0]
        cur_asn = {"Akamai AS36183": 36183, "Akamai AS20940": 20940, "Cloudflare": 13335, "Fastly": 54113}.get(cur_op)
        if not org:
            k = "not routed"
        elif cur_asn in org:
            k = "routed by the same operator AS" + (" (and others)" if len(org) > 1 else "")
        else:
            k = "routed by another AS only"
        res[k] += 1
        addr_res[k] += n_addr
        for o in org:
            org_ct[o] += 1
    L += ["", f"## R5. Routing of the 2025 cohort before joining (RIPEstat routing history, {w0} to {w1})", "",
          "Per /24 of the 2025 cohort: was a covering prefix (equal or less specific, /8 or longer) announced by any "
          "origin seen by at least 10 full-table RIS peers during the window of the 2024-12-07 StopForumSpam capture? "
          f"Responses cached in `data/public/ripestat_2026-12-13/`.", "",
          "| Routing before joining | /24 blocks | 2025-cohort addresses |", "|---|---|---|"]
    for k, v in res.most_common():
        L.append(f"| {k} | {v:,} | {addr_res[k]:,} |")
    L += ["", "Origins seen: " + ", ".join(f"AS{o} ({c})" for o, c in org_ct.most_common(10)) + "."]

    # R6 regression
    rows = []
    with gzip.open(city_csv, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["AddressFamily"] != "InterNetwork":
                continue
            n = ipaddress.IPv4Network(r["IPRange"], strict=False)
            rows.append((int(n.network_address), int(n.broadcast_address), r["Country"], r["LanguageCode"], r["City"]))
    rows.sort()
    starts = np.array([r[0] for r in rows], np.int64)
    ends = np.array([r[1] for r in rows], np.int64)
    i = np.searchsorted(starts, A, side="right") - 1
    inpool = (i >= 0) & (A <= ends[np.maximum(i, 0)])
    pkey = np.empty(len(A), dtype=object)
    for n_, (j, ok) in enumerate(zip(i, inpool)):
        if ok:
            _, _, c, reg, ci = rows[j]
            pkey[n_] = (c.strip().upper(), " ".join(reg.split()).casefold(), " ".join(ci.split()).casefold() or "(blank)")
    tot = Counter(pkey[inpool])
    size = np.array([tot[k] if k else 0 for k in pkey], float)
    ctry = np.array([k[0] if k else "" for k in pkey], dtype=object)
    blank = np.array([bool(k) and k[2] == "(blank)" for k in pkey])
    top = [c for c, _ in Counter(ctry[inpool]).most_common(10)]
    base = top[0]
    pool_id = np.array(["|".join(k) if k else "" for k in pkey], dtype=object)

    def design(m):
        cols, names = [np.ones(m.sum())], ["intercept"]
        for lab in ["Akamai AS20940", "Cloudflare", "Fastly"]:
            cols.append((op[m] == lab).astype(float)); names.append(f"operator: {lab}")
        cols.append(np.log2(size[m])); names.append("log2 pool size")
        cols.append((cohort[m] == 2024).astype(float)); names.append("cohort 2024")
        cols.append((cohort[m] >= 2025).astype(float)); names.append("cohort 2025–2026")
        for c in top[1:]:
            cols.append((ctry[m] == c).astype(float)); names.append(f"country {c}")
        cols.append((~np.isin(ctry[m], top)).astype(float)); names.append("country: other")
        return np.column_stack(cols), names

    base_m = inpool & (op != "other")
    variants = [("baseline", base_m, listed),
                ("without blank-city pools", base_m & ~blank, listed),
                ("full-window cohorts only", base_m & full, listed),
                ("outcome: StopForumSpam lists only", base_m, sfs_A),
                ("outcome: abuse lists without StopForumSpam", base_m, ra.member(A, nonsfs_u))]
    L += ["", "## R6. Logistic regression: full model and variants", "",
          f"Outcome: listed on the abuse union (or as stated). Reference groups: operator Akamai AS36183, cohort 2023, "
          f"country {base}. Countries: the ten with most addresses ({', '.join(top)}) and 'other'. Ridge 1e-3 on the "
          "slopes (not the intercept). Odds ratios with 95% Wald intervals from cluster-robust standard errors: by /24, by "
          "city pool, and two-way (/24 and pool). n per term = addresses with the indicator.", ""]
    for vname, m, yv in variants:
        X, names = design(m)
        y = yv[m].astype(float)
        b, p, Hinv = fit(X, y)
        g24, gpool = (A[m] >> 8), pool_id[m]
        g2 = np.array([f"{a}|{c}" for a, c in zip(g24, gpool)], dtype=object)
        M24, Mp, M2 = meat(X, y, p, g24), meat(X, y, p, gpool), meat(X, y, p, g2)
        se = {k: np.sqrt(np.maximum(np.diag(Hinv @ Mx @ Hinv), 0)) for k, Mx in
              (("24", M24), ("pool", Mp), ("two", M24 + Mp - M2))}
        L += [f"### {vname}", "",
              f"Addresses: {len(y):,}; positives: {int(y.sum()):,}; AUC {auc(y, p):.3f}; McFadden pseudo-R² {mcfadden(y, p):.3f}.", "",
              "| Term | n | listed | OR | 95% CI (/24) | 95% CI (pool) | 95% CI (two-way) |", "|---|---|---|---|---|---|---|"]
        for j, nm in enumerate(names):
            if j == 0:
                continue
            col = X[:, j]
            n_t = "–" if nm.startswith("log2") else f"{int(col.sum()):,}"
            l_t = "–" if nm.startswith("log2") else f"{int(y[col == 1].sum()):,}"
            ci = " | ".join(f"{np.exp(b[j] - 1.96 * se[k][j]):.2f}–{np.exp(b[j] + 1.96 * se[k][j]):.2f}" for k in ("24", "pool", "two"))
            L.append(f"| {nm} | {n_t} | {l_t} | {np.exp(b[j]):.2f} | {ci} |")
        L.append("")
    # pool size: descriptive split by country group for the explanation
    L += ["Pool size by country group (addresses per pool, address-weighted mean):", "",
          "| Country | Mean pool size | Listed |", "|---|---|---|"]
    for c in top[:6]:
        m = inpool & (ctry == c)
        L.append(f"| {c} | {size[m].mean():,.0f} | {listed[m].mean():.2%} |")

    # R7 merged union
    fw = {"UCEPROTECT L1": "wget-mirrors.uceprotect.net_rbldnsd-all_dnsbl-1.uceprotect.net.gz",
          "UCEPROTECT L2": "wget-mirrors.uceprotect.net_rbldnsd-all_dnsbl-2.uceprotect.net.gz",
          "UCEPROTECT L3": "wget-mirrors.uceprotect.net_rbldnsd-all_dnsbl-3.uceprotect.net.gz"}
    fwiv = {}
    for k, fn in fw.items():
        fwiv[k] = ipsets.parse_text(ipsets.read_bytes(os.path.join(pub, FW, fn)))[0]
    L += ["", "## R7. Merged union: downloadable abuse lists + UCEPROTECT (offered as firewall feeds)", "",
          "UCEPROTECT is not in the FireHOL catalogue or our direct downloads; it enters only through the firewall feeds.", "",
          "| Set | Abuse (113) | + UCEPROTECT L1 | + L1-L2 | + L1-L3 |", "|---|---|---|---|---|"]
    for lab, k in sets:
        u1 = ipsets.merge(ab + fwiv["UCEPROTECT L1"])
        u2 = ipsets.merge(u1 + fwiv["UCEPROTECT L2"])
        u3 = ipsets.merge(u2 + fwiv["UCEPROTECT L3"])
        L.append(f"| {lab} | {share(rel[k], ab):.2%} | {share(rel[k], u1):.2%} | {share(rel[k], u2):.2%} | {share(rel[k], u3):.2%} |")

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
