"""T5: monthly share of relay sets on archived abuse lists; when the gateway /16s left Spamhaus lists.

Usage: python -I wayback_monthly_analysis.py <public_dir> <relay_sets_dir> <monthly_dir> <out_md>
Apple is taken as of each capture month (latest hroost version on or before it; the first version before 2023-07).
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_lists as cl  # noqa: E402
import deep_findings as df  # noqa: E402
import ipsets  # noqa: E402

GW = {"Cisco 155.190/16": ("155.190.0.0", "155.190.255.255"), "iboss 136.228/16": ("136.228.0.0", "136.228.255.255"),
      "Zscaler 165.225/16": ("165.225.0.0", "165.225.255.255")}


def main():
    pub, rel_dir, mdir, out = sys.argv[1:5]
    hv = sorted(glob.glob(os.path.join(pub, "feeds/git_history/relay_apple_hroost/*.txt")))
    hv_sets = [(os.path.basename(p)[:7].replace("-", ""), ipsets.parse_text(ipsets.read_bytes(p))[0]) for p in hv]
    hv_sets = [(m, s) for m, s in hv_sets if ipsets.size(s) > 10000]  # skip empty / broken mirror versions
    warp = df.load_rel(rel_dir, "relay_cloudflare_egress_not_apple")[0]
    goog = df.load_rel(rel_dir, "vendor_relay_google_vpn")[0]
    gw = {k: [(ipsets.ip2int(a), ipsets.ip2int(b))] for k, (a, b) in GW.items()}

    def apple_at(yyyymm):
        cur = hv_sets[0][1]
        for m, s in hv_sets:
            if m <= yyyymm:
                cur = s
        return cur

    L = ["# Monthly Wayback series (T5)", "",
         "One capture per month. Apple = relay list as of that month (hroost; first version for months before 2023-07). "
         "WARP and Google VPN = current lists (their history is not used here). Gateway columns = addresses of that /16 on the list.", ""]
    for d in sorted(glob.glob(os.path.join(mdir, "*/"))):
        name = os.path.basename(d.rstrip("/\\"))
        files = sorted(glob.glob(os.path.join(d, "*.bin")))
        if not files:
            continue
        L += [f"## {name} ({len(files)} months)", "",
              "| Capture | List IPv4 | Apple (then) | WARP (now) | Google VPN (now) | " + " | ".join(GW) + " |",
              "|---|---|---|---|---|" + "---|" * len(GW)]
        for f in files:
            ts = os.path.basename(f)[:14]
            try:
                iv = ipsets.parse_text(ipsets.read_bytes(f))[0]
            except Exception:  # noqa: BLE001
                continue
            if not iv:
                continue
            cov = cl.coverage_fn(iv)
            a = apple_at(ts[:6])
            cells = []
            for s in (a, warp, goog):
                n = ipsets.size(s)
                cells.append(f"{cl.overlap_v4(cov, df.arr(s)) / n:.2%}")
            g = [f"{ipsets.size(ipsets.intersect(v, iv)):,}" for v in gw.values()]
            L.append(f"| {ts[:4]}-{ts[4:6]}-{ts[6:8]} | {ipsets.size(iv):,} | " + " | ".join(cells) + " | " + " | ".join(g) + " |")
        L.append("")
    with open(out, "w", encoding="utf-8", newline="\n") as g:
        g.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
