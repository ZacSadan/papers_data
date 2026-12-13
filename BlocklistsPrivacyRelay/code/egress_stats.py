"""Public-data stats on relay egress lists (Part A safe: public inputs only).

Usage: python -I egress_stats.py <apple_csv> <hroost_txt> <cloudflare_local_csv> <cloudflare_ips_v4>
"""
import csv
import ipaddress
import sys
from collections import Counter


def read_prefixes(path, csv_mode):
    nets = []
    with open(path, encoding="utf-8", errors="replace") as f:
        rows = csv.reader(f) if csv_mode else ([l.strip()] for l in f)
        for row in rows:
            if not row or not row[0] or row[0].startswith("#"):
                continue
            try:
                nets.append((ipaddress.ip_network(row[0].strip(), strict=False), row))
            except ValueError:
                pass
    return nets


def summary(name, nets):
    v4 = [n for n, _ in nets if n.version == 4]
    v6 = [n for n, _ in nets if n.version == 6]
    v4_addr = sum(n.num_addresses for n in ipaddress.collapse_addresses(v4))
    v6_48 = sum(max(1, n.num_addresses >> 80) for n in ipaddress.collapse_addresses(v6))
    print(f"{name}: {len(nets)} rows | v4 {len(v4)} prefixes, {v4_addr:,} addresses "
          f"| v6 {len(v6)} prefixes, ~{v6_48:,} /48-equivalents")
    return v4, v6


def covered(nets, by):
    """Share of nets that sit inside any prefix of `by` (same version)."""
    by_sorted = list(ipaddress.collapse_addresses(by))
    hit = sum(1 for n in nets if any(n.subnet_of(b) for b in by_sorted if b.version == n.version))
    return hit


def main():
    apple_p, hroost_p, cf_local_p, cf_v4_p = sys.argv[1:5]
    apple = read_prefixes(apple_p, True)
    hroost = read_prefixes(hroost_p, False)
    cf_local = read_prefixes(cf_local_p, True)
    cf_v4 = read_prefixes(cf_v4_p, False)

    a4, a6 = summary("Apple CSV", apple)
    h4, h6 = summary("hroost mirror", hroost)
    c4, c6 = summary("Cloudflare local-ip-ranges", cf_local)
    summary("Cloudflare ips-v4", cf_v4)

    print("Apple countries:", len({r[1] for _, r in apple if len(r) > 1}),
          "| cities:", len({(r[1], r[3]) for _, r in apple if len(r) > 3}))
    print("Top Apple v4 /8 blocks:", Counter(str(n.supernet(new_prefix=8)) for n in a4).most_common(6))

    # Does the hroost mirror cover the same address space as Apple's CSV?
    a4c, h4c = set(ipaddress.collapse_addresses(a4)), set(ipaddress.collapse_addresses(h4))
    print("Apple v4 collapsed == hroost v4 collapsed:", a4c == h4c)

    cf_space4 = [n for n, _ in cf_v4]
    print(f"Apple v4 prefixes inside Cloudflare ips-v4: {covered(a4, cf_space4)} / {len(a4)}")
    cf_local4 = list(ipaddress.collapse_addresses(c4))
    print(f"Apple v4 prefixes inside Cloudflare local-ip-ranges: {covered(a4, cf_local4)} / {len(a4)}")


if __name__ == "__main__":
    main()
