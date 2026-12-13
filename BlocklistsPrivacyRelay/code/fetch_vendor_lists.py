"""Download shared-egress vendor lists (privacy relays, SWG/SASE, VPNs, Tor, Starlink) and normalise to CIDR text.

Usage: python -I fetch_vendor_lists.py <raw_dir> <norm_dir>
Writes <raw_dir>/<name>.raw and <norm_dir>/<set>.txt, plus <norm_dir>/_sources.tsv (set, kind, url, snapshot, v4, v6).
kind: official = vendor URL now; wayback = vendor URL archived (latest 200); mirror = third-party GitHub copy;
      documented = ranges typed from vendor documentation (verify before citing).
Some hosts were unreachable from our network; those come from Wayback or mirrors.
"""
import gzip
import ipaddress
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = "research-relay-list-fetch/0.1"
DISP = "https://raw.githubusercontent.com/disposable/cloud-ip-ranges/master/txt/{}.txt"
ZS_CLOUDS = ["zscaler.net", "zscalertwo.net", "zscalerthree.net", "zscloud.net", "zscalerbeta.net", "zscalergov.net"]

SOURCES = [  # (set, kind, url)
    ("relay_google_vpn", "official", "https://www.gstatic.com/g1vpn/geofeed"),
    ("relay_chrome_ip_protection", "wayback", "https://www.gstatic.com/ipprotection/geofeed"),
    *[("swg_zscaler", "official", f"https://config.zscaler.com/api/{c}/cenr/json") for c in ZS_CLOUDS],
    ("swg_fortisase", "official", "https://portal.prod.fortisase.com/api/v1/public/egress/ips"),
    ("vpn_pia", "official", "https://serverlist.piaservers.net/vpninfo/servers/v6"),
    ("control_starlink", "official", "https://geoip.starlinkisp.net/feed.csv"),
    ("vpn_mullvad", "wayback", "https://api.mullvad.net/www/relays/all/"),
    ("tor_exits_bulk", "wayback", "https://check.torproject.org/torbulkexitlist"),
    *[(f"vpn_{n.replace('-', '_')}", "mirror", DISP.format(n)) for n in [
        "nordvpn", "surfshark", "windscribe", "expressvpn", "ivpn", "cyberghost", "purevpn", "ipvanish",
        "hidemyass", "privado", "vyprvpn", "torguard", "protonvpn", "airvpn", "privatevpn", "ovpn",
        "vpn-unlimited", "fastestvpn", "slickvpn", "vpnsecure"]],
    ("mirror_disposable_zscaler", "mirror", DISP.format("zscaler")),
    ("mirror_disposable_apple_private_relay", "mirror", DISP.format("apple-private-relay")),
    ("mirror_disposable_mullvad", "mirror", DISP.format("mullvad")),
    ("mirror_disposable_tor", "mirror", DISP.format("tor")),
]
DOCUMENTED = {  # set: (doc url, ranges) -- typed from vendor docs via a research pass; verify before citing
    "swg_ms_global_secure_access": ("https://learn.microsoft.com/en-us/entra/global-secure-access/reference-points-of-presence",
                                    ["128.94.0.0/19", "151.206.0.0/16"]),
    "swg_cisco_umbrella_sig": ("Cisco KB 224803 (Umbrella SIG egress)", ["155.190.0.0/16", "146.112.0.0/16", "151.186.0.0/16"]),
    "swg_netskope_shared": ("https://docs.netskope.com/en/newedge-ip-ranges-for-allowlisting",
                            ["162.10.0.0/17", "163.116.128.0/17", "31.186.239.0/24", "8.36.116.0/24", "8.39.144.0/24"]),
}

RE4 = re.compile(r"(?<![\d.])((?:\d{1,3}\.){3}\d{1,3})(?:/(\d{1,2}))?(?![\d.])")
RE6 = re.compile(r"(?<![0-9A-Fa-f:])((?:[0-9A-Fa-f]{1,4}:){2,7}[0-9A-Fa-f:]*(?:/\d{1,3})?)")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def wayback_latest(url):
    q = urllib.parse.urlencode({"url": url, "output": "json", "filter": "statuscode:200", "fl": "timestamp", "limit": "-1"})
    rows = json.loads(get("https://web.archive.org/cdx/search/cdx?" + q) or b"[]")
    if len(rows) < 2:
        return None, None
    ts = rows[-1][0]
    return ts, get(f"https://web.archive.org/web/{ts}id_/{url}")


def extract(text):
    v4, v6 = set(), set()
    for m in RE4.finditer(text):
        try:
            v4.add(ipaddress.IPv4Network(f"{m.group(1)}/{m.group(2) or 32}", strict=False))
        except ValueError:
            pass
    for m in RE6.finditer(text):
        s = m.group(1)
        if s.count(":") < 2 or "::::" in s:
            continue
        try:
            n = ipaddress.IPv6Network(s if "/" in s else s + "/128", strict=False)
            if not n.is_private and not n.is_link_local:
                v6.add(n)
        except ValueError:
            pass
    v4 = {n for n in v4 if not (n.is_private or n.is_loopback or n.is_reserved or n.is_multicast or n.network_address.packed[0] == 0)}
    return v4, v6


def main():
    raw_dir, norm = sys.argv[1], sys.argv[2]
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(norm, exist_ok=True)
    acc = {}
    meta = []
    for i, (name, kind, url) in enumerate(SOURCES):
        try:
            snap = "now"
            if kind == "wayback":
                snap, body = wayback_latest(url)
                if body is None:
                    raise RuntimeError("no wayback capture")
                time.sleep(1.5)
            else:
                body = get(url)
            if body[:2] == b"\x1f\x8b":
                body = gzip.decompress(body)
            with open(os.path.join(raw_dir, f"{name}__{i}.raw"), "wb") as f:
                f.write(body)
            v4, v6 = extract(body.decode("utf-8", errors="replace"))
            a = acc.setdefault(name, [set(), set(), kind, []])
            a[0] |= v4; a[1] |= v6; a[3].append(f"{url}@{snap}")
            print(f"{name:40} {kind:9} v4={len(v4):6} v6={len(v6):6} {snap}", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"{name:40} {kind:9} FAILED {repr(e)[:120]}", flush=True)
    for name, (doc, cidrs) in DOCUMENTED.items():
        acc[name] = [{ipaddress.IPv4Network(c) for c in cidrs}, set(), "documented", [doc]]
    with open(os.path.join(norm, "_sources.tsv"), "w", encoding="utf-8", newline="\n") as idx:
        idx.write("set\tkind\tsources\tv4_entries\tv6_entries\n")
        for name, (v4, v6, kind, srcs) in sorted(acc.items()):
            with open(os.path.join(norm, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                for n in ipaddress.collapse_addresses(v4):
                    f.write(f"{n}\n")
                for n in ipaddress.collapse_addresses(v6):
                    f.write(f"{n}\n")
            idx.write(f"{name}\t{kind}\t{' | '.join(srcs)}\t{len(v4)}\t{len(v6)}\n")


if __name__ == "__main__":
    main()
