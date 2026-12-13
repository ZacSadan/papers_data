"""Per relay set: share of addresses on the UNION of each list family, plus the top abuse lists.

Usage: python -I summarize_cross.py <public_dir> <relay_sets_dir> <cross_tsv> <out_md>
Families: abuse (abuse/attacks/spam/malware/reputation), anonymizer, classifier_vpn, classifier_hosting.
Aggregates that mostly add bogons/DROP (firehol_level1, et_block, iblocklist_spamhaus_drop, unroutable) are kept out of
the abuse union so a single reserved-space list does not dominate; they are reported in the long TSV.
"""
import csv
import glob
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_lists as cl  # noqa: E402
import ipsets  # noqa: E402

FAMILY = {"abuse": "abuse", "attacks": "abuse", "spam": "abuse", "malware": "abuse", "reputation": "abuse",
          "anonymizers": "anonymizer", "classifier_vpn": "classifier_vpn", "classifier_hosting": "classifier_hosting"}
EXCLUDE = ("firehol__firehol_level1", "firehol__et_block", "firehol__iblocklist_spamhaus_drop", "direct__emerging_block",
           "git__ipcat")  # git ipcat duplicates direct ipcat


def main():
    pub, rel_dir, cross, out_md = sys.argv[1:5]
    fam_iv = defaultdict(list)
    for name, kind, cat, path in [*cl.firehol_lists(pub), *cl.direct_lists(pub)]:
        f = FAMILY.get(cat)
        if not f or name.startswith(EXCLUDE):
            continue
        ranges = any(k in name or k in os.path.basename(path) for k in cl.RANGE_FILES)
        iv, _, _, _ = ipsets.parse_text(ipsets.read_bytes(path), ranges=ranges)
        fam_iv[f].extend(iv)
    fam_cov = {f: cl.coverage_fn(ipsets.merge(iv)) for f, iv in fam_iv.items()}
    rows = list(csv.DictReader(open(cross, encoding="utf-8"), delimiter="\t"))
    top = defaultdict(list)
    for r in rows:
        if FAMILY.get(r["category"]) == "abuse" and int(r["listed_v4"]) > 0 and not r["list"].startswith(EXCLUDE):
            top[r["relay_set"]].append((float(r["share_v4"]), r["list"], int(r["listed_v4"]), int(r["listed_v4_wide"])))
    fams = ["abuse", "anonymizer", "classifier_vpn", "classifier_hosting"]
    lines = ["| Relay set | IPv4 addresses | " + " | ".join(f"{f} union" for f in fams) + " | Top abuse lists (share) |",
             "|---|---|" + "---|" * len(fams) + "---|"]
    tsv = [["relay_set", "relay_v4"] + [f"{f}_listed" for f in fams] + [f"{f}_share" for f in fams]]
    for p in sorted(glob.glob(os.path.join(rel_dir, "*.txt"))):
        name = os.path.basename(p)[:-4]
        if name == "vendor__sources":
            continue
        iv4, _ = ipsets.load_cidr_file(p)
        arr = np.array(iv4, dtype=np.int64).reshape(-1, 2)
        n = ipsets.size(iv4)
        if not n:
            continue
        hits = [cl.overlap_v4(fam_cov[f], arr) if f in fam_cov else 0 for f in fams]
        t = sorted(top[name], reverse=True)[:4]
        tops = "; ".join(f"{l.split('__', 1)[1]} {s:.2%}" for s, l, _, _ in t)
        lines.append(f"| {name} | {n:,} | " + " | ".join(f"{h / n:.2%}" for h in hits) + f" | {tops} |")
        tsv.append([name, str(n)] + [str(h) for h in hits] + [f"{h / n:.6f}" for h in hits])
    with open(out_md, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    with open(out_md.rsplit(".", 1)[0] + ".tsv", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join("\t".join(r) for r in tsv) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
