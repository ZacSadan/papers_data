"""Fetch archived copies of blocklists from the Wayback Machine.

For every (name, url) in the input TSV, downloads:
  - the oldest HTTP-200 snapshot ("oldest")
  - the first HTTP-200 snapshot on/after --relay-era (default 20210901, iCloud Private Relay beta)
and writes <out>/<name>/{oldest,relay_era}.<ts>.txt plus <out>/<name>/meta.json
(snapshot counts by year, first/last timestamp). Resumable: names with meta.json are skipped.

Usage: python -I fetch_wayback.py <sources.tsv> <out_dir> [--relay-era YYYYMMDD] [--sleep 1.5]
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter

UA = "research-blocklist-archive-fetch/0.1"
CDX = "https://web.archive.org/cdx/search/cdx"


def get(url, timeout=120, tries=4, sleep=1.5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(sleep * (2 ** i))
    raise err


def cdx(url, **params):
    q = {"url": url, "output": "json", "filter": "statuscode:200", "fl": "timestamp"}
    q.update(params)
    data = get(CDX + "?" + urllib.parse.urlencode(q))
    rows = json.loads(data or b"[]")
    return [r[0] for r in rows[1:]] if rows else []


def main():
    src, out = sys.argv[1], sys.argv[2]
    relay_era = "20210901"
    sleep = 1.5
    args = sys.argv[3:]
    if "--relay-era" in args:
        relay_era = args[args.index("--relay-era") + 1]
    if "--sleep" in args:
        sleep = float(args[args.index("--sleep") + 1])
    os.makedirs(out, exist_ok=True)
    with open(src, encoding="utf-8") as f:
        items = [l.rstrip("\r\n").split("\t")[:2] for l in f if l.strip() and not l.startswith("#")]
    for name, url in items:
        d = os.path.join(out, name)
        if os.path.exists(os.path.join(d, "meta.json")):
            continue
        os.makedirs(d, exist_ok=True)
        meta = {"name": name, "url": url}
        try:
            ts_all = cdx(url, collapse="timestamp:8")  # one per day
            time.sleep(sleep)
            meta["n_days"] = len(ts_all)
            meta["by_year"] = dict(sorted(Counter(t[:4] for t in ts_all).items()))
            if ts_all:
                meta["first"], meta["last"] = ts_all[0], ts_all[-1]
                picks = {"oldest": ts_all[0]}
                era = [t for t in ts_all if t[:8] >= relay_era]
                if era and era[0] != ts_all[0]:
                    picks["relay_era"] = era[0]
                for label, ts in picks.items():
                    body = get(f"https://web.archive.org/web/{ts}id_/{url}", timeout=300)
                    with open(os.path.join(d, f"{label}.{ts}.txt"), "wb") as g:
                        g.write(body)
                    meta[label] = ts
                    time.sleep(sleep)
        except Exception as e:  # noqa: BLE001
            meta["error"] = repr(e)[:300]
        with open(os.path.join(d, "meta.json"), "w", encoding="utf-8") as g:
            json.dump(meta, g, indent=1)
        print(name, meta.get("n_days"), meta.get("first"), meta.get("relay_era"), meta.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
