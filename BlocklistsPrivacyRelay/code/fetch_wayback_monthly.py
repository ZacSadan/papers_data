"""Download one Wayback capture per month (HTTP 200) for each list URL since a start month.

Usage: python -I fetch_wayback_monthly.py <sources.tsv: name<TAB>url> <out_dir> [from_yyyymm] [sleep_s]
Writes <out_dir>/<name>/<yyyymmddhhmmss>.bin (raw bytes, possibly gzip/zip). Resumable.
"""
import os
import sys
import time
import urllib.request

UA = "research-blocklist-measurement/0.1"


def get(url, timeout=180):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def main():
    src, out = sys.argv[1:3]
    frm = sys.argv[3] if len(sys.argv) > 3 else "202101"
    sleep = float(sys.argv[4]) if len(sys.argv) > 4 else 1.5
    for line in open(src, encoding="utf-8"):
        t = line.rstrip("\r\n").split("\t")
        if len(t) < 2 or t[0].startswith("#"):
            continue
        name, url = t[0], t[1]
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        cdx = (f"http://web.archive.org/cdx/search/cdx?url={urllib.request.quote(url, safe='')}&fl=timestamp"
               f"&filter=statuscode:200&collapse=timestamp:6&from={frm}")
        for attempt in range(3):
            try:
                ts = get(cdx).decode().split()
                break
            except Exception as e:  # noqa: BLE001
                print("cdx retry", name, repr(e)[:80], flush=True)
                time.sleep(15)
        else:
            continue
        print(name, len(ts), "months", flush=True)
        for s in ts:
            p = os.path.join(d, s + ".bin")
            if os.path.exists(p):
                continue
            for attempt in range(3):
                try:
                    data = get(f"http://web.archive.org/web/{s}id_/{url}")
                    open(p, "wb").write(data)
                    break
                except Exception as e:  # noqa: BLE001
                    print("retry", name, s, repr(e)[:80], flush=True)
                    time.sleep(15)
            time.sleep(sleep)


if __name__ == "__main__":
    main()
