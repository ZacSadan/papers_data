"""Analyse B20 (small ASes, cap effect), B21 (declared OS per client key) and B23a-c (MSS histograms).

Usage: python code/n1_b20_b23.py   (run from the N1 folder)
Writes figure data to results/derived/ and prints the summaries recorded in N1 §5.19-5.22.
Aggregates only; no addresses are read or written.
"""
import csv
import os
from collections import defaultdict

from n1_tokens import classify   # n1_tokens.py is not released: supply your own classify(asn, as_name) -> class name

R = "results"
OUT = os.path.join(R, "derived")
os.makedirs(OUT, exist_ok=True)
VPNISH = {"hosting", "cloud_platform", "secure_gateway"}
IPV = {"false": "v4", "true": "v6"}


def rows(name):
    return list(csv.DictReader(open(os.path.join(R, name), encoding="utf-8")))


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


# ---------- p0f extended table ----------
P0F = {}
for line in open("data/p0f_mtu_modified.txt", encoding="utf-8"):
    lab, mtus = line.rsplit(":", 1)
    for m in mtus.split():
        P0F.setdefault(int(m), lab.strip())          # first loaded wins (1280 -> IPsec)


def p0f_group(lab):
    if lab is None:
        return "no label"
    if lab.startswith("OpenVPN"):
        return "OpenVPN (all 36)"
    return lab


# ---------- B23a: background histogram ----------
hist = defaultdict(lambda: defaultdict(int))          # (v, class) -> mss -> cap10 tests
hist_all = defaultdict(lambda: defaultdict(int))      # v -> mss -> cap10
hist_unc = defaultdict(lambda: defaultdict(int))      # v -> mss -> uncapped
for r in rows("B23a_mss_hist_2026-12-14.csv"):
    v = IPV[r["v6"]]
    c = classify(r["asn"], r["as_name"])
    m = int(r["mss"])
    n = int(r["tests_cap10"])
    hist[(v, c)][m] += n
    hist_all[v][m] += n
    hist_unc[v][m] += int(r["tests"])

# labelled positives (B23b relay, B23c VPN)
# The sweep uses ALL tests (no per-client limit), like Table tab:positives: a VPN or relay egress
# address carries many users, so the limit would drop real users (referee round 2, claude M8; 2026-12-16).
SWEEP_COL = "tests"
pos = defaultdict(lambda: defaultdict(int))           # (v, group) -> mss -> tests (SWEEP_COL)
for r in rows("B23b_relay_hist_2026-12-14.csv"):
    v = IPV[r["v6"]]
    op = {"13335": "Cloudflare", "36183": "Akamai", "54113": "Fastly"}.get(r["asn"], r["asn"])
    pos[(v, "Private Relay (all)")][int(r["mss"])] += int(r[SWEEP_COL])
    pos[(v, "Private Relay " + op)][int(r["mss"])] += int(r[SWEEP_COL])
for r in rows("B23c_vpn_hist_2026-12-14.csv"):
    v = IPV[r["v6"]]
    prov, kind, level = r["label"].split(":")
    g = {"mullvad_wireguard": "Mullvad WireGuard", "mullvad_bridge": "Mullvad bridge",
         "x4bnet_vpn": "X4BNet VPN ranges"}[prov]
    if prov == "mullvad_wireguard":
        g += " (exact)" if level == "exact" else " (same /24 or /48)"
    pos[(v, g)][int(r["mss"])] += int(r[SWEEP_COL])

# background without the labelled tests (relay + VPN), for the sweep (same column as pos)
bg = {v: dict(hist_unc[v]) for v in ("v4", "v6")}
for (v, g), h in pos.items():
    if g.startswith("Private Relay ") and g != "Private Relay (all)":
        continue
    if g.startswith("Private Relay (all)") or not g.startswith("Private"):
        for m, n in h.items():
            bg[v][m] = bg[v].get(m, 0) - n


def share_below(h, t):
    tot = sum(h.values())
    return pct(sum(n for m, n in h.items() if m < t), tot), tot


print("=== B23a totals (cap10 / uncapped) and share < 1400 ===")
for v in ("v4", "v6"):
    s, tot = share_below(hist_all[v], 1400)
    su, totu = share_below(hist_unc[v], 1400)
    print(f"{v}: cap10 {tot:,} -> {s:.1f}% < 1400 ; uncapped {totu:,} -> {su:.1f}%")

# ---- 96% figure, all ASNs (no >=100 filter) ----
print("\n=== Low-MSS (< 1400) tests by class, all ASNs, cap10 ===")
for v in ("v4", "v6"):
    low = defaultdict(int)
    for (vv, c), h in hist.items():
        if vv == v:
            low[c] += sum(n for m, n in h.items() if m < 1400)
    tl = sum(low.values())
    vpn = sum(low[c] for c in VPNISH)
    print(v, f"low tests {tl:,}; hosting+cloud+gateway {pct(vpn, tl):.1f}% -> access share {100 - pct(vpn, tl):.1f}%",
          {c: f"{pct(n, tl):.1f}" for c, n in sorted(low.items(), key=lambda x: -x[1])})

# ---- Threshold sweep ----
TH = list(range(1200, 1461, 10))
with open(os.path.join(OUT, "sweep.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["v", "threshold", "group", "tests", "pct_below"])
    for v in ("v4", "v6"):
        groups = {"background (unlabelled)": bg[v]}
        groups.update({g: h for (vv, g), h in pos.items() if vv == v})
        for g, h in groups.items():
            for t in TH:
                s, tot = share_below(h, t)
                w.writerow([v, t, g, tot, f"{s:.2f}"])
print("\n=== Sweep (% of tests with MSS < T), all tests (no per-client limit) ===")
KEY = [1300, 1340, 1360, 1380, 1400, 1420, 1440, 1460]
for v in ("v4", "v6"):
    groups = {"background": bg[v]}
    groups.update({g: h for (vv, g), h in sorted(pos.items()) if vv == v})
    print(v, "T:", KEY)
    for g, h in groups.items():
        tot = sum(h.values())
        print(f"  {g:38s} n={tot:>9,} " + " ".join(f"{share_below(h, t)[0]:5.1f}" for t in KEY))

# ---- CDF per class ----
CLS = ["mobile_list", "mobile_name", "other", "router_isp", "apple", "hosting", "cloud_platform", "secure_gateway"]
with open(os.path.join(OUT, "cdf_by_class.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["v", "class", "mss", "cdf"])
    for v in ("v4", "v6"):
        for c in CLS:
            h = hist.get((v, c), {})
            tot = sum(h.values())
            acc = 0
            for m in sorted(h):
                if m < 1200 or m > 1460:
                    acc += h[m]
                    continue
                acc += h[m]
                w.writerow([v, c, m, f"{acc / tot:.4f}"])
print("\n=== Class: tests, % < 1400, median MSS ===")
for v in ("v4", "v6"):
    for c in CLS:
        h = hist.get((v, c), {})
        tot = sum(h.values())
        if not tot:
            continue
        acc, med = 0, None
        for m in sorted(h):
            acc += h[m]
            if med is None and acc >= tot / 2:
                med = m
        print(f"  {v} {c:15s} {tot:>9,} {share_below(h, 1400)[0]:5.1f}%  median {med}")

# ---- exact p0f mapping ----
print("\n=== Extended p0f table, exact per test (cap10, all ASNs) ===")
for v in ("v4", "v6"):
    off = 40 if v == "v4" else 60
    lab = defaultdict(int)
    labc = defaultdict(lambda: defaultdict(int))
    tot = 0
    for (vv, c), h in hist.items():
        if vv != v:
            continue
        for m, n in h.items():
            g = p0f_group(P0F.get(m + off))
            lab[g] += n
            labc[g][c] += n
            tot += n
    for g, n in sorted(lab.items(), key=lambda x: -x[1]):
        isp = sum(k for cc, k in labc[g].items() if cc not in VPNISH)
        print(f"  {v} {g:42s} {pct(n, tot):5.1f}%  ({n:,}; access-network {pct(isp, n):.0f}%)")
    tunnelish = sum(n for g, n in lab.items() if g not in ("no label", "Ethernet or modem", "DSL", "Google", "VLAN", "exotic"))
    print(f"  {v} any tunnel/VPN label (excl. Ethernet, DSL, Google, VLAN, exotic): {pct(tunnelish, tot):.1f}%")

# ---------- B20: small ASes and the per-client cap ----------
print("\n=== B20: small ASes (cap10 < 100) ===")
b20 = rows("B20_small_as_2026-12-14.csv")
for v in ("v4", "v6"):
    rs = [r for r in b20 if IPV[r["v6"]] == v]
    t10 = sum(int(r["tests_cap10"]) for r in rs)
    l10 = sum(int(r["lt1400_cap10"]) for r in rs)
    sm = [r for r in rs if int(r["tests_cap10"]) < 100]
    s10 = sum(int(r["tests_cap10"]) for r in sm)
    sl = sum(int(r["lt1400_cap10"]) for r in sm)
    smv = [r for r in sm if classify(r["asn"], r["as_name"]) in VPNISH]
    print(f"{v}: ASes {len(rs):,}, small {len(sm):,}; small = {pct(s10, t10):.1f}% of tests, "
          f"{pct(sl, l10):.1f}% of low tests; low share in small ASes {pct(sl, s10):.1f}% vs all {pct(l10, t10):.1f}%; "
          f"small hosting/cloud/gw low tests {sum(int(r['lt1400_cap10']) for r in smv):,}")
    # bound: count every small-AS low test as VPN
    low_c = defaultdict(int)
    for r in rs:
        low_c[classify(r["asn"], r["as_name"])] += int(r["lt1400_cap10"])
    vpn_big = sum(int(r["lt1400_cap10"]) for r in rs if int(r["tests_cap10"]) >= 100
                  and classify(r["asn"], r["as_name"]) in VPNISH)
    print(f"   access share, classifier only: {100 - pct(sum(low_c[c] for c in VPNISH), l10):.1f}%; "
          f"if every small-AS low test were VPN: {100 - pct(vpn_big + sl, l10):.1f}%")

print("\n=== B20: per-client cap by class (share < 1400: uncapped / cap10 / cap1; tests kept by cap10) ===")
agg = defaultdict(lambda: [0] * 6)
for r in b20:
    k = (IPV[r["v6"]], classify(r["asn"], r["as_name"]))
    a = agg[k]
    for i, col in enumerate(["tests", "tests_cap10", "tests_cap1", "lt1400_all", "lt1400_cap10", "lt1400_cap1"]):
        a[i] += int(r[col])
for v in ("v4", "v6"):
    tot = [sum(a[i] for (vv, _), a in agg.items() if vv == v) for i in range(6)]
    print(f"  {v} ALL            {pct(tot[3], tot[0]):5.1f} {pct(tot[4], tot[1]):5.1f} {pct(tot[5], tot[2]):5.1f}  kept {pct(tot[1], tot[0]):.1f}%")
    for c in CLS:
        a = agg.get((v, c))
        if a and a[0]:
            print(f"  {v} {c:15s} {pct(a[3], a[0]):5.1f} {pct(a[4], a[1]):5.1f} {pct(a[5], a[2]):5.1f}  kept {pct(a[1], a[0]):.1f}%  (n={a[0]:,})")

# ---------- B21: declared OS per client key ----------
print("\n=== B21: declared OS, tests vs client keys (mismatch = Windows ts on / other ts off) ===")
b21 = rows("B21_declared_os_clients_2026-12-08_14.csv")
tot = {(r["os"], IPV[r["v6"]]): r for r in b21 if r["is_total"] == "1"}
gw = defaultdict(lambda: [0] * 6)
for r in b21:
    if r["is_total"] == "0" and classify(r["asn"], r["as_name"]) == "secure_gateway":
        g = gw[(r["os"], IPV[r["v6"]])]
        for i, col in enumerate(["tests_cap10", "ts_on", "client_keys", "keys_any_ts", "keys_all_ts", "client_days"]):
            g[i] += int(r[col])


def mism(os_, n, ts, keys, anyts, allts):
    if os_ == "windows":
        return n and ts, anyts                      # tests with ts on; keys with any ts on
    return n - ts, keys - allts                     # tests ts off; keys with any ts off


T = [0, 0, 0, 0]
TG = [0, 0, 0, 0]
for (os_, v), r in sorted(tot.items()):
    if os_ == "none":
        continue
    n, ts, k, a, al = (int(r[c]) for c in ["tests_cap10", "ts_on", "client_keys", "keys_any_ts", "keys_all_ts"])
    mt, mk = mism(os_, n, ts, k, a, al)
    g = gw[(os_, v)]
    gmt, gmk = mism(os_, g[0], g[1], g[2], g[3], g[4])
    T = [T[0] + n, T[1] + mt, T[2] + k, T[3] + mk]
    TG = [TG[0] + g[0], TG[1] + gmt, TG[2] + g[2], TG[3] + gmk]
    print(f"  {os_:8s} {v}: tests {n:>8,} mism {pct(mt, n):5.1f}% | keys {k:>7,} mism {pct(mk, k):5.1f}% | "
          f"tests/key p50 {r['tests_per_key_p50']} p90 {r['tests_per_key_p90']} max {r['tests_per_key_max']} | "
          f"excl. gateways: tests {pct(mt - gmt, n - g[0]):4.1f}% keys {pct(mk - gmk, k - g[2]):4.1f}%")
print(f"  ALL: tests {T[0]:,} mism {pct(T[1], T[0]):.1f}% | keys {T[2]:,} mism {pct(T[3], T[2]):.1f}% | "
      f"excl. gateways: tests {pct(T[1] - TG[1], T[0] - TG[0]):.1f}% keys {pct(T[3] - TG[3], T[2] - TG[2]):.1f}% "
      f"(gateway keys {TG[2]:,}, tests {TG[0]:,})")
print("  Top Windows-v4 ASNs by client keys with ts on:")
wr = sorted((r for r in b21 if r["is_total"] == "0" and r["os"] == "windows" and r["v6"] == "false"),
            key=lambda r: -int(r["keys_any_ts"]))[:6]
for r in wr:
    print(f"    AS{r['asn']} {r['as_name'][:28]:28s} [{classify(r['asn'], r['as_name'])}] tests {r['tests_cap10']} "
          f"ts {r['ts_on']} keys {r['client_keys']} keys_any_ts {r['keys_any_ts']} p50 {r['tests_per_key_p50']} max {r['tests_per_key_max']}")
