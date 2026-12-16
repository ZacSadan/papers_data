"""C8 (referee codex 3): does BigQuery's timestamp bit equal the timestamp option offered in the SYN?

Joins the SYNs parsed from the packet captures (data/syn_physical_2026-12-14.csv, code/syn_extract.py)
to B18 (results/B18_os_lookup_2026-12-14.csv: declared OS and TCPInfo.Options per test UUID).
- SYN offer: ts_present in the captured SYN.
- BigQuery bit: tcp_opts & 1 (TCPI_OPT_TIMESTAMPS, i.e. negotiated).
Then, for the tests that declare an OS, it compares the timestamp check used at scale (Table tab:ts)
with the option-order check (Table tab:pcapos).

Usage (from the paper folder): python -I code/n1_c8.py  -> results/derived/c8_syn_ts.csv
Aggregates only.
"""
import csv
from collections import Counter

syn = {}
for r in csv.DictReader(open("data/syn_physical_2026-12-14.csv", encoding="utf-8")):
    if r["error"] or not r["uuid"]:
        continue
    syn.setdefault(r["uuid"], r)          # first SYN per test

rows = []
for b in csv.DictReader(open("results/B18_os_lookup_2026-12-14.csv", encoding="utf-8")):
    s = syn.get(b["uuid"])
    if s is None or b["tcp_opts"] == "":
        continue
    rows.append((b, s))


def declared(b):
    os_, name = b["client_os"].lower(), b["client_name"].lower()
    if "android" in name:
        return "android"
    if "ios" in name and "android" not in name:
        return "apple"
    return {"linux": "linux", "windows": "windows", "darwin": "apple"}.get(os_, "")


FAMILY = {"mss,nop,ws,nop,nop,sok": "windows",
          "mss,nop,ws,nop,nop,ts,sok,eol": "apple",
          "mss,sok,ts,nop,ws": "linux",
          "mss,nop,nop,sok,nop,ws": "linux"}
MATCH = {"linux": {"linux"}, "android": {"linux"}, "apple": {"apple"}, "windows": {"windows"}}

out = []
tab = Counter()
for b, s in rows:
    tab[(b["found_as"], b["v6"], int(s["ts_present"] or 0), int(b["tcp_opts"]) & 1)] += 1
for (fa, v6, syn_ts, bq_ts), n in sorted(tab.items()):
    out.append(("syn_vs_bq", f"{fa}|v6={v6}|syn_ts={syn_ts}|bq_ts={bq_ts}", n))
agree = sum(n for (fa, v6, a, c), n in tab.items() if a == c)
out.append(("syn_vs_bq", "total", len(rows)))
out.append(("syn_vs_bq", "equal", agree))
print(f"SYN timestamp offer vs BigQuery bit: {agree} of {len(rows)} equal")
for k, n in sorted(tab.items()):
    print("  ", k, n)

# Declared-OS tests: option-order check vs timestamp check
cmp_ = Counter()
for b, s in rows:
    d = declared(b)
    if not d:
        continue
    fam = FAMILY.get(s["opts"], "other")
    order_mis = fam not in MATCH[d]
    bq_ts = int(b["tcp_opts"]) & 1
    ts_mis = (bq_ts == 1) if d == "windows" else (bq_ts == 0)
    cmp_[(d, order_mis, ts_mis)] += 1
    cmp_[("all", order_mis, ts_mis)] += 1
print("\nDeclared OS: (os, option-order mismatch, timestamp mismatch) -> tests")
for k in sorted(cmp_, key=lambda k: (k[0], k[1], k[2])):
    print("  ", k, cmp_[k])
    out.append(("order_vs_ts", f"{k[0]}|order_mis={int(k[1])}|ts_mis={int(k[2])}", cmp_[k]))

with open("results/derived/c8_syn_ts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["analysis", "key", "tests"])
    w.writerows(out)
