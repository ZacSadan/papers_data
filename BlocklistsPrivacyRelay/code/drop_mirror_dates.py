"""Date the DROP listing of given prefixes from a public git mirror's history (contents are not saved).

Usage: python -I drop_mirror_dates.py <repo_url> <file_in_repo> <cache_dir> <out_md> <prefix> [<prefix> ...]

Clones the mirror bare into <cache_dir> (blobless), walks every commit that touched <file_in_repo>, and records
for each commit date whether each prefix appears in the file. Writes the first and last positive commit, the
last negative commit before the first positive and the first negative after the last positive, per prefix.
"""
import os
import subprocess
import sys


def git(cache, *a):
    return subprocess.run(["git", "--git-dir", cache, *a], capture_output=True, text=True, check=True,
                          encoding="utf-8", errors="replace").stdout


def main():
    url, path, cache_dir, out, *prefixes = sys.argv[1:]
    cache = os.path.join(cache_dir, url.rstrip("/").split("github.com/")[1].replace("/", "__") + ".git")
    if not os.path.isdir(cache):
        subprocess.run(["git", "clone", "--bare", "--filter=blob:none", "-q", url, cache], check=True)
    else:
        git(cache, "fetch", "-q", "origin", "+refs/heads/*:refs/heads/*")
    log = git(cache, "log", "--reverse", "--format=%H %cI", "HEAD", "--", path).split("\n")
    rows = []
    for line in filter(None, log):
        h, d = line.split()
        try:
            txt = git(cache, "show", f"{h}:{path}")
        except subprocess.CalledProcessError:
            continue
        rows.append((d[:10], h[:8], {p: p in txt for p in prefixes}))
    L = [f"# DROP listing dates from the git history of {url} (`{path}`)", "",
         f"Commits touching the file: {len(rows)}; first {rows[0][0]}, last {rows[-1][0]}. Only presence of the "
         "prefixes is recorded; list contents are not stored.", "",
         "| Prefix | Last negative before | First positive | Last positive | First negative after | Positive commits |",
         "|---|---|---|---|---|---|"]
    for p in prefixes:
        pos = [i for i, r in enumerate(rows) if r[2][p]]
        if not pos:
            L.append(f"| {p} | – | never | – | – | 0 |")
            continue
        a, b = pos[0], pos[-1]
        before = rows[a - 1][0] if a > 0 else "(none)"
        after = rows[b + 1][0] if b + 1 < len(rows) else "(still listed)"
        gaps = sum(1 for i in range(a, b + 1) if not rows[i][2][p])
        L.append(f"| {p} | {before} | {rows[a][0]} | {rows[b][0]} | {after} | {len(pos)} (gaps inside: {gaps}) |")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
