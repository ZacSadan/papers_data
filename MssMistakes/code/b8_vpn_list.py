"""B8 helper: build vpn_servers.csv (provider,prefix,kind) from public VPN server lists.

Sources (all public, no login):
  - Mullvad relay list   https://api.mullvad.net/www/relays/all/      -> kind 'entry' (ipv4_addr_in / ipv6_addr_in)
  - Proton VPN logicals  https://api.protonvpn.ch/vpn/logicals        -> kind 'exit' (ExitIP) and 'entry' (EntryIP)
  - X4BNet lists_vpn     .../X4BNet/lists_vpn/main/output/vpn/ipv4.txt -> kind 'range' (VPN-provider datacenter CIDRs, broad)

A source that fails (for example Proton answering 401/422) is skipped and reported; the others are still written.
Single addresses are written as /32 or /128. Output has a header row.

Usage: python -I b8_vpn_list.py vpn_servers.csv

Local copies win over the network: if data/mullvad_relays.json or data/proton_logicals.json
exists (saved by hand, for example from a network without the ISP filter), it is read instead of the URL.
"""
import csv, ipaddress, json, os, sys, urllib.request

UA = "Mozilla/5.0 (compatible; vpn-list-research/0.1; academic measurement)"
X4B = "https://raw.githubusercontent.com/X4BNet/lists_vpn/main/output/vpn/ipv4.txt"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
LOCAL = {
    "https://api.mullvad.net/www/relays/all/": "mullvad_relays.json",
    "https://api.protonvpn.ch/vpn/logicals": "proton_logicals.json",
}


def get(url):
    local = os.path.join(DATA, LOCAL.get(url, "\0"))
    if url in LOCAL and os.path.exists(local):
        print(f"  (reading local {LOCAL[url]})")
        with open(local, encoding="utf-8-sig") as f:
            return f.read()
    headers = {"User-Agent": UA, "Accept": "application/json, text/plain"}
    if "protonvpn" in url:  # Proton refuses requests without it (error 5002)
        headers["x-pm-appversion"] = "linux-vpn@4.1.0"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def norm(s):
    """Return a CIDR string, or None if s is not an IP or network."""
    try:
        return str(ipaddress.ip_network(s.strip(), strict=False))
    except ValueError:
        return None


def mullvad():
    rows = []
    for r in json.loads(get("https://api.mullvad.net/www/relays/all/")):
        if r.get("active") is False:
            continue
        for key in ("ipv4_addr_in", "ipv6_addr_in"):
            p = norm(r.get(key) or "")
            if p:
                rows.append(("mullvad_" + (r.get("type") or "unknown"), p, "entry"))
    return rows


def proton():
    rows = []
    for ls in json.loads(get("https://api.protonvpn.ch/vpn/logicals")).get("LogicalServers", []):
        for s in ls.get("Servers", []):
            for key, kind in (("ExitIP", "exit"), ("EntryIP", "entry")):
                p = norm(s.get(key) or "")
                if p:
                    rows.append(("proton", p, kind))
    return rows


def x4bnet():
    rows = []
    for line in get(X4B).splitlines():
        line = line.split("#")[0].strip()
        p = norm(line) if line else None
        if p:
            rows.append(("x4bnet_vpn", p, "range"))
    return rows


def main(dst):
    out = set()
    for name, fn in (("mullvad", mullvad), ("proton", proton), ("x4bnet", x4bnet)):
        try:
            got = fn()
            out.update(got)
            print(f"{name}: {len(got)} rows")
        except Exception as e:  # skip a failing source, keep the rest
            print(f"{name}: SKIPPED ({type(e).__name__}: {e})")
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["provider", "prefix", "kind"])
        w.writerows(sorted(out))
    print(f"wrote {len(out)} rows to {dst}")


if __name__ == "__main__":
    main(sys.argv[1])
