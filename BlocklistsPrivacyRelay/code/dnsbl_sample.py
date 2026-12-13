"""T8 (scaled): DNSBL lookups on a stratified sample of every shared-egress set.

Stage 1: one RANDOM IPv4 address per /24 of each set (stratified sample: share of hits estimates the per-address
         listed share; better than always .1, which may be special). Small sets (< 2,000 addresses): every address.
Stage 2 (optional, --stage2): every address of each /24 that had a stage-1 hit (concentration inside pools).
IPv6: up to 500 random prefixes per set, one random address each, for zones that support IPv6.

Usage: python -I dnsbl_sample.py <relay_sets_dir> <out_dir> [--stage2] [--threads N]
Writes <out_dir>/targets.tsv, <out_dir>/answers.tsv (set, ip, zone, answer), resumable.
Terms: low-volume, non-commercial use of free public DNSBLs. Zones that require registration are not used.
"""
import concurrent.futures as cf
import glob
import ipaddress
import os
import random
import socket
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ipsets  # noqa: E402

ZONES_V4 = ["bl.spamcop.net", "dnsbl.dronebl.org", "psbl.surriel.com", "bl.mailspike.net", "spam.spamrats.com",
            "dnsbl.spfbl.net", "all.s5h.net", "bl.0spam.org"]
ZONES_V6 = ["dnsbl.dronebl.org", "dnsbl.spfbl.net", "bl.0spam.org", "bl.mailspike.net"]
SKIP_PREFIX = ("asn_", "vendor_mirror_", "relay_cloudflare_egress_all", "vendor__sources")


def rev(ip):
    a = ipaddress.ip_address(ip)
    if a.version == 4:
        return ".".join(reversed(ip.split(".")))
    return ".".join(reversed(a.exploded.replace(":", "")))


def lookup(ip, zone):
    try:
        return ",".join(sorted(socket.gethostbyname_ex(f"{rev(ip)}.{zone}")[2]))
    except socket.gaierror:
        return ""
    except Exception as e:  # noqa: BLE001
        return "ERR:" + type(e).__name__


def targets(rel_dir, rng):
    out = []
    for p in sorted(glob.glob(os.path.join(rel_dir, "*.txt"))):
        name = os.path.basename(p)[:-4]
        if name.startswith(SKIP_PREFIX):
            continue
        iv, v6 = ipsets.load_cidr_file(p)
        if ipsets.size(iv) < 2000:
            ips = [x for a, b in iv for x in range(a, b + 1)]
        else:
            blocks = {}
            for a, b in iv:
                x = a
                while x <= b:
                    blk = x >> 8
                    end = min(b, (blk << 8) | 255)
                    blocks.setdefault(blk, []).append((x, end))
                    x = end + 1
            ips = []
            for blk, parts in sorted(blocks.items()):
                n = sum(e - s + 1 for s, e in parts)
                k = rng.randrange(n)
                for s, e in parts:
                    if k <= e - s:
                        ips.append(s + k)
                        break
                    k -= e - s + 1
        for x in ips:
            out.append((name, str(ipaddress.IPv4Address(x)), "v4"))
        for n in rng.sample(v6, min(500, len(v6))):
            host = int(n.network_address) + rng.randrange(min(n.num_addresses, 2 ** 64))
            out.append((name, str(ipaddress.IPv6Address(host)), "v6"))
    return out


def main():
    rel_dir, out_dir = sys.argv[1:3]
    threads = int(sys.argv[sys.argv.index("--threads") + 1]) if "--threads" in sys.argv else 20
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(13)
    tpath = os.path.join(out_dir, "targets.tsv")
    if not os.path.exists(tpath):
        t = targets(rel_dir, rng)
        with open(tpath, "w", encoding="utf-8", newline="\n") as f:
            f.writelines(f"{a}\t{b}\t{c}\n" for a, b, c in t)
    t = [l.rstrip("\n").split("\t") for l in open(tpath, encoding="utf-8")]
    if "--stage2" in sys.argv:
        hits = set()
        for l in open(os.path.join(out_dir, "answers.tsv"), encoding="utf-8"):
            s, ip, z, ans = l.rstrip("\n").split("\t")
            if ans.startswith("127.") and ":" not in ip:
                hits.add((s, ip.rsplit(".", 1)[0]))
        t = [(s, f"{p}.{i}", "v4") for s, p in sorted(hits) for i in range(256)]
    apath = os.path.join(out_dir, "answers.tsv")
    done = set()
    if os.path.exists(apath):
        done = {tuple(l.split("\t")[:3]) for l in open(apath, encoding="utf-8")}
    jobs = [(s, ip, z) for s, ip, fam in t for z in (ZONES_V4 if fam == "v4" else ZONES_V6) if (s, ip, z) not in done]
    print("targets", len(t), "queries", len(jobs), flush=True)
    with open(apath, "a", encoding="utf-8", newline="\n") as g, cf.ThreadPoolExecutor(threads) as ex:
        futs = {ex.submit(lookup, ip, z): (s, ip, z) for s, ip, z in jobs}
        for i, fu in enumerate(cf.as_completed(futs)):
            s, ip, z = futs[fu]
            g.write(f"{s}\t{ip}\t{z}\t{fu.result()}\n")
            if i % 5000 == 0:
                g.flush()
                print(i, flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
