"""B22 v2 + B11 v2: robustness of the 2020-2026 trend (referee M5).

(b) day of week: share < 1400 (cap10) on q-3, q, q+3 per quarter; 3-day mean vs the single day q.
(a) fixed panel: ASNs with >= 100 tests on every B11 v2 date; share over time inside the panel,
    raw and reweighted to each ASN's 2026-12-14 cap10 test count (removes AS-mix change).
(c) per class: share < 1400 and share of tests per class (n1_tokens.classify) per date.
Basis everywhere: per-ASN rows with >= 100 tests (the paper's filter), uncapped sites, cap10.
Run from the N1 folder: python code/n1_b22.py   -> results/derived/trend_robust.csv
"""
import csv
import os
import sys
from collections import defaultdict
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(__file__))
from n1_tokens import classify   # n1_tokens.py is not released: supply your own classify(asn, as_name) -> class name

IPV = {"false": "v4", "true": "v6"}


def load(path, totals=False):
    out = []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r.get("is_total", "0") == "1":
            if totals:
                out.append(r)
            continue
        if not totals:
            out.append(r)
    return out


b11 = load("results/B11_v2_capped_physical.csv")
b22 = load("results/B22v2_trend_extra_days.csv")
b22t = load("results/B22v2_trend_extra_days.csv", totals=True)


def low(r):
    return float(r["pct_lt_1400_cap10"] or 0) * int(r["tests_cap10"]) / 100


def share(rows):
    n = sum(int(r["tests_cap10"]) for r in rows)
    return 100 * sum(low(r) for r in rows) / n if n else float("nan"), n


by = defaultdict(list)  # (date, v) -> rows
for r in b11 + b22:
    by[(r["date"], IPV[r["v6"]])].append(r)

quarters = sorted({r["date"] for r in b11 if r["date"] != "2026-12-14"})
out = []

print("=== (b) Day of week: share < 1400 (cap10, ASes >= 100 tests) ===")
print("quarter     wd   v4: q-3   q    q+3  mean | v6: q-3   q    q+3  mean")
dev = {"v4": [], "v6": []}
mean3 = {}
for q in quarters:
    d = date.fromisoformat(q)
    ds = [str(d - timedelta(3)), q, str(d + timedelta(3))]
    line = f"{q} {d.strftime('%a')} "
    for v in ("v4", "v6"):
        s = [share(by[(x, v)])[0] for x in ds]
        m = sum(s) / 3
        mean3[(q, v)] = m
        dev[v].append(s[1] - m)
        line += f"| {s[0]:5.1f} {s[1]:5.1f} {s[2]:5.1f} {m:5.1f} "
        for x, val in zip(("q-3", "q", "q+3", "mean3"), s + [m]):
            out.append({"analysis": "day_of_week", "v": v, "date": q, "series": x, "value": round(val, 2)})
    print(line)
for v in ("v4", "v6"):
    a = [abs(x) for x in dev[v]]
    print(f"  {v}: single day minus 3-day mean: median |dev| {sorted(a)[len(a)//2]:.1f}, max {max(a):.1f} points")
for v in ("v4", "v6"):
    first, last = mean3[(quarters[0], v)], mean3[(quarters[-1], v)]
    print(f"  {v}: 3-day mean {quarters[0]} {first:.1f}% -> {quarters[-1]} {last:.1f}% (x{last/first:.2f})")
# second point, since first rests on a small sample
for v in ("v4", "v6"):
    print(f"  {v}: 3-day mean {quarters[1]} {mean3[(quarters[1], v)]:.1f}%")

print("\n=== B22 v2 total rows (ALL ASNs) vs ASes >= 100, share < 1400 cap10 ===")
for r in b22t[:4] + b22t[-4:]:
    v = IPV[r["v6"]]
    print(f"  {r['date']} {v}: all ASNs {r['pct_lt_1400_cap10']}%  | ASes>=100 {share(by[(r['date'], v)])[0]:.1f}%")

print("\n=== (a) Fixed panel: ASNs with >= 100 tests on all 27 B11 v2 dates ===")
dates = sorted({r["date"] for r in b11})
for v in ("v4", "v6"):
    present = defaultdict(set)
    rows = defaultdict(dict)
    for r in b11:
        if IPV[r["v6"]] != v:
            continue
        present[r["asn"]].add(r["date"])
        rows[r["date"]][r["asn"]] = r
    panel = {a for a, s in present.items() if len(s) == len(dates)}
    w = {a: int(rows["2026-12-14"][a]["tests_cap10"]) for a in panel}
    w0 = {a: int(rows["2020-10-15"][a]["tests_cap10"]) for a in panel}  # 2020-10: first date with a full sample
    print(f"  {v}: panel {len(panel)} ASNs; share of 2026-12-14 tests in panel "
          f"{100*sum(w.values())/share(list(rows['2026-12-14'].values()))[1]:.1f}%, "
          f"of 2020-07-15 tests {100*sum(int(rows['2020-07-15'][a]['tests_cap10']) for a in panel)/share(list(rows['2020-07-15'].values()))[1]:.1f}%")
    print("    date        all   panel  rw2026  rw2020-10")
    for d in dates:
        allv = share(list(rows[d].values()))[0]
        pv = share([rows[d][a] for a in panel])[0]
        rw = sum(w[a] * float(rows[d][a]["pct_lt_1400_cap10"]) for a in panel) / sum(w.values())
        rw0 = sum(w0[a] * float(rows[d][a]["pct_lt_1400_cap10"]) for a in panel) / sum(w0.values())
        print(f"    {d}  {allv:5.1f}  {pv:5.1f}  {rw:5.1f}  {rw0:5.1f}")
        for s, val in (("all", allv), ("panel", pv), ("panel_reweighted_2026", rw), ("panel_reweighted_2020", rw0)):
            out.append({"analysis": "fixed_panel", "v": v, "date": d, "series": s, "value": round(val, 2)})

print("\n=== (a2) Panel vs out-of-panel, 2020-10-15 -> 2026-12-14 (referee round 2, codex 4) ===")
for v in ("v4", "v6"):
    present = defaultdict(set)
    rows = defaultdict(dict)
    for r in b11:
        if IPV[r["v6"]] == v:
            present[r["asn"]].add(r["date"])
            rows[r["date"]][r["asn"]] = r
    panel = {a for a, s in present.items() if len(s) == len(dates)}
    res = {}
    for d in ("2020-10-15", "2026-12-14"):
        allrows = list(rows[d].values())
        ps, pn = share([rows[d][a] for a in panel])
        os_, on = share([r for a, r in rows[d].items() if a not in panel])
        als, an = share(allrows)
        res[d] = (als, ps, pn / an, os_)
        print(f"  {v} {d}: all {als:.1f}% | panel (changing weights) {ps:.1f}% on {100*pn/an:.1f}% of tests | out of panel {os_:.1f}%")
        out.append({"analysis": "panel_vs_out", "v": v, "date": d, "series": "out_of_panel", "value": round(os_, 2)})
        out.append({"analysis": "panel_vs_out", "v": v, "date": d, "series": "panel_weight", "value": round(100 * pn / an, 2)})
    (a0, p0, w0_, o0), (a1, p1, w1_, o1) = res["2020-10-15"], res["2026-12-14"]
    print(f"  {v}: total +{a1-a0:.1f}; of which panel rates at 2020 panel weight +{w0_*(p1-p0):.1f}, "
          f"out-of-panel rates +{(1-w0_)*(o1-o0):.1f}, shift of weight to out-of-panel +{(w1_-w0_)*(p1-o1):.1f}")

print("\n=== (c) Per class: share < 1400 (and share of tests) per date ===")
CL = ["mobile_list", "mobile_name", "other", "hosting", "cloud_platform", "secure_gateway"]
for v in ("v4", "v6"):
    print(f"  {v}: date        " + "  ".join(f"{c[:11]:>17}" for c in CL))
    for d in dates:
        rs = [r for r in b11 if r["date"] == d and IPV[r["v6"]] == v]
        n = sum(int(r["tests_cap10"]) for r in rs)
        cells = []
        for c in CL:
            sub = [r for r in rs if classify(r["asn"], r["as_name"]) == c]
            s, m = share(sub)
            cells.append(f"{s:6.1f}% ({100*m/n:4.1f}%)" if m else f"{'-':>17}")
            if m:
                out.append({"analysis": "class_share_low", "v": v, "date": d, "series": c, "value": round(s, 2)})
                out.append({"analysis": "class_mix", "v": v, "date": d, "series": c, "value": round(100 * m / n, 2)})
        if d in (dates[0], dates[1]) or d.endswith("-07-15") or d == dates[-1]:
            print(f"      {d}  " + "  ".join(cells))

# Within-class vs mix decomposition of the 2020-10 -> 2026-12 change
print("\n=== Change 2020-10-15 -> 2026-12-14: within-class vs class-mix ===")
for v in ("v4", "v6"):
    def cs(d):
        rs = [r for r in b11 if r["date"] == d and IPV[r["v6"]] == v]
        n = sum(int(r["tests_cap10"]) for r in rs)
        res = {}
        for c in set(classify(r["asn"], r["as_name"]) for r in rs):
            sub = [r for r in rs if classify(r["asn"], r["as_name"]) == c]
            s, m = share(sub)
            res[c] = (s, m / n)
        return res
    a, b = cs("2020-10-15"), cs("2026-12-14")
    tot_a = sum(s * w for s, w in a.values())
    tot_b = sum(s * w for s, w in b.values())
    keys = set(a) & set(b)
    within = sum((b[c][0] - a[c][0]) * a[c][1] for c in keys)  # change in rates at old mix
    print(f"  {v}: {tot_a:.1f}% -> {tot_b:.1f}% (+{tot_b-tot_a:.1f}); within-class at 2020 mix +{within:.1f}, rest (mix + interaction) +{tot_b-tot_a-within:.1f}")

os.makedirs("results/derived", exist_ok=True)
with open("results/derived/trend_robust.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["analysis", "v", "date", "series", "value"])
    w.writeheader()
    w.writerows(out)
print("\nwrote results/derived/trend_robust.csv")
