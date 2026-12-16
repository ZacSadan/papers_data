"""Declared OS vs captured SYN (Paper.tex tab:pcapos), with the splits asked for in referee round 2
(codex 3, codex 5, claude M9): by IP version and direction, one connection per test, unknown option
orders separate from orders of a conflicting family, and the residual TTL-only / order mismatches.

Inputs: data/syn_physical_2026-12-14.csv (code/syn_extract.py), results/B18_os_lookup_2026-12-14.csv.
Usage (from the paper folder): python -I code/n1_pcapos.py  -> results/derived/pcapos.csv
Aggregates only.
"""
import csv
import math
from collections import Counter, defaultdict

syn = {}
for r in csv.DictReader(open("data/syn_physical_2026-12-14.csv", encoding="utf-8")):
    if r["uuid"] and not r["error"]:
        syn.setdefault(r["uuid"], r)

FAMILY = {"mss,nop,ws,nop,nop,sok": "windows",
          "mss,nop,ws,nop,nop,ts,sok,eol": "apple",
          "mss,sok,ts,nop,ws": "linux",
          "mss,nop,nop,sok,nop,ws": "linux"}
EXPECT = {"linux": "linux", "android": "linux", "apple": "apple", "windows": "windows"}


def declared(b):
    """client_os first (as in the BigQuery queries), then an app name that names Android or iOS."""
    os_ = b["client_os"].lower()
    if os_ in ("linux", "windows", "darwin"):
        return {"darwin": "apple"}.get(os_, os_)
    name = b["client_name"].lower()
    if "android" in name:
        return "android"
    if "ios" in name:
        return "apple"
    return ""


def init_ttl(t):
    t = int(t)
    return 64 if t <= 64 else 128 if t <= 128 else 255


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


rows = []
for b in csv.DictReader(open("results/B18_os_lookup_2026-12-14.csv", encoding="utf-8")):
    s = syn.get(b["uuid"])
    d = declared(b)
    if s is None or not d:
        continue
    fam = FAMILY.get(s["opts"])
    exp = EXPECT[d]
    order = "agree" if fam == exp else ("unknown" if fam is None else "conflict")
    ttl_exp = 128 if exp == "windows" else 64
    ttl_ok = init_ttl(s["ttl_or_hlim"]) == ttl_exp
    rows.append(dict(decl=d, v="v6" if s["v6"] == "1" else "v4", dir=b["found_as"], order=order,
                     ttl_ok=ttl_ok, opts=s["opts"], win=s["win"], ttl=init_ttl(s["ttl_or_hlim"])))

out = []


def report(title, sel):
    n = len(sel)
    agree = sum(r["order"] == "agree" for r in sel)
    unk = sum(r["order"] == "unknown" for r in sel)
    conf = sum(r["order"] == "conflict" for r in sel)
    both = sum(r["order"] == "agree" and r["ttl_ok"] for r in sel)
    lo, hi = wilson(agree, n)
    print(f"{title:28s} n={n:4d} agree {agree:4d} ({100 * agree / n if n else 0:5.1f}%, CI {lo:.1f}-{hi:.1f}) "
          f"unknown {unk:3d} conflict {conf:3d} order+TTL {both:4d}")
    out.append([title, n, agree, unk, conf, both, f"{lo:.1f}", f"{hi:.1f}"])


print("== all connections (Table tab:pcapos) ==")
for d in ("linux", "android", "apple", "windows"):
    report(d, [r for r in rows if r["decl"] == d])
report("ALL", rows)
print("== by IP version and direction ==")
for v in ("v4", "v6"):
    for di in ("download", "upload"):
        report(f"{v} {di}", [r for r in rows if r["v"] == v and r["dir"] == di])
print("== one connection per test (downloads only) ==")
for d in ("linux", "android", "apple", "windows"):
    report("dl " + d, [r for r in rows if r["dir"] == "download" and r["decl"] == d])
report("dl ALL", [r for r in rows if r["dir"] == "download"])

print("== order mismatches (unknown or conflicting) ==")
mis = Counter((r["decl"], r["order"], r["opts"], r["win"]) for r in rows if r["order"] != "agree")
for k, n in mis.most_common():
    print("  ", k, n)
print("== TTL-only flags (order agrees, initial TTL does not) ==")
tt = Counter((r["decl"], r["v"], r["ttl"]) for r in rows if r["order"] == "agree" and not r["ttl_ok"])
for k, n in tt.most_common():
    print("  ", k, n)

with open("results/derived/pcapos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["group", "connections", "order_agrees", "order_unknown", "order_conflict", "order_and_ttl", "ci_lo", "ci_hi"])
    w.writerows(out)
