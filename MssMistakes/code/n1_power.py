"""Discriminative power of the MSS threshold (referee round 2: claude M3, M4; codex 2).

1. From results/derived/sweep.csv (all tests, no per-client limit; n1_b20_b23.py): for every threshold T,
   the flagged share of the Mullvad WireGuard cohort (TPR proxy) and of unlabelled tests (FPR proxy),
   the likelihood ratio TPR/FPR, flagged counts, and the implied precision at VPN prevalences 1% and 10%.
2. Conditional on the hosting networks that carry the cohort: the same quantities with the "unlabelled"
   group replaced by the other tests of the ASes that hold Mullvad blocks (B23a minus B23b/B23c per AS).
3. Leave-one-AS-out shares of the cohort below 1400.

Usage (from the paper folder): python -I code/n1_power.py  -> results/derived/power.csv
Aggregates only.
"""
import csv
from collections import defaultdict

IPV = {"false": "v4", "true": "v6"}
BG, MV = "background (unlabelled)", "Mullvad WireGuard (same /24 or /48)"
out = []


def prec(p, tpr, fpr):
    return 100 * p * tpr / (p * tpr + (1 - p) * fpr) if (p * tpr + (1 - p) * fpr) else float("nan")


S = defaultdict(dict)
for r in csv.DictReader(open("results/derived/sweep.csv", encoding="utf-8")):
    S[(r["v"], r["group"])][int(r["threshold"])] = (int(r["tests"]), float(r["pct_below"]) / 100)

print("== 1. All unlabelled tests as negatives ==")
for v in ("v4", "v6"):
    for t in sorted(S[(v, BG)]):
        (nb, fpr), (nm, tpr) = S[(v, BG)][t], S[(v, MV)][t]
        lr = tpr / fpr if fpr else float("inf")
        row = ["all", v, t, round(100 * tpr, 1), round(100 * fpr, 2), round(lr, 1), round(nm * tpr), round(nb * fpr),
               round(prec(0.01, tpr, fpr), 1), round(prec(0.10, tpr, fpr), 1)]
        out.append(row)
        if t in (1230, 1240, 1340, 1350, 1360, 1400):
            print(f"  {v} T={t}: cohort {row[3]}% unlabelled {row[4]}% LR {row[5]} flagged {row[6]} vs {row[7]} "
                  f"precision@1% {row[8]}% @10% {row[9]}%")

print("== 2. Other tests of the ASes that hold Mullvad blocks as negatives ==")
A = defaultdict(lambda: defaultdict(int))
LAB = defaultdict(lambda: defaultdict(int))
MUL = defaultdict(lambda: defaultdict(int))
MULAS = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
for r in csv.DictReader(open("results/B23a_mss_hist_2026-12-14.csv", encoding="utf-8")):
    A[(IPV[r["v6"]], r["asn"])][int(r["mss"])] += int(r["tests"])
for f in ("B23b_relay_hist_2026-12-14.csv", "B23c_vpn_hist_2026-12-14.csv"):
    for r in csv.DictReader(open("results/" + f, encoding="utf-8")):
        v, m, n = IPV[r["v6"]], int(r["mss"]), int(r["tests"])
        LAB[(v, r["asn"])][m] += n
        if r.get("label", "").startswith("mullvad_wireguard") and "exact" not in r["label"]:
            MUL[v][m] += n
            MULAS[v][r["asn"]][m] += n


def below(h, t):
    tot = sum(h.values())
    return sum(n for m, n in h.items() if m < t) / tot if tot else float("nan"), tot


for v in ("v4", "v6"):
    rest = defaultdict(int)
    for a in MULAS[v]:
        for m, n in A[(v, a)].items():
            rest[m] += n - LAB[(v, a)].get(m, 0)
    print(f"  {v}: {len(MULAS[v])} ASes, other tests {sum(rest.values()):,}, cohort {sum(MUL[v].values()):,}")
    for t in range(1200, 1461, 10):
        fpr, nb = below(rest, t)
        tpr, nm = below(MUL[v], t)
        lr = tpr / fpr if fpr else float("inf")
        row = ["within_mullvad_ases", v, t, round(100 * tpr, 1), round(100 * fpr, 2), round(lr, 1),
               round(nm * tpr), round(nb * fpr), round(prec(0.01, tpr, fpr), 1), round(prec(0.10, tpr, fpr), 1)]
        out.append(row)
        if t in (1230, 1340, 1360, 1400):
            print(f"    T={t}: cohort {row[3]}% rest of ASes {row[4]}% LR {row[5]}")

print("== 3. Leave one AS out (cohort share below 1400) ==")
for v in ("v4", "v6"):
    allm = below(MUL[v], 1400)[0]
    for a, h in sorted(MULAS[v].items(), key=lambda x: -sum(x[1].values()))[:3]:
        rest = defaultdict(int)
        for aa, hh in MULAS[v].items():
            if aa != a:
                for m, n in hh.items():
                    rest[m] += n
        s, n = below(rest, 1400)
        print(f"  {v}: all {100 * allm:.1f}%; without AS{a} ({sum(h.values())} tests) {100 * s:.1f}% (n={n})")
        out.append(["leave_one_as_out", v, f"AS{a}", round(100 * s, 1), "", "", n, "", "", ""])

with open("results/derived/power.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["negatives", "v", "threshold", "cohort_pct", "negatives_pct", "lr", "cohort_flagged",
                "negatives_flagged", "precision_at_1pct", "precision_at_10pct"])
    w.writerows(out)
