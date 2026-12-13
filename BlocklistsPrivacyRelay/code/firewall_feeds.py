"""Q2: every IPv4 feed that router / firewall packages offer (OpenWrt banIP, pfSense pfBlockerNG) x shared-egress sets.

Usage: python -I firewall_feeds.py <banip.feeds> <pfblockerng_feeds.json> <relay_sets_dir> <download_dir> <out_md>
Downloads each feed URL once (skips URLs with {placeholders}, country / ASN feeds and failures), parses it with
ipsets.parse_text (rbldnsd zones included) and reports the share of each key set that the feed covers.
"""
import json
import os
import re
import sys
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_lists as cl  # noqa: E402
import ipsets  # noqa: E402

UA = "Mozilla/5.0 (research-blocklist-measurement)"
KEY = [("relay_apple_icloud", "Apple"), ("relay_cloudflare_egress_not_apple", "WARP"), ("vendor_relay_google_vpn", "Google VPN"),
       ("vendor_relay_chrome_ip_protection", "Chrome IPP"), ("vendor_swg_zscaler", "Zscaler"),
       ("vendor_swg_cisco_umbrella_sig", "Cisco SIG"), ("vendor_swg_netskope_shared", "Netskope"),
       ("vendor_swg_ms_global_secure_access", "MS GSA"), ("vendor_swg_fortisase", "FortiSASE"),
       ("vendor_control_starlink", "Starlink"), ("vendor_tor_exits_bulk", "Tor")]


def feeds(banip, pfb):
    out = {}
    for k, v in json.load(open(banip, encoding="utf-8")).items():
        u = v.get("url_4", "")
        if u:
            out.setdefault(u, []).append(f"banIP:{k}")
    d = json.load(open(pfb, encoding="utf-8"))
    for grp, g in d.get("ipv4", {}).items():
        for f in g.get("feeds", []):
            name = f.get("header") or f.get("name") or f.get("feed") or "?"
            for u in [f.get("url", "")] + [a.get("url", "") for a in f.get("alternate", [])]:
                if u:
                    out.setdefault(u, []).append(f"pfB:{grp}/{name}")
    return {u: n for u, n in out.items() if "{" not in u and "ipdeny.com" not in u and "asn.ipinfo" not in u}


def fetch(u, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            data = r.read()
        open(path, "wb").write(data)
        return True
    except Exception as e:  # noqa: BLE001
        print("FAIL", u[:90], repr(e)[:60], flush=True)
        return False


def main():
    banip, pfb, rel_dir, dl, out = sys.argv[1:6]
    os.makedirs(dl, exist_ok=True)
    rel = {}
    for k, label in KEY:
        iv = ipsets.load_cidr_file(os.path.join(rel_dir, k + ".txt"))[0]
        rel[label] = (np.array(iv, dtype=np.int64).reshape(-1, 2), ipsets.size(iv))
    rows, failed = [], []
    for u, names in sorted(feeds(banip, pfb).items(), key=lambda kv: kv[1][0]):
        fn = re.sub(r"[^A-Za-z0-9._-]+", "_", u.split("://", 1)[1])[:150]
        p = os.path.join(dl, fn)
        if not fetch(u, p):
            failed.append((names, u))
            continue
        try:
            ranges = any(k in u for k in ("dshield", "block.txt", "ipcat"))
            text = ipsets.read_bytes(p)
            lines = text.splitlines()
            excl = "\n".join(l[1:] for l in lines if l.startswith("!"))  # rbldnsd exclusions
            body = "\n".join(l for l in lines if not l.startswith("!") and not re.search(r"(^|\s)0\.0\.0\.0/0\b", l))
            iv, n_ent, wide, _ = ipsets.parse_text(body, ranges=ranges)
            if excl:
                iv = ipsets.subtract(iv, ipsets.parse_text(excl)[0])
            if ipsets.size(iv) > 2 ** 31:
                failed.append((names, u + " (covers > half of IPv4: malformed)"))
                continue
        except Exception as e:  # noqa: BLE001
            failed.append((names, u + " parse " + repr(e)[:40]))
            continue
        if not iv:
            failed.append((names, u + " (no IPv4 parsed)"))
            continue
        cov = cl.coverage_fn(iv)
        sh = {lab: cl.overlap_v4(cov, a) / n for lab, (a, n) in rel.items()}
        rows.append((", ".join(names), u, ipsets.size(iv), sh))
        print(names[0], ipsets.size(iv), flush=True)
    labels = [lab for _, lab in KEY]
    L = ["# Firewall-package feeds × shared-egress sets (2026-12-13)", "",
         f"Feeds offered by OpenWrt banIP (`banip.feeds`) and pfSense pfBlockerNG (`pfblockerng_feeds.json`). "
         f"{len(rows)} IPv4 feeds parsed, {len(failed)} failed or empty. Cell = share of the set's IPv4 addresses on the feed. "
         "Feeds that hit nothing in any set are listed only at the end.", "",
         "| Feed (package:name) | Feed IPv4 | " + " | ".join(labels) + " |", "|---|---|" + "---|" * len(labels)]
    zero = []
    for names, u, n, sh in sorted(rows, key=lambda r: -max(r[3][l] for l in labels[:9])):
        if max(sh.values()) == 0:
            zero.append(names)
            continue
        L.append(f"| {names} | {n:,} | " + " | ".join(("**" if sh[l] >= 0.05 else "") + f"{sh[l]:.2%}" + ("**" if sh[l] >= 0.05 else "") if sh[l] else "0" for l in labels) + " |")
    L += ["", f"**Feeds with no hit in any set ({len(zero)}):** " + "; ".join(zero), "",
          f"**Failed / empty ({len(failed)}):** " + "; ".join(f"{', '.join(n)} ({u[:70]})" for n, u in failed)]
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
