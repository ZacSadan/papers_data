"""Cross every public blocklist with every shared-egress ("relay") set.

Usage: python -I cross_lists.py <public_dir> <relay_sets_dir> <out_tsv>
Blocklists read from:
  feeds/firehol/blocklist-ipsets/*.ipset|*.netset   (category from the FireHOL header; organizations skipped)
  feeds/direct/<latest date>/*                        (category from DIRECT_CAT)
  feeds/git_history/<x4bnet_*, ipcat_datacenters>/    (latest version; category hosting_vpn)
Output (long format): list, list_kind, category, relay_set, relay_v4, listed_v4, share_v4, listed_v4_wide, relay_v6_nets, listed_v6_nets
  listed_v4_wide = addresses covered by list entries wider than /24 (whole-network listings).
"""
import glob
import ipaddress
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipsets  # noqa: E402

DIRECT_CAT = {
    "spamhaus": "reputation", "binarydefense": "attacks", "greensnow": "attacks", "x4bnet_vpn": "classifier_vpn",
    "x4bnet_datacenter": "classifier_hosting", "ipcat": "classifier_hosting", "ipsum": "attacks", "abuseipdb": "abuse",
    "feodo": "malware", "tor_": "anonymizers", "emerging_block": "attacks", "et_compromised": "attacks",
    "sfs_": "abuse", "blocklist_de": "attacks", "cins": "reputation", "dshield": "attacks", "botscout": "abuse",
    "honeypot": "spam",
}
RANGE_FILES = ("dshield_block", "ipcat", "spamhaus_asndrop")


def coverage_fn(iv):
    """Return f(x) = number of list addresses < x (vectorised over numpy int64 arrays)."""
    if not iv:
        return lambda x: np.zeros_like(x)
    s = np.array([a for a, _ in iv], dtype=np.int64)
    e = np.array([b for _, b in iv], dtype=np.int64)
    cum = np.concatenate([[0], np.cumsum(e - s + 1)])

    def f(x):
        i = np.searchsorted(s, x, side="right") - 1
        out = np.zeros_like(x)
        ok = i >= 0
        ii = i[ok]
        out[ok] = cum[ii] + np.minimum(x[ok], e[ii] + 1) - s[ii]
        return out
    return f


def overlap_v4(cov, rel):
    if len(rel) == 0:
        return 0
    return int((cov(rel[:, 1] + 1) - cov(rel[:, 0])).sum())


def v6_intervals(nets):
    return ipsets.merge([(int(n.network_address), int(n.broadcast_address)) for n in nets])


def overlap_v6_count(list6, rel6_nets):
    """Number of relay v6 networks that overlap any list v6 interval."""
    if not list6 or not rel6_nets:
        return 0
    starts = [a for a, _ in list6]
    import bisect
    hit = 0
    for n in rel6_nets:
        lo, hi = int(n.network_address), int(n.broadcast_address)
        i = bisect.bisect_right(starts, hi) - 1
        if i >= 0 and list6[i][1] >= lo:
            hit += 1
    return hit


def firehol_lists(pub):
    for p in sorted(glob.glob(os.path.join(pub, "feeds/firehol/blocklist-ipsets/*.*set"))):
        cat = ""
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.startswith("#"):
                    break
                m = re.match(r"#\s*Category\s*:\s*(\S+)", line)
                if m:
                    cat = m.group(1)
        if cat in ("organizations",):
            continue
        yield "firehol__" + os.path.basename(p).rsplit(".", 1)[0], "firehol_current", cat, p


def direct_lists(pub):
    dates = sorted(glob.glob(os.path.join(pub, "feeds/direct/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]/")))
    if not dates:
        return
    for p in sorted(glob.glob(os.path.join(dates[-1], "*"))):
        n = os.path.basename(p).rsplit(".", 1)[0]
        if os.path.getsize(p) < 200:
            continue
        cat = next((c for k, c in DIRECT_CAT.items() if n.startswith(k)), "other")
        yield "direct__" + n, "direct_current", cat, p
    for d in ("x4bnet_datacenter", "x4bnet_vpn", "ipcat_datacenters"):
        vs = sorted(glob.glob(os.path.join(pub, "feeds/git_history", d, "*.*")))
        vs = [v for v in vs if not v.endswith(".tsv")]
        if vs:
            cat = next((c for k, c in DIRECT_CAT.items() if d.startswith(k)), "other")
            yield f"git__{d}@{os.path.basename(vs[-1])[:10]}", "git_latest", cat, vs[-1]


def main():
    pub, rel_dir, out = sys.argv[1:4]
    rels = {}
    for p in sorted(glob.glob(os.path.join(rel_dir, "*.txt"))):
        name = os.path.basename(p)[:-4]
        if name == "vendor__sources":
            continue
        iv4, v6 = ipsets.load_cidr_file(p)
        rels[name] = (np.array(iv4, dtype=np.int64).reshape(-1, 2), ipsets.size(iv4), v6)
    print("relay sets:", len(rels), flush=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as g:
        g.write("list\tlist_kind\tcategory\tlist_v4\tlist_v6_nets\trelay_set\trelay_v4\tlisted_v4\tshare_v4\tlisted_v4_wide\trelay_v6_nets\tlisted_v6_nets\n")
        for name, kind, cat, path in [*firehol_lists(pub), *direct_lists(pub)]:
            try:
                ranges = any(k in name or k in os.path.basename(path) for k in RANGE_FILES)
                iv, _, wide, v6 = ipsets.parse_text(ipsets.read_bytes(path), ranges=ranges)
            except Exception as e:  # noqa: BLE001
                print("SKIP", name, repr(e)[:100])
                continue
            cov, covw = coverage_fn(iv), coverage_fn(wide)
            l6 = v6_intervals(v6)
            lsize = ipsets.size(iv)
            for rname, (rarr, rsize, r6) in rels.items():
                hit = overlap_v4(cov, rarr)
                hitw = overlap_v4(covw, rarr) if wide else 0
                h6 = overlap_v6_count(l6, r6) if l6 else 0
                g.write(f"{name}\t{kind}\t{cat}\t{lsize}\t{len(v6)}\t{rname}\t{rsize}\t{hit}\t"
                        f"{hit / rsize if rsize else 0:.6f}\t{hitw}\t{len(r6)}\t{h6}\n")
            print(f"{name:52} {cat:18} v4={lsize:>12,} v6={len(v6)}", flush=True)


if __name__ == "__main__":
    main()
