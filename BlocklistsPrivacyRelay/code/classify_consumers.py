"""T7 follow-up: fetch each GitHub file that references a classifier list and classify what it does with it.

Usage: python -I classify_consumers.py <github_consumers_dir> <out_md>
Reads *.tsv (repo<TAB>path) from the T7 search, fetches the file via `gh api`, keeps the lines around the list URL
and tags the action by keywords. Tags are a first pass: the md keeps the snippet so a human can check any row.
"""
import base64
import csv
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter

LIST_RE = re.compile(r"(X4BNet/lists_vpn|lists_vpn/|client9/ipcat|ipcat/master|datacenters\.csv)", re.I)
TAGS = [
    ("block", r"\b(block|deny|denied|drop|reject|ban(ned)?|kick|disallow|forbid|forbidden|403|blacklist|blocklist|firewall|iptables|ipset|nftables|abort)\b"),
    ("challenge", r"\b(captcha|challenge|turnstile|hcaptcha|recaptcha|verify human|rate.?limit)\b"),
    ("score/flag", r"\b(score|risk|flag|is_?vpn|isvpn|is_?proxy|is_?datacenter|is_?hosting|classif|enrich|label|warn(ing)?)\b"),
    ("allow", r"\b(allow ?list|whitelist|bypass|exempt|trusted)\b"),
]
DOCS = (".md", ".rst", ".txt", ".html")


def gh(path):
    r = subprocess.run(["gh", "api", path], capture_output=True)
    if r.returncode:
        return None
    return json.loads(r.stdout.decode("utf-8", errors="replace"))


def main():
    d, out = sys.argv[1:3]
    items = set()
    for f in glob.glob(os.path.join(d, "*.tsv")):
        if os.path.basename(f).startswith("notable") or "firehol" in f or "egress" in f or "icloud" in f:
            continue
        for row in csv.reader(open(f, encoding="utf-8"), delimiter="\t"):
            if len(row) == 2 and row[0] != "X4BNet/lists_vpn" and row[0] != "client9/ipcat":
                items.add((row[0], row[1]))
    rows = []
    for repo, path in sorted(items):
        meta = gh(f"repos/{repo}/contents/{path}")
        if not meta or "content" not in meta:
            continue
        text = base64.b64decode(meta["content"]).decode("utf-8", errors="replace")
        lines = text.splitlines()
        hits = [i for i, l in enumerate(lines) if LIST_RE.search(l)]
        ctx = "\n".join("\n".join(lines[max(0, i - 15):i + 25]) for i in hits[:2]) if hits else ""
        whole = text.lower()
        tags = [t for t, rx in TAGS if re.search(rx, whole, re.I)]
        kind = "docs" if path.lower().endswith(DOCS) else "code"
        primary = next((t for t in ("block", "challenge", "score/flag", "allow") if t in tags), "unclear")
        snippet = re.sub(r"\s+", " ", " ".join(l.strip() for l in ctx.splitlines() if LIST_RE.search(l)))[:160]
        rows.append((repo, path, kind, primary, ",".join(tags), snippet))
        print(f"{repo} {path} {primary}".encode("ascii", "replace").decode(), flush=True)
    stars = {}
    for repo in sorted({r[0] for r in rows}):
        m = gh(f"repos/{repo}")
        stars[repo] = (m or {}).get("stargazers_count", 0)
    code = [r for r in rows if r[2] == "code"]
    c = Counter(r[3] for r in code)
    repos_by = {}
    for r in code:
        repos_by.setdefault(r[3], set()).add(r[0])
    L = ["# Who uses the classifier lists, and how (T7 follow-up)", "",
         f"{len(rows)} files fetched from {len({r[0] for r in rows})} repositories (GitHub code search, 2026-12-13; X4BNet and ipcat). "
         f"{len(code)} are code, {len(rows) - len(code)} are docs or data. Tags come from keywords in the whole file, "
         "and the primary tag is the strongest action found (block > challenge > score/flag > allow). It is a first pass; check rows before citing.", "",
         "| Primary action (code files) | Files | Repositories |", "|---|---|---|"]
    for k in ("block", "challenge", "score/flag", "allow", "unclear"):
        L.append(f"| {k} | {c.get(k, 0)} | {len(repos_by.get(k, ()))} |")
    L += ["", "| Repository | ★ | File | Kind | Primary | Tags | Line with the list |", "|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (-stars.get(r[0], 0), r[0])):
        L.append(f"| {r[0]} | {stars.get(r[0], 0)} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | `{r[5].replace('|', '/')}` |")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print(out)


if __name__ == "__main__":
    main()
