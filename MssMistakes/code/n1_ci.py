"""Wilson 95% confidence intervals for the small cells in Paper.tex (referee C9 / claude minor 13).

Counts k / n come from the result files named per cell (k recovered from the published share where the file
keeps only a rounded percentage; each k reproduces the paper's percentage exactly).
Run from the N1 folder: python -I code/n1_ci.py   -> results/derived/ci_small_cells.csv
"""
import csv
import math
import os

Z = 1.959964


def wilson(k, n, z=Z):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * max(0.0, c - h), 100 * min(1.0, c + h)


CELLS = [
    # (where in the paper, label, k, n, source)
    ("tab:withinas", "tzulo AS11878 v4, Mullvad blocks", 304, 305, "B8v3"),
    ("tab:withinas", "tzulo AS11878 v4, rest", 29, 87, "B8v3"),
    ("tab:withinas", "Host Universal AS136557 v4, Mullvad blocks", 35, 43, "B8v3"),
    ("tab:withinas", "Host Universal AS136557 v4, rest", 91, 288, "B8v3"),
    ("tab:withinas", "Zenlayer AS21859 v4, Mullvad blocks", 31, 31, "B8v3"),
    ("tab:withinas", "Zenlayer AS21859 v4, rest", 547, 1025, "B8v3"),
    ("tab:withinas", "M247 AS9009 v6, Mullvad blocks", 326, 427, "B8v3"),
    ("tab:withinas", "M247 AS9009 v6, rest", 133, 819, "B8v3"),
    ("tab:withinas", "Datacamp AS60068 v6, Mullvad blocks", 112, 112, "B8v3"),
    ("tab:withinas", "Datacamp AS60068 v6, rest", 73, 764, "B8v3"),
    ("tab:pcapos", "Linux, option order agrees", 125, 125, "B18 + pcaps"),
    ("tab:pcapos", "Android, option order agrees", 27, 29, "B18 + pcaps"),
    ("tab:pcapos", "macOS and iOS, option order agrees", 33, 35, "B18 + pcaps"),
    ("tab:pcapos", "Windows, option order agrees", 81, 94, "B18 + pcaps"),
    ("tab:pcapos", "All, option order agrees", 266, 283, "B18 + pcaps"),
    ("tab:pcapos", "All, order and TTL agree", 231, 283, "B18 + pcaps"),
    ("tab:pcapos", "All, order disagrees", 17, 283, "B18 + pcaps"),
    ("text WireGuard", "Mullvad WireGuard v4 (same /24), low", 1432, 1713, "B8v3"),
    ("text WireGuard", "Mullvad WireGuard v6 (same /48), low", 667, 780, "B8v3"),
    ("text bridges", "Mullvad bridge blocks v4, low", 41, 88, "B8v3"),
    ("text bridges", "Mullvad bridge blocks v6, low", 73, 128, "B8v3"),
    ("text bridges", "M247 bridge block v4, low", 6, 53, "B8v3"),
    ("text TEFINCOM", "TEFINCOM v4, low", 2, 3913, "B8v3 / B23c"),
    ("text TEFINCOM", "TEFINCOM captured SYNs with MSS 1460", 17, 17, "pcaps"),
    ("text X4BNet", "LEXELL v4, low", 0, 1103, "B8v3"),
]

rows = []
for where, label, k, n, src in CELLS:
    lo, hi = wilson(k, n)
    rows.append({"where": where, "label": label, "k": k, "n": n, "pct": round(100 * k / n, 2),
                 "ci_lo": round(lo, 2), "ci_hi": round(hi, 2), "source": src})
    print(f"{where:15s} {label:45s} {k:>5}/{n:<5} {100*k/n:6.2f}%  [{lo:6.2f}, {hi:6.2f}]")

os.makedirs("results/derived", exist_ok=True)
with open("results/derived/ci_small_cells.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print("wrote results/derived/ci_small_cells.csv")
