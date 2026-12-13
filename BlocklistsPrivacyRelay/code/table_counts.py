"""Raw counts behind the paper's Tables 2 and 3 (referee round 2, item 6).

Usage: python -I table_counts.py <public_dir> <relay_sets_dir> <out_md>

Table 2: per set, abuse-listed addresses / IPv4 addresses, and /24 blocks with a listing / all /24 blocks.
Table 3: listed / total for the relay set and for its neighbours (other addresses in the same /16s, or the rest
of the same origin AS; both exclude the Apple, Cloudflare-egress and Google VPN sets).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deep_findings as df  # noqa: E402
import ipsets  # noqa: E402
import revision_analyses as ra  # noqa: E402


def counts(iv, ab):
    t, h = ra.blocks(iv, ab)
    return int(h.sum()), int(t.sum()), int((h > 0).sum()), len(t)


def main():
    pub, rel_dir, out = sys.argv[1:4]
    ab = ra.union(ra.abuse_lists(pub))
    keys = [("iCloud Private Relay", "relay_apple_icloud"), ("Cloudflare WARP / Zero Trust", "relay_cloudflare_egress_not_apple"),
            ("VPN by Google", "vendor_relay_google_vpn"), ("Chrome IP Protection", "vendor_relay_chrome_ip_protection"),
            ("Zscaler", "vendor_swg_zscaler"), ("Cisco Umbrella SIG", "vendor_swg_cisco_umbrella_sig"), ("iboss", "asn_swg__iboss"),
            ("Netskope", "vendor_swg_netskope_shared"), ("Microsoft GSA", "vendor_swg_ms_global_secure_access"),
            ("FortiSASE", "vendor_swg_fortisase"), ("Starlink", "vendor_control_starlink"), ("Tor exits", "vendor_tor_exits_bulk")]
    rel = {k: df.load_rel(rel_dir, k)[0] for _, k in keys}
    L = ["# Raw counts for Tables 2 and 3 (abuse union, 2026-12-13)", "", "## Table 2", "",
         "| Set | Listed | IPv4 | Share | /24s with a listing | /24s |", "|---|---|---|---|---|---|"]
    for lab, k in keys:
        h, t, hb, tb = counts(rel[k], ab)
        L.append(f"| {lab} | {h:,} | {t:,} | {h / t:.3%} | {hb:,} | {tb:,} |")
    allrelay = ipsets.merge(rel["relay_apple_icloud"] + rel["relay_cloudflare_egress_not_apple"] + rel["vendor_relay_google_vpn"])
    asn = df.load_asn(pub)
    L += ["", "## Table 3", "", "| Comparison | Relay listed | Relay IPv4 | Neighbours listed | Neighbours IPv4 |", "|---|---|---|---|---|"]
    for lab, k in [("Apple vs same /16s", "relay_apple_icloud"), ("VPN by Google vs same /16s", "vendor_relay_google_vpn"),
                   ("WARP / Zero Trust vs same /16s", "relay_cloudflare_egress_not_apple")]:
        r = rel[k]
        s16 = ipsets.merge([((lo >> 16) << 16, ((hi >> 16) << 16) | 0xFFFF) for lo, hi in r])
        nb = ipsets.subtract(s16, allrelay)
        a, b = counts(r, ab)[:2]
        c, d = counts(nb, ab)[:2]
        L.append(f"| {lab} | {a:,} | {b:,} | {c:,} | {d:,} |")
    for lab, num in [("Apple on Cloudflare vs rest of AS13335", 13335), ("Apple on Fastly vs rest of AS54113", 54113),
                     ("Apple on Akamai vs rest of AS36183", 36183)]:
        sp = df.asn_space(asn, num)
        r = ipsets.intersect(rel["relay_apple_icloud"], sp)
        nb = ipsets.subtract(sp, allrelay)
        a, b = counts(r, ab)[:2]
        c, d = counts(nb, ab)[:2]
        L.append(f"| {lab} | {a:,} | {b:,} | {c:,} | {d:,} |")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
