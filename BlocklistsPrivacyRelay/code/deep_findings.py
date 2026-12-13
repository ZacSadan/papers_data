"""Second-pass findings from data already on disk (no network). Public data only.

Usage: python -I deep_findings.py <public_dir> <relay_sets_dir> <cross_tsv> <out_md>
Sections:
  A  relay sets split by origin ASN (Apple by operator; WARP by ASN)
  B  relay vs non-relay neighbours in the same ASN and the same /16s
  C  concentration of abuse listings across /24s (relay egress rotates inside a pool)
  D  StopForumSpam window gradient (1d .. 365d)  -> persistence proxy
  E  X4BNet VPN / datacenter coverage of relay sets, first commit of each month (RQ5 / RQ8)
  F  Wayback oldest vs relay-era vs current copy of each abuse list, coverage of relay sets (RQ4 / RQ5)
  G  Apple prefix age (first version in the hroost mirror) vs abuse listing
  H  firehol_level4 on SWG space: which available constituents explain it
  I  IPv6: listed v6 networks per relay set
"""
import bisect
import csv
import glob
import gzip
import os
import subprocess
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_lists as cl  # noqa: E402
import ipsets  # noqa: E402
import summarize_cross as sc  # noqa: E402

FOCUS = ["relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_relay_google_vpn",
         "vendor_control_starlink", "vendor_tor_exits_bulk"]
SHORT = {"relay_apple_icloud": "Apple", "relay_cloudflare_egress_not_apple": "WARP (CF not Apple)",
         "vendor_relay_google_vpn": "Google VPN", "vendor_control_starlink": "Starlink",
         "vendor_tor_exits_bulk": "Tor"}


def arr(iv):
    return np.array(iv, dtype=np.int64).reshape(-1, 2)


def pct(a, b):
    return f"{a / b:.2%}" if b else "n/a"


def load_rel(rel_dir, name):
    iv, v6 = ipsets.load_cidr_file(os.path.join(rel_dir, name + ".txt"))
    return iv, v6


def abuse_union(pub):
    iv = []
    for name, kind, cat, path in [*cl.firehol_lists(pub), *cl.direct_lists(pub)]:
        if sc.FAMILY.get(cat) != "abuse" or name.startswith(sc.EXCLUDE):
            continue
        ranges = any(k in name or k in os.path.basename(path) for k in cl.RANGE_FILES)
        iv.extend(ipsets.parse_text(ipsets.read_bytes(path), ranges=ranges)[0])
    return ipsets.merge(iv)


def load_asn(pub):
    p = sorted(glob.glob(os.path.join(pub, "asn/ip2asn-combined_*.tsv.gz")))[-1]
    s, e, a, n = [], [], [], []
    with gzip.open(p, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            t = line.rstrip("\n").split("\t")
            if ":" in t[0] or t[2] == "0":
                continue
            s.append(ipsets.ip2int(t[0])); e.append(ipsets.ip2int(t[1])); a.append(int(t[2])); n.append(t[4][:40])
    return s, e, a, n


def split_by_asn(iv, asn):
    s, e, a, n = asn
    out = defaultdict(list)
    for lo, hi in iv:
        i = bisect.bisect_right(s, lo) - 1
        cur = lo
        while cur <= hi:
            if i < 0 or i >= len(s) or e[i] < cur:
                i = bisect.bisect_right(s, cur) - 1
                if i < 0 or e[i] < cur:
                    nxt = s[i + 1] if i + 1 < len(s) else hi + 1
                    end = min(hi, nxt - 1)
                    out[(0, "unrouted")].append((cur, end)); cur = end + 1; i += 1
                    continue
            end = min(hi, e[i])
            out[(a[i], n[i])].append((cur, end)); cur = end + 1; i += 1
    return {k: ipsets.merge(v) for k, v in out.items()}


def asn_space(asn, number):
    s, e, a, _ = asn
    return ipsets.merge([(s[i], e[i]) for i in range(len(s)) if a[i] == number])


def per24(iv):
    """Map /24 -> address count, for a merged interval list."""
    d = defaultdict(int)
    for lo, hi in iv:
        x = lo
        while x <= hi:
            b = x >> 8
            end = min(hi, (b << 8) | 255)
            d[b] += end - x + 1
            x = end + 1
    return d


def git_versions(git_dir, path):
    out = subprocess.run(["git", "--git-dir", git_dir, "log", "--format=%H %cs", "--", path],
                         capture_output=True, text=True, check=True).stdout.split()
    pairs = list(zip(out[0::2], out[1::2]))[::-1]  # oldest first
    first_of_month = {}
    for h, d in pairs:
        first_of_month.setdefault(d[:7], (h, d))
    return [first_of_month[k] for k in sorted(first_of_month)], pairs[-1] if pairs else None


def git_show(git_dir, h, path):
    return subprocess.run(["git", "--git-dir", git_dir, "show", f"{h}:{path}"], capture_output=True,
                          check=True).stdout.decode("utf-8", errors="replace")


def main():
    pub, rel_dir, cross, out_md = sys.argv[1:5]
    L = []
    rels = {k: load_rel(rel_dir, k) for k in FOCUS}
    print("abuse union ...", flush=True)
    ab = abuse_union(pub)
    abc = cl.coverage_fn(ab)
    asn = load_asn(pub)

    # A. split by ASN
    L.append("## A. Relay sets by origin ASN (abuse union)\n")
    L.append("| Set | ASN | Name | IPv4 | Abuse listed | Share |\n|---|---|---|---|---|---|")
    for k in ["relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_relay_google_vpn"]:
        parts = split_by_asn(rels[k][0], asn)
        for (num, nm), iv in sorted(parts.items(), key=lambda kv: -ipsets.size(kv[1])):
            n = ipsets.size(iv)
            if n < 256:
                continue
            h = cl.overlap_v4(abc, arr(iv))
            L.append(f"| {SHORT[k]} | {num} | {nm} | {n:,} | {h:,} | {pct(h, n)} |")

    # B. neighbours: ASN space minus relay space; and same-/16 neighbours
    L.append("\n## B. Relay space vs non-relay neighbours (abuse union)\n")
    L.append("| Comparison | Relay IPv4 | Relay listed | Neighbour IPv4 | Neighbour listed | Ratio |\n|---|---|---|---|---|---|")
    allrelay = ipsets.merge(rels["relay_apple_icloud"][0] + rels["relay_cloudflare_egress_not_apple"][0]
                            + rels["vendor_relay_google_vpn"][0])
    for label, num, rk in [("Cloudflare AS13335", 13335, "relay_cloudflare_egress_not_apple"),
                           ("Apple on Cloudflare AS13335", 13335, "relay_apple_icloud"),
                           ("Apple on Akamai AS36183", 36183, "relay_apple_icloud"),
                           ("Apple on Fastly AS54113", 54113, "relay_apple_icloud"),
                           ("Google VPN on AS396982", 396982, "vendor_relay_google_vpn")]:
        sp = asn_space(asn, num)
        r = ipsets.intersect(rels[rk][0], sp)
        nb = ipsets.subtract(sp, allrelay)
        rn, nn = ipsets.size(r), ipsets.size(nb)
        if not rn:
            continue
        rh, nh = cl.overlap_v4(abc, arr(r)), cl.overlap_v4(abc, arr(nb))
        ratio = (rh / rn) / (nh / nn) if nn and nh else float("inf")
        L.append(f"| {label} (rest of ASN) | {rn:,} | {pct(rh, rn)} | {nn:,} | {pct(nh, nn)} | {ratio:.1f}× |")
    for label, rk in [("Apple", "relay_apple_icloud"), ("WARP", "relay_cloudflare_egress_not_apple"),
                      ("Google VPN", "vendor_relay_google_vpn")]:
        r = rels[rk][0]
        s16 = ipsets.merge([((lo >> 16) << 16, ((hi >> 16) << 16) | 0xFFFF) for lo, hi in r])
        nb = ipsets.subtract(s16, allrelay)
        rn, nn = ipsets.size(r), ipsets.size(nb)
        rh, nh = cl.overlap_v4(abc, arr(r)), cl.overlap_v4(abc, arr(nb))
        ratio = (rh / rn) / (nh / nn) if nn and nh else float("inf")
        L.append(f"| {label} (other addresses in the same /16s) | {rn:,} | {pct(rh, rn)} | {nn:,} | {pct(nh, nn)} | {ratio:.1f}× |")

    # C. concentration across /24s
    L.append("\n## C. Concentration of abuse listings across /24 pools\n")
    L.append("| Set | /24s | /24s with ≥1 listed | Listed addresses | Share of listed in top 1% of /24s | in top 10% | /24s ≥ 50% listed |\n|---|---|---|---|---|---|---|")
    for k in FOCUS:
        r = rels[k][0]
        tot = per24(r)
        hit = per24(ipsets.intersect(r, ab))
        if not tot:
            continue
        hs = sorted(hit.values(), reverse=True)
        H = sum(hs)
        t1 = sum(hs[:max(1, len(tot) // 100)]); t10 = sum(hs[:max(1, len(tot) // 10)])
        half = sum(1 for b, c in hit.items() if c >= 0.5 * tot[b])
        L.append(f"| {SHORT[k]} | {len(tot):,} | {len(hit):,} ({pct(len(hit), len(tot))}) | {H:,} | {pct(t1, H)} | {pct(t10, H)} | {half:,} |")

    # D. SFS gradient
    rows = list(csv.DictReader(open(cross, encoding="utf-8"), delimiter="\t"))
    L.append("\n## D. StopForumSpam window gradient (share of IPv4 addresses listed)\n")
    wins = ["1d", "7d", "30d", "90d", "180d", "365d"]
    L.append("| Set | " + " | ".join(wins) + " | 365d ÷ 30d |\n|---|" + "---|" * (len(wins) + 1))
    sfs = {(r["list"], r["relay_set"]): float(r["share_v4"]) for r in rows if "stopforumspam_" in r["list"]}
    for k in FOCUS:
        v = [sfs.get((f"firehol__stopforumspam_{w}", k), 0) for w in wins]
        L.append(f"| {SHORT[k]} | " + " | ".join(f"{x:.3%}" for x in v) + f" | {v[5] / v[2]:.1f}× |" if v[2] else
                 f"| {SHORT[k]} | " + " | ".join(f"{x:.3%}" for x in v) + " | n/a |")

    # I. IPv6
    L.append("\n## I. IPv6 networks listed (any list)\n")
    L.append("| Set | v6 networks | Lists with ≥1 hit (hits) |\n|---|---|---|")
    v6hits = defaultdict(list)
    for r in rows:
        if int(r["listed_v6_nets"] or 0) > 0:
            v6hits[r["relay_set"]].append(f"{r['list'].split('__', 1)[1]} ({r['listed_v6_nets']})")
    for k in FOCUS + ["vendor_relay_chrome_ip_protection"]:
        n6 = next((r["relay_v6_nets"] for r in rows if r["relay_set"] == k), "0")
        L.append(f"| {SHORT.get(k, k)} | {n6} | {', '.join(v6hits.get(k, [])) or 'none'} |")

    # E. X4BNet monthly
    print("X4BNet monthly ...", flush=True)
    L.append("\n## E. Classifier coverage by month (first commit of each month)\n")
    gitc = os.path.join(pub, "feeds/git_cache")
    tracked = ["relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_relay_google_vpn"]
    for repo, path in [("X4BNet__lists_vpn.git", "output/vpn/ipv4.txt"),
                       ("X4BNet__lists_vpn.git", "output/datacenter/ipv4.txt")]:
        g = os.path.join(gitc, repo)
        vers, _ = git_versions(g, path)
        L.append(f"\n**{path}** ({len(vers)} months)\n")
        L.append("| Month | Entries (v4 addresses) | " + " | ".join(SHORT[k] for k in tracked) + " |\n|---|---|" + "---|" * len(tracked))
        prev = None
        for h, d in vers:
            iv = ipsets.parse_text(git_show(g, h, path))[0]
            c = cl.coverage_fn(iv)
            sh = [cl.overlap_v4(c, arr(rels[k][0])) / ipsets.size(rels[k][0]) for k in tracked]
            row = tuple(round(x, 3) for x in sh)
            if row != prev or d[:7] in (vers[0][1][:7], vers[-1][1][:7]):
                L.append(f"| {d} | {ipsets.size(iv):,} | " + " | ".join(f"{x:.1%}" for x in sh) + " |")
            prev = row
    # Apple input file in X4BNet
    g = os.path.join(gitc, "X4BNet__lists_vpn.git")
    out = subprocess.run(["git", "--git-dir", g, "log", "--format=%cs", "--", "input/vpn/ips/apple.txt"],
                         capture_output=True, text=True).stdout.split()
    if out:
        L.append(f"\n`input/vpn/ips/apple.txt`: {len(out)} commits, first {out[-1]}, last {out[0]}.")
    inputs = subprocess.run(["git", "--git-dir", g, "ls-tree", "--name-only", "HEAD", "input/vpn/ips/"],
                            capture_output=True, text=True).stdout.split()
    L.append(f"X4BNet VPN inputs at HEAD ({len(inputs)}): " + ", ".join(os.path.basename(x) for x in inputs[:80]))

    # F. Wayback oldest vs relay-era vs current
    print("Wayback ...", flush=True)
    L.append("\n## F. Abuse lists over time: oldest / relay-era / current copy (share of set listed)\n")
    L.append("| List | Oldest (date) | Relay era (date) | Current | " + " | ".join(f"{SHORT[k]} old / era / now" for k in tracked) + " |\n|---|---|---|---|" + "---|" * len(tracked))
    cur = {r["list"]: r for r in rows}
    curshare = {(r["list"], r["relay_set"]): float(r["share_v4"]) for r in rows}
    for d in sorted(glob.glob(os.path.join(pub, "feeds/wayback_2026-12-13/*/"))):
        name = os.path.basename(d.rstrip("/\\"))
        if name not in cur or sc.FAMILY.get(cur[name]["category"]) != "abuse" and cur[name]["category"] != "anonymizers":
            continue
        snaps = {}
        for f in glob.glob(os.path.join(d, "*.txt")):
            kind, ts = os.path.basename(f).split(".")[:2]
            ranges = any(k in name for k in cl.RANGE_FILES)
            try:
                snaps[kind] = (ts[:8], cl.coverage_fn(ipsets.parse_text(ipsets.read_bytes(f), ranges=ranges)[0]))
            except Exception:  # noqa: BLE001
                pass
        if not snaps:
            continue
        cells = []
        anyhit = False
        for k in tracked:
            ra = arr(rels[k][0]); n = ipsets.size(rels[k][0])
            vals = []
            for kind in ("oldest", "relay_era"):
                if kind in snaps:
                    v = cl.overlap_v4(snaps[kind][1], ra) / n
                    vals.append(f"{v:.2%}"); anyhit |= v > 0
                else:
                    vals.append("–")
            c = curshare.get((name, k), 0); anyhit |= c > 0
            vals.append(f"{c:.2%}")
            cells.append(" / ".join(vals))
        if anyhit:
            od = snaps.get("oldest", ("–",))[0]; ed = snaps.get("relay_era", ("–",))[0]
            L.append(f"| {name.split('__', 1)[1]} | {od} | {ed} | 2026-12 | " + " | ".join(cells) + " |")

    # G. Apple prefix age vs listing
    print("Apple prefix age ...", flush=True)
    L.append("\n## G. Apple relay addresses by the year they first appeared in the mirror (abuse union)\n")
    vdir = os.path.join(pub, "feeds/git_history/relay_apple_hroost")
    vers = sorted(f for f in glob.glob(os.path.join(vdir, "*.txt")))
    seen = []
    cohorts = defaultdict(list)
    for f in vers:
        iv = ipsets.parse_text(ipsets.read_bytes(f))[0]
        new = ipsets.subtract(iv, ipsets.merge(list(seen))) if seen else iv
        cohorts[os.path.basename(f)[:4]].extend(new)
        seen = ipsets.merge(list(seen) + iv)
    current = rels["relay_apple_icloud"][0]
    L.append("| First seen | IPv4 in current list | Abuse listed | Share |\n|---|---|---|---|")
    for y in sorted(cohorts):
        iv = ipsets.intersect(ipsets.merge(cohorts[y]), current)
        n = ipsets.size(iv)
        h = cl.overlap_v4(abc, arr(iv)) if n else 0
        L.append(f"| {y}{' (first version 2023-07-21)' if y == '2023' else ''} | {n:,} | {h:,} | {pct(h, n)} |")
    gone = ipsets.subtract(seen, current)
    gn = ipsets.size(gone)
    L.append(f"| Left the relay list since 2023-07 | {gn:,} | {cl.overlap_v4(abc, arr(gone)):,} | {pct(cl.overlap_v4(abc, arr(gone)), gn)} |")

    # H. firehol_level4 attribution on SWG space
    print("level4 ...", flush=True)
    L.append("\n## H. `firehol_level4` on enterprise-gateway space: explained by its constituents in the repo?\n")
    fdir = os.path.join(pub, "feeds/firehol/blocklist-ipsets")
    l4 = ipsets.parse_text(ipsets.read_bytes(os.path.join(fdir, "firehol_level4.netset")))[0]
    cons = []
    present = []
    for c in ["blocklist_net_ua", "botscout_30d", "cybercrime", "iblocklist_hijacked", "iblocklist_spyware",
              "iblocklist_webexploit"]:
        p = glob.glob(os.path.join(fdir, c + ".*set"))
        if p:
            present.append(c)
            cons.extend(ipsets.parse_text(ipsets.read_bytes(p[0]))[0])
    cons = ipsets.merge(cons)
    L.append(f"Constituents present in the repo: {', '.join(present)}. Missing: the iblocklist ones not present.\n")
    L.append("| Set | IPv4 | On level4 | Explained by present constituents | Unexplained (missing iblocklist lists) | Unexplained in blocks ≥ /16 |\n|---|---|---|---|---|---|")
    l4wide = ipsets.merge([iv for iv in l4 if iv[1] - iv[0] + 1 >= 65536])
    for k in ["vendor_swg_cisco_umbrella_sig", "vendor_swg_zscaler", "asn_swg__iboss", "asn_swg__cisco_scansafe",
              "relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_control_starlink"]:
        r = load_rel(rel_dir, k)[0]
        on = ipsets.intersect(r, l4)
        ex = ipsets.intersect(on, cons)
        un = ipsets.subtract(on, cons)
        L.append(f"| {k} | {ipsets.size(r):,} | {ipsets.size(on):,} | {ipsets.size(ex):,} | {ipsets.size(un):,} | {ipsets.size(ipsets.intersect(un, l4wide)):,} |")
    wide_entries = sorted((iv for iv in l4 if iv[1] - iv[0] + 1 >= 65536), key=lambda x: -(x[1] - x[0]))
    L.append(f"\nlevel4 entries of /16 or wider: {len(wide_entries)}, covering {ipsets.size(wide_entries):,} addresses "
             f"({pct(ipsets.size(wide_entries), ipsets.size(l4))} of level4).")

    with open(out_md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Deep findings (public data, offline)\n\n" + "\n".join(L) + "\n")
    print(out_md, len(L), "lines")


if __name__ == "__main__":
    main()
