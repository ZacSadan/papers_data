"""Summarise the stratified DNSBL sample (T8). Usage: python -I dnsbl_summary.py <dnsbl_dir> <out_md>

Listed = any answer in 127.0.0.0/8 except 127.255.255.x (resolver / policy errors). Return codes are listed per zone,
because some zones use codes for reputation levels rather than listings; read them against each zone's docs.
For sets sampled one address per /24, the hit share estimates the per-address listed share of the set (stratified by /24).
"""
import csv
import sys
from collections import Counter, defaultdict

SHOW = ["relay_apple_icloud", "relay_cloudflare_egress_not_apple", "vendor_relay_google_vpn", "vendor_relay_chrome_ip_protection",
        "vendor_swg_zscaler", "vendor_swg_cisco_umbrella_sig", "vendor_swg_netskope_shared", "vendor_swg_ms_global_secure_access",
        "vendor_swg_fortisase", "vendor_control_starlink", "vendor_tor_exits_bulk"]


# Codes that are policy labels, not abuse (from each zone's docs, checked 2026-12-13).
# SPFBL: .4 = "not a mail server: residential, NAT router or dynamic IP"; .5 = "range whose abuse team does not handle reports".
POLICY = {"dnsbl.spfbl.net": {"127.0.0.4", "127.0.0.5"}}


def listed(a, z=""):
    cs = [c for c in a.split(",") if c.startswith("127.") and not c.startswith("127.255.255.")]
    return any(c not in POLICY.get(z, set()) for c in cs)


def policy(a, z):
    return any(c in POLICY.get(z, set()) for c in a.split(","))


def main():
    d, out = sys.argv[1:3]
    rows = list(csv.reader(open(f"{d}/answers.tsv", encoding="utf-8"), delimiter="\t"))
    n = defaultdict(set)
    hit = defaultdict(set)
    anyhit = defaultdict(set)
    codes = defaultdict(Counter)
    pol = defaultdict(set)
    drone = defaultdict(Counter)
    errs = Counter()
    zones = sorted({r[2] for r in rows})
    for s, ip, z, a in rows:
        fam = "v6" if ":" in ip else "v4"
        n[(s, fam, z)].add(ip)
        if a.startswith("ERR") or a.startswith("127.255.255."):
            errs[z] += 1
        for c in a.split(","):
            if c.startswith("127."):
                codes[z][c] += 1
        if policy(a, z):
            pol[(s, fam)].add(ip)
        if listed(a, z):
            hit[(s, fam, z)].add(ip)
            anyhit[(s, fam)].add(ip)
            if z == "dnsbl.dronebl.org":
                drone[s].update(a.split(","))
    sets = SHOW + sorted({r[0] for r in rows} - set(SHOW))
    L = ["# DNSBL stratified sample (T8)", "",
         "One random IPv4 address per /24 of each set (every address for sets under 2,000 addresses); up to 500 random IPv6 "
         "addresses per set for zones that support IPv6. Cell = share of sampled addresses listed for abuse. "
         "'Any zone' = listed for abuse on at least one zone. 'SPFBL policy' = SPFBL codes .4 (residential / NAT / dynamic) "
         "or .5 (unresponsive abuse desk), which are not abuse listings.", ""]
    for fam in ("v4", "v6"):
        zs = [z for z in zones if any(n[(s, fam, z)] for s in sets)]
        L += [f"## {fam}", "", "| Set | Sampled | Any zone (abuse) | SPFBL policy | " + " | ".join(zs) + " |", "|---|---|---|---|" + "---|" * len(zs)]
        for s in sets:
            m = max((len(n[(s, fam, z)]) for z in zs), default=0)
            if not m:
                continue
            cells = []
            for z in zs:
                k = len(n[(s, fam, z)])
                h = len(hit[(s, fam, z)])
                cells.append(f"{h / k:.1%}" if k and h else ("0" if k else "–"))
            L.append(f"| {s} | {m:,} | {len(anyhit[(s, fam)]) / m:.1%} | {len(pol[(s, fam)]) / m:.1%} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## Return codes per zone (all sets)", "", "| Zone | Codes (count) | Errors / refused |", "|---|---|---|"]
    for z in zones:
        L.append(f"| {z} | " + ", ".join(f"{c} ({k})" for c, k in codes[z].most_common(8)) + f" | {errs[z]} |")
    L += ["", "## DroneBL listing types per set (code: count)", "",
          "DroneBL classes (dronebl.org/classes): 3 IRC spam drone, 6 unknown worm or spambot, 7 DDoS drone, 8 open SOCKS proxy, 9 open HTTP proxy, 13 automated dictionary attacks, "
          "15 compromised router / gateway, 17 automatically determined botnet IPs (experimental), 19 abused VPN service.", "", "| Set | Codes |", "|---|---|"]
    for s in sets:
        if drone[s]:
            L.append(f"| {s} | " + ", ".join(f"{c.rsplit('.', 1)[1]}: {k}" for c, k in drone[s].most_common()) + " |")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
