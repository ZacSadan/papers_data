"""Build shared-egress ("relay") address sets from public sources into one CIDR file per set.

Usage: python -I build_relay_sets.py <public_dir> <out_dir>
  <public_dir> = data/public (expects 2026-12-13/, feeds/git_history/relay_apple_hroost/, asn/)
Extra vendor egress lists can be dropped into <out_dir>/../vendor_lists/<set>.<ext>; they are parsed as-is.
"""
import csv
import glob
import gzip
import ipaddress
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipsets  # noqa: E402


def write_set(out, name, iv4, v6):
    with open(os.path.join(out, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
        for lo, hi in iv4:
            for n in ipaddress.summarize_address_range(ipaddress.IPv4Address(lo), ipaddress.IPv4Address(hi)):
                f.write(f"{n}\n")
        for n in ipaddress.collapse_addresses(v6):
            f.write(f"{n}\n")
    print(f"{name:34} v4={ipsets.size(iv4):>12,} v6_nets={len(v6)}")


def main():
    pub, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    hist = sorted(glob.glob(os.path.join(pub, "feeds/git_history/relay_apple_hroost/*.txt")))
    apple4, apple6 = ipsets.load_cidr_file(hist[-1])
    write_set(out, "relay_apple_icloud", apple4, apple6)
    cf4, cf6 = ipsets.load_cidr_file(os.path.join(pub, "2026-12-13/cloudflare_local-ip-ranges.csv"))
    write_set(out, "relay_cloudflare_egress_all", cf4, cf6)
    def v6iv(nets):
        return ipsets.merge([(int(n.network_address), int(n.broadcast_address)) for n in nets])

    cf6_only = []
    for lo, hi in ipsets.subtract(v6iv(cf6), v6iv(apple6)):
        cf6_only.extend(ipaddress.summarize_address_range(ipaddress.IPv6Address(lo), ipaddress.IPv6Address(hi)))
    write_set(out, "relay_cloudflare_egress_not_apple", ipsets.subtract(cf4, apple4), cf6_only)

    # ASN-derived sets (upper bound of each vendor's space)
    vend = defaultdict(set)
    cat = {}
    with open(os.path.join(pub, "asn/vendor_asns_curated.tsv"), encoding="utf-8") as f:
        rows = [l for l in f if not l.startswith("#")]
    for r in csv.DictReader(rows, delimiter="\t"):
        vend[r["vendor"]].add(r["asn"])
        cat[r["vendor"]] = r["category"]
    asn2v = {a: v for v, s in vend.items() for a in s}
    v4 = defaultdict(list)
    v6 = defaultdict(list)
    src = sorted(glob.glob(os.path.join(pub, "asn/ip2asn-combined_*.tsv.gz")))[-1]
    with gzip.open(src, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            s, e, a = line.split("\t", 3)[:3]
            v = asn2v.get(a)
            if not v:
                continue
            if ":" in s:
                v6[v].extend(ipaddress.summarize_address_range(ipaddress.IPv6Address(s), ipaddress.IPv6Address(e)))
            else:
                v4[v].append((ipsets.ip2int(s), ipsets.ip2int(e)))
    for v in sorted(vend):
        write_set(out, f"asn_{cat[v]}__{v}", ipsets.merge(v4[v]), v6[v])

    for p in sorted(glob.glob(os.path.join(out, "..", "vendor_lists", "*"))):
        name = "vendor_" + os.path.splitext(os.path.basename(p))[0]
        iv, _, _, six = ipsets.parse_text(ipsets.read_bytes(p))
        write_set(out, name, iv, six)


if __name__ == "__main__":
    main()
