"""Extract historical versions of a file from a public git repo (partial clone, blobs on demand).

Usage: python -I fetch_git_history.py <repo_url> <path_in_repo> <out_dir> <cache_dir> [all|endpoints] [--relay-era YYYY-MM-DD]
  endpoints: oldest version, first version on/after relay era, newest version
  all:       every version (one file per commit, named <date>_<sha8>)
Writes <out_dir>/versions.tsv (date, sha, file).
"""
import os
import subprocess
import sys


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def main():
    repo, path, out, cache = sys.argv[1:5]
    mode = sys.argv[5] if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else "endpoints"
    era = "2021-09-01"
    if "--relay-era" in sys.argv:
        era = sys.argv[sys.argv.index("--relay-era") + 1]
    name = repo.rstrip("/").split("github.com/")[-1].replace("/", "__").removesuffix(".git")
    bare = os.path.join(cache, name + ".git")
    if not os.path.exists(bare):
        git("clone", "-q", "--bare", "--filter=blob:none", repo, bare)
    log = git("log", "--reverse", "--format=%H %cs", "--", path, cwd=bare).decode().split("\n")
    commits = [l.split() for l in log if l.strip()]
    if not commits:
        print("no commits for", path)
        return
    if mode == "all":
        picks = commits
    else:
        picks = [commits[0]]
        later = [c for c in commits if c[1] >= era]
        if later and later[0] != commits[0]:
            picks.append(later[0])
        if commits[-1] not in picks:
            picks.append(commits[-1])
    os.makedirs(out, exist_ok=True)
    ext = os.path.splitext(path)[1] or ".txt"
    with open(os.path.join(out, "versions.tsv"), "w", encoding="utf-8", newline="\n") as idx:
        idx.write(f"# {repo} {path} commits_touching_path={len(commits)} first={commits[0][1]} last={commits[-1][1]}\n")
        for sha, date in picks:
            fn = f"{date}_{sha[:8]}{ext}"
            dst = os.path.join(out, fn)
            if not os.path.exists(dst):
                try:
                    blob = git("show", f"{sha}:{path}", cwd=bare)
                except subprocess.CalledProcessError:
                    continue  # file deleted in this commit
                with open(dst, "wb") as g:
                    g.write(blob)
            idx.write(f"{date}\t{sha}\t{fn}\n")
    print(name, path, "commits:", len(commits), commits[0][1], "->", commits[-1][1], "saved:", len(picks))


if __name__ == "__main__":
    main()
