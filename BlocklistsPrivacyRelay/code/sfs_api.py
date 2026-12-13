"""StopForumSpam API: per-address appears / frequency / lastseen for target files (15 addresses per call).

Usage: python -I sfs_api.py <dir with targets_*.txt> [sleep_s]
Writes <dir>/sfs_<set>.tsv (ip, appears, frequency, lastseen, confidence, asn, country). Resumable.
Terms (2026-12-13): non-commercial use, at most 100,000 queries per day.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

UA = "research-blocklist-measurement/0.1"


def query(ips):
    q = "&".join("ip[]=" + urllib.parse.quote(i) for i in ips) + "&json&unix"
    req = urllib.request.Request("https://api.stopforumspam.org/api?" + q, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def main():
    d = sys.argv[1]
    sleep = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    for t in sorted(f for f in os.listdir(d) if f.startswith("targets_")):
        name = t[len("targets_"):-4]
        out = os.path.join(d, f"sfs_{name}.tsv")
        done = set()
        if os.path.exists(out):
            done = {l.split("\t")[0] for l in open(out, encoding="utf-8")}
        ips = [l.strip() for l in open(os.path.join(d, t), encoding="utf-8") if l.strip() and l.strip() not in done]
        with open(out, "a", encoding="utf-8", newline="\n") as g:
            if not done:
                g.write("ip\tappears\tfrequency\tlastseen\tconfidence\tasn\tcountry\n")
            for i in range(0, len(ips), 15):
                batch = ips[i:i + 15]
                for attempt in range(3):
                    try:
                        res = query(batch)
                        break
                    except Exception as e:  # noqa: BLE001
                        print("retry", name, i, repr(e)[:80], flush=True)
                        time.sleep(10)
                else:
                    continue
                for r in res.get("ip", []):
                    g.write(f"{r.get('value')}\t{r.get('appears', '')}\t{r.get('frequency', '')}\t{r.get('lastseen', '')}\t"
                            f"{r.get('confidence', '')}\t{r.get('asn', '')}\t{r.get('country', '')}\n")
                g.flush()
                time.sleep(sleep)
        print("done", name, flush=True)


if __name__ == "__main__":
    main()
