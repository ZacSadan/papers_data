"""Independent AS classification (referee C5 / claude M2a): the paper's name-token classes vs PeeringDB.

Question: is the "90-96% of low-MSS tests come from access networks" figure an artefact of our classifier?
Input:  results/B23a_mss_hist_2026-12-14.csv (per IP version x ASN x MSS, cap10, uncapped sites, all ASNs)
        data/peeringdb/net_2026-12-16.json (anonymous PeeringDB API: asn, name, info_type, info_types)
Output: printed tables; results/derived/peeringdb_compare.csv (per IP version x our class x PeeringDB type)
Run from the N1 folder: python -I code/n1_peeringdb.py

PeeringDB groups (primary info_type):
  access      = Cable/DSL/ISP
  vpn_capable = Content, Network Services   (hosting, CDNs, cloud; where VPN exits and proxies live)
  nsp         = NSP (transit; also many hosting/VPN providers) -> reported both ways
  other_org   = Enterprise, Educational/Research, Non-Profit, Government, Route Server, Route Collector
  unknown     = not in PeeringDB, or no type
Strict variant: an AS counts as vpn_capable if ANY of its info_types is Content / Network Services / NSP.
"""
import csv
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n1_tokens import classify   # n1_tokens.py is not released: supply your own classify(asn, as_name) -> class name

OURS_VPN = {"hosting", "cloud_platform", "secure_gateway"}  # the paper's "VPN-capable" side
PDB_GROUP = {
    "Cable/DSL/ISP": "access",
    "Content": "vpn_capable",
    "Network Services": "vpn_capable",
    "NSP": "nsp",
}
VPN_TYPES = {"Content", "Network Services", "NSP"}

pdb = {}
for x in json.load(open("data/peeringdb/net_2026-12-16.json", encoding="utf-8"))["data"]:
    pdb[str(x["asn"])] = (x.get("info_type") or "", x.get("info_types") or [])


def pdb_group(asn):
    t, ts = pdb.get(asn, ("", []))
    if not t:
        return "unknown"
    return PDB_GROUP.get(t, "other_org")


def pdb_strict_vpn(asn):
    t, ts = pdb.get(asn, ("", []))
    return bool(set(ts) & VPN_TYPES) or t in VPN_TYPES


# per (v, asn): tests, low tests, name
agg = defaultdict(lambda: [0, 0, ""])
for r in csv.DictReader(open("results/B23a_mss_hist_2026-12-14.csv", encoding="utf-8")):
    k = ("v6" if r["v6"] == "true" else "v4", r["asn"])
    n = int(r["tests_cap10"])
    agg[k][0] += n
    agg[k][1] += n * (int(r["mss"]) < 1400)
    agg[k][2] = r["as_name"]

rows = []
for v in ("v4", "v6"):
    print(f"\n==================== {v} ====================")
    low = defaultdict(int)       # pdb group -> low tests
    tot = defaultdict(int)       # pdb group -> tests
    cross = defaultdict(int)     # (our class, pdb group) -> low tests
    strict_vpn_low = 0
    ours_vpn_low = 0
    union_vpn_low = 0
    union_nonsp_low = 0   # ours VPN-capable OR PeeringDB Content / Network Services (NSP not counted)
    ours_vpn_cls = 0      # ours VPN-capable, restricted to ASes PeeringDB classifies
    disagree = defaultdict(lambda: [0, 0, "", ""])  # asn -> low, tests, name, pdb type
    all_low = 0
    for (vv, asn), (n, lo, name) in agg.items():
        if vv != v:
            continue
        g = pdb_group(asn)
        c = classify(asn, name)
        low[g] += lo
        tot[g] += n
        cross[(c, g)] += lo
        all_low += lo
        ov = c in OURS_VPN
        pv = g in ("vpn_capable", "nsp") or pdb_strict_vpn(asn)
        ours_vpn_low += lo * ov
        strict_vpn_low += lo * pdb_strict_vpn(asn)
        union_vpn_low += lo * (ov or pv)
        union_nonsp_low += lo * (ov or g == "vpn_capable")
        ours_vpn_cls += lo * (ov and g != "unknown")
        if not ov and g in ("vpn_capable", "nsp") and lo:
            d = disagree[asn]
            d[0] += lo; d[1] += n; d[2] = name; d[3] = pdb[asn][0]

    print(f"low-MSS (<1400) tests: {all_low:,}")
    print("PeeringDB group  share of low tests   share of all tests   low share within group")
    alltests = sum(tot.values())
    for g in ("access", "vpn_capable", "nsp", "other_org", "unknown"):
        print(f"  {g:12s}  {100*low[g]/all_low:6.1f}%            {100*tot[g]/alltests:6.1f}%             {100*low[g]/tot[g] if tot[g] else 0:5.1f}%")
        rows.append({"v": v, "measure": "pdb_group_share_of_low", "key": g, "value": round(100 * low[g] / all_low, 2)})

    cls = sum(low[g] for g in ("access", "vpn_capable", "nsp", "other_org"))
    a_len = 100 * (1 - low["vpn_capable"] / cls)                       # NSP counted as access-side
    a_str = 100 * (1 - (low["vpn_capable"] + low["nsp"]) / cls)        # NSP counted as VPN-capable
    a_acc = 100 * low["access"] / cls                                  # only Cable/DSL/ISP counts as access
    print(f"\nAmong low tests in ASes PeeringDB classifies ({100*cls/all_low:.1f}% of low tests):")
    print(f"  access share, NSP on access side        : {a_len:.1f}%")
    print(f"  access share, NSP on VPN side           : {a_str:.1f}%")
    print(f"  only Cable/DSL/ISP counted as access    : {a_acc:.1f}%  (Enterprise/Edu/etc. counted against)")
    print(f"Over ALL low tests (unknown = access, as our classifier does by default):")
    print(f"  ours  : {100*(1-ours_vpn_low/all_low):.1f}%")
    print(f"  PeeringDB primary, NSP VPN side : {100*(1-(low['vpn_capable']+low['nsp'])/all_low):.1f}%")
    print(f"  PeeringDB any type VPN-capable  : {100*(1-strict_vpn_low/all_low):.1f}%")
    print(f"  union (either classifier says VPN-capable): {100*(1-union_vpn_low/all_low):.1f}%")
    print(f"  union, NSP not counted as VPN-capable     : {100*(1-union_nonsp_low/all_low):.1f}%")
    print(f"Same subset (ASes PeeringDB classifies): ours {100*(1-ours_vpn_cls/cls):.1f}% vs PeeringDB (NSP access side) {a_len:.1f}%")
    for k, val in (("access_classified_nsp_access", a_len), ("access_classified_nsp_vpn", a_str),
                   ("access_classified_only_isp", a_acc), ("pdb_coverage_of_low", 100 * cls / all_low),
                   ("access_all_ours", 100 * (1 - ours_vpn_low / all_low)),
                   ("access_all_pdb_strict", 100 * (1 - strict_vpn_low / all_low)),
                   ("access_all_union", 100 * (1 - union_vpn_low / all_low)),
                   ("access_all_union_nsp_access", 100 * (1 - union_nonsp_low / all_low)),
                   ("access_classified_ours", 100 * (1 - ours_vpn_cls / cls))):
        rows.append({"v": v, "measure": k, "key": "", "value": round(val, 2)})

    print("\nCross-tab of low tests: our class (rows) x PeeringDB group (cols), % of all low tests")
    groups = ("access", "vpn_capable", "nsp", "other_org", "unknown")
    print("  " + " " * 15 + "".join(f"{g:>12}" for g in groups))
    for c in sorted({c for c, _ in cross}, key=lambda c: -sum(cross[(c, g)] for g in groups)):
        print(f"  {c:15s}" + "".join(f"{100*cross[(c, g)]/all_low:11.1f}%" for g in groups))
        for g in groups:
            rows.append({"v": v, "measure": "cross_low", "key": f"{c}|{g}", "value": round(100 * cross[(c, g)] / all_low, 3)})

    print("\nLargest disagreements: we say access, PeeringDB says Content / Network Services / NSP (low tests)")
    for asn, (lo, n, name, t) in sorted(disagree.items(), key=lambda x: -x[1][0])[:12]:
        print(f"  AS{asn:<7} {name[:38]:38s} {t:17s} low {lo:7,} of {n:7,} ({100*lo/n:5.1f}%)  = {100*lo/all_low:4.1f}% of low")

os.makedirs("results/derived", exist_ok=True)
with open("results/derived/peeringdb_compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["v", "measure", "key", "value"])
    w.writeheader()
    w.writerows(rows)
print("\nwrote results/derived/peeringdb_compare.csv")
