"""B25 (cloud-site cap from the server side) and B26 (October 2025 dip by site). Referee round 2, claude M10 / M6.

Usage (from the paper folder): python -I code/n1_b25_b26.py
Aggregates only.
"""
import csv
import json
from collections import defaultdict

print("== B25: AdvMSS and PMTU by site type, 2026-12-14 ==")
for r in csv.DictReader(open("results/B25_advmss_cap_2026-12-14.csv", encoding="utf-8")):
    adv = [(x["value"], int(x["count"])) for x in json.loads(r["top_advmss"])["top_advmss"]]
    pm = [(x["value"], int(x["count"])) for x in json.loads(r["top_pmtu"])["top_pmtu"]]
    n = int(r["tests"])
    print(f"  cloud={r['cloud_site']} v6={r['v6']} tests {n:,} sites {r['sites']} max AdvMSS {r['max_advmss']} "
          f"top AdvMSS {adv[:2]} top PMTU {pm[0][0]} ({100 * pm[0][1] / n:.1f}%)")

print("== B26: share below 1400 (cap10, uncapped sites, all ASes) and the Indian sites ==")
INDIA = ("del", "bom", "maa")          # Delhi, Mumbai, Chennai site codes
D = defaultdict(dict)
for r in csv.DictReader(open("results/B26_oct2025_sites.csv", encoding="utf-8")):
    D[(r["date"], r["v6"])][r["site"]] = (int(r["tests_cap10"]), int(r["lt1400_cap10"]))
for v in ("false", "true"):
    for d in ("2025-07-15", "2025-10-15", "2026-01-15"):
        s = D[(d, v)]
        n = sum(a for a, b in s.values())
        low = sum(b for a, b in s.values())
        ni = sum(a for k, (a, b) in s.items() if k.startswith(INDIA))
        rn = n - ni
        rl = low - sum(b for k, (a, b) in s.items() if k.startswith(INDIA))
        print(f"  v6={v} {d}: sites {len(s)}, low {100 * low / n:.1f}%; Indian sites {100 * ni / n:.1f}% of tests; "
              f"other sites low {100 * rl / rn:.1f}%")
