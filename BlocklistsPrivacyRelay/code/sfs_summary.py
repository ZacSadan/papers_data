"""Summarise StopForumSpam API answers (T4). Usage: python -I sfs_summary.py <sfs_api_dir> <out_md> [as_of YYYY-MM-DD]"""
import csv
import datetime as dt
import glob
import os
import sys
from collections import Counter

NAMES = {"relay_apple_icloud": "Apple", "relay_cloudflare_egress_not_apple": "WARP (CF not Apple)",
         "vendor_relay_google_vpn": "Google VPN", "vendor_control_starlink": "Starlink (sample 600)",
         "vendor_tor_exits_bulk": "Tor (sample 200)"}


def q(a, p):
    return a[min(len(a) - 1, int(p * len(a)))] if a else 0


def main():
    d, out = sys.argv[1:3]
    asof = dt.datetime.fromisoformat(sys.argv[3] if len(sys.argv) > 3 else "2026-12-13").replace(tzinfo=dt.timezone.utc)
    now = asof.timestamp()
    L = ["# StopForumSpam per-address history (T4)", "",
         f"API `api.stopforumspam.org` (15 addresses per call), queried {asof.date()}. Targets = every address of the set on "
         "StopForumSpam's 365-day list (samples for Starlink and Tor). `frequency` = number of reports; `lastseen` = last report.", "",
         "| Set | Looked up | Found | Reports per address p50 / p90 / max | Days since last report p50 / p90 | Last report within 30 days | Reported 5+ times | Confidence p50 |",
         "|---|---|---|---|---|---|---|---|"]
    months = {}
    for f in sorted(glob.glob(os.path.join(d, "sfs_*.tsv"))):
        name = os.path.basename(f)[4:-4]
        rows = list(csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"))
        found = [r for r in rows if r["appears"] == "1"]
        fr = sorted(int(r["frequency"] or 0) for r in found)
        ls = sorted((now - int(r["lastseen"])) / 86400 for r in found if r["lastseen"].isdigit())
        cf = sorted(float(r["confidence"] or 0) for r in found)
        L.append(f"| {NAMES.get(name, name)} | {len(rows):,} | {len(found):,} | {q(fr, .5)} / {q(fr, .9)} / {max(fr) if fr else 0} | "
                 f"{q(ls, .5):.0f} / {q(ls, .9):.0f} | {sum(1 for x in ls if x <= 30):,} | {sum(1 for x in fr if x >= 5):,} | {q(cf, .5):.1f} |")
        months[name] = Counter(dt.datetime.fromtimestamp(int(r["lastseen"]), dt.timezone.utc).strftime("%Y-%m")
                               for r in found if r["lastseen"].isdigit())
    allm = sorted(set().union(*[set(c) for c in months.values()]))
    L += ["", "## Month of the last report (count of addresses)", "",
          "| Month | " + " | ".join(NAMES.get(n, n) for n in months) + " |", "|---|" + "---|" * len(months)]
    for m in allm:
        L.append(f"| {m} | " + " | ".join(str(months[n].get(m, 0)) for n in months) + " |")
    with open(out, "w", encoding="utf-8", newline="\n") as g:
        g.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
