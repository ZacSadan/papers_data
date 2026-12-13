"""Figures for files_for_journal/99_Paper.tex (public data only).

Usage (from the folder root):
    python -I code/make_figures.py data/public/dnsbl_sample_2026-12-13 results/deep_findings_2026-12-13.md files_for_journal/figures

Writes:
    fig_dnsbl_sets.pdf      abuse-listed share per set on 8 DNSBLs, with Wilson 95% intervals
    fig_x4bnet_timeline.pdf X4BNet VPN / datacenter list coverage of Apple and VPN by Google over time
    fig_data.md             the numbers behind both figures (the paper's numbers must match it)

Prints only the output paths (the Windows console is cp1252).
"""
import csv
import math
import re
import statistics
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Policy labels, not abuse (same rule as code/dnsbl_summary.py)
POLICY = {"dnsbl.spfbl.net": {"127.0.0.4", "127.0.0.5"}}

# Reference categorical palette (validated default, fixed order)
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"

GROUPS = [
    ("Consumer privacy relays", BLUE, "o", {
        "relay_apple_icloud": "iCloud Private Relay",
        "relay_cloudflare_egress_not_apple": "Cloudflare WARP / Zero Trust",
        "vendor_relay_google_vpn": "VPN by Google",
        "vendor_relay_chrome_ip_protection": "Chrome IP Protection",
    }),
    ("Enterprise gateways (SWG / SASE)", AQUA, "s", {
        "vendor_swg_zscaler": "Zscaler",
        "vendor_swg_cisco_umbrella_sig": "Cisco Umbrella SIG",
        "vendor_swg_netskope_shared": "Netskope",
        "vendor_swg_ms_global_secure_access": "Microsoft GSA",
        "vendor_swg_fortisase": "FortiSASE",
    }),
    ("Controls", YELLOW, "D", {
        "vendor_control_starlink": "Starlink (CGNAT)",
        "vendor_tor_exits_bulk": "Tor exits",
    }),
]
VPN_PREFIX = "vendor_vpn_"


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def is_listed(zone, ans):
    if not ans:
        return False
    return any(c not in POLICY.get(zone, set()) for c in ans.split(","))


def dnsbl_counts(d):
    n = defaultdict(int)
    with open(d / "targets.tsv", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t"):
            if len(row) >= 3 and row[2] == "v4":
                n[row[0]] += 1
    hit = defaultdict(set)
    with open(d / "answers.tsv", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t"):
            if len(row) < 4 or ":" in row[1]:
                continue
            if is_listed(row[2], row[3]):
                hit[row[0]].add(row[1])
    return {s: (len(hit[s]), n[s]) for s in n}


def parse_md_table(lines, start):
    rows = []
    i = start
    while i < len(lines) and not lines[i].startswith("|"):
        i += 1
    while i < len(lines) and lines[i].startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if not set("".join(cells)) <= set("-: "):
            rows.append(cells)
        i += 1
    return rows[0], rows[1:], i


def x4bnet_series(md):
    lines = md.read_text(encoding="utf-8").splitlines()
    out = {}
    for name in ("output/vpn/ipv4.txt", "output/datacenter/ipv4.txt"):
        k = next(i for i, ln in enumerate(lines) if name in ln)
        head, rows, _ = parse_md_table(lines, k + 1)
        ia, ig = head.index("Apple"), head.index("Google VPN")
        pts = []
        for r in rows:
            y, m, dd = (int(x) for x in r[0].split("-"))
            pts.append((date(y, m, dd), float(r[ia].rstrip("%")), float(r[ig].rstrip("%"))))
        out[name] = pts
    return out


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(TEXT2)
    ax.tick_params(colors=TEXT2, labelcolor=TEXT, labelsize=8)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def load_weighted(tsv):
    """Address-weighted shares from code/dnsbl_weighted.py: {set: (p, lo, hi, k, n)} in [0, 1]."""
    out = {}
    with open(tsv, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            k, n = int(r["hits"]), int(r["sampled"])
            if r["census"] == "True":
                lo = hi = float(r["weighted"])  # complete enumeration: observed share, no interval
            else:
                lo, hi = float(r["lo"]), float(r["hi"])
            out[r["set"]] = (float(r["weighted"]), lo, hi, k, n)
    return out


def fig_dnsbl(counts, out):
    rows = []  # (group, label, k, n)
    for g, col, mk, sets in GROUPS:
        for key, label in sets.items():
            rows.append((g, col, mk, label, counts[key]))
    vpn = sorted(((v[0], key, v) for key, v in counts.items() if key.startswith(VPN_PREFIX) and v[4]),
                 reverse=True)
    for _, key, v in vpn:
        label = key[len(VPN_PREFIX):].replace("_", " ")
        label = {"pia": "PIA", "ivpn": "IVPN", "ovpn": "OVPN", "vpn unlimited": "VPN Unlimited",
                 "hidemyass": "HideMyAss", "airvpn": "AirVPN", "nordvpn": "NordVPN", "protonvpn": "ProtonVPN",
                 "purevpn": "PureVPN", "expressvpn": "ExpressVPN", "cyberghost": "CyberGhost",
                 "fastestvpn": "FastestVPN", "ipvanish": "IPVanish", "privatevpn": "PrivateVPN",
                 "slickvpn": "SlickVPN", "torguard": "TorGuard", "vpnsecure": "VPNSecure",
                 "vyprvpn": "VyprVPN"}.get(label, label.title())
        rows.append(("Commercial VPN servers", ORANGE, "^", label, v))

    fig, ax = plt.subplots(figsize=(6.3, 7.0))
    ys = list(range(len(rows)))[::-1]
    seen = set()
    for y, (g, col, mk, label, v) in zip(ys, rows):
        p, lo, hi = 100 * v[0], 100 * v[1], 100 * v[2]
        ax.plot([lo, hi], [y, y], color=col, linewidth=2, solid_capstyle="round", zorder=2)
        ax.plot([p], [y], marker=mk, markersize=6, color=col, markeredgecolor="white",
                markeredgewidth=1.2, linestyle="none", zorder=3, label=g if g not in seen else None)
        seen.add(g)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{r[3]}  (n={r[4][4]:,})" for r in rows], fontsize=7.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("IPv4 addresses listed for abuse on any of 8 DNSBLs (%, address-weighted)", fontsize=8.5, color=TEXT)
    style(ax)
    ax.legend(loc="lower right", fontsize=7.5, frameon=False)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return rows, vpn


def fig_x4b(series, out):
    fig, ax = plt.subplots(figsize=(6.3, 2.9))
    end = date(2026, 12, 13)
    spec = [("output/vpn/ipv4.txt", 1, "iCloud Private Relay, VPN list", BLUE, "-"),
            ("output/datacenter/ipv4.txt", 1, "iCloud Private Relay, datacenter list", BLUE, "--"),
            ("output/datacenter/ipv4.txt", 2, "VPN by Google, datacenter list", ORANGE, "--"),
            ("output/vpn/ipv4.txt", 2, "VPN by Google, VPN list", ORANGE, "-")]
    for name, col_i, label, col, ls in spec:
        pts = series[name]
        xs = [p[0] for p in pts] + [end]
        ys = [p[col_i] for p in pts] + [pts[-1][col_i]]
        ax.step(xs, ys, where="post", color=col, linestyle=ls, linewidth=2, label=label)
    ax.axvline(date(2025, 6, 29), color=TEXT2, linewidth=0.8, linestyle=":")
    ax.text(date(2025, 6, 29), 50, "  apple.txt added\n  to VPN inputs\n  (2025-06-29)", fontsize=7, color=TEXT2,
            va="center")
    ax.set_ylim(-3, 103)
    ax.set_ylabel("Share of IPv4 egress\ncovered (%)", fontsize=8.5, color=TEXT)
    style(ax)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def main():
    dns_dir, deep_md, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)
    counts = load_weighted(Path(sys.argv[4]))
    rows, vpn = fig_dnsbl(counts, out_dir / "fig_dnsbl_sets.pdf")
    series = x4bnet_series(deep_md)
    fig_x4b(series, out_dir / "fig_x4bnet_timeline.pdf")

    shares = [100 * v[0] for _, _, v in vpn]
    lines = ["# Numbers behind the figures (generated by code/make_figures.py)", "",
             "## fig_dnsbl_sets.pdf: abuse-listed share on 8 DNSBLs (IPv4, stratified sample, address-weighted)", "",
             "Weighted by the set's addresses per sampled /24; 95% CI: bootstrap over /24 blocks, or Wilson for "
             "sets sampled in full (results/dnsbl_weighted_2026-12-13.tsv).", "",
             "| Group | Set | Listed | Sampled | Share | 95% CI |", "|---|---|---|---|---|---|"]
    for g, _, _, label, v in rows:
        lines.append(f"| {g} | {label} | {v[3]} | {v[4]} | {100*v[0]:.1f}% | {100*v[1]:.1f}-{100*v[2]:.1f}% |")
    lines += ["", f"Commercial VPN sets: {len(vpn)}; median share {statistics.median(shares):.1f}%; "
              f"range {min(shares):.1f}-{max(shares):.1f}%", "",
              "## fig_x4bnet_timeline.pdf: change points (first commit of each month)", ""]
    for name, pts in series.items():
        lines.append(f"- {name}: " + "; ".join(f"{d} Apple {a:.1f}% GoogleVPN {g:.1f}%" for d, a, g in pts))
    (out_dir / "fig_data.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for f in ("fig_dnsbl_sets.pdf", "fig_x4bnet_timeline.pdf", "fig_data.md"):
        print(out_dir / f)


if __name__ == "__main__":
    main()
