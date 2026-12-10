"""P3 / D4 step 3: label the articles that D4 pages link to, with the same rule as D1 (iab_map.label_page).

Fetches each linked article once (live, polite: robots.txt respected, 1 request/s per host, hosts in parallel),
extracts the editorial signals (cc_fetch.extract_signals) and labels it. Only 'gold' labels (>= 2 agreeing signal
families) are used as teaser labels; everything else becomes 'UNK' (it still counts as main-content area).
In: data/p3/d4_snap.jsonl   Out: data/p3/d4_links.jsonl {url, status, tier, label}
"""
import json, sys, time, threading, collections
from pathlib import Path
from urllib.parse import urlparse
from urllib import robotparser
from concurrent.futures import ThreadPoolExecutor
import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from cc_fetch import extract_signals
from iab_map import label_page

P3 = ROOT / 'data' / 'p3'
UA = 'Mozilla/5.0 (research crawler; academic study of web page classification)'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'd4'        # 'd4' or 'd4x'
MAX_PER_PAGE = int(sys.argv[2]) if len(sys.argv) > 2 else 80
THREADS = int(sys.argv[3]) if len(sys.argv) > 3 else 12


def main():
    snaps = [json.loads(l) for l in open(P3 / f'{TAG}_snap.jsonl', encoding='utf-8')]
    urls = []
    for s in snaps:
        if s.get('ok'):
            urls += s.get('links', [])[:MAX_PER_PAGE]
    urls = list(dict.fromkeys(urls))
    outp = P3 / f'{TAG}_links.jsonl'
    done = {json.loads(l)['url'] for l in open(outp, encoding='utf-8')} if outp.exists() else set()
    by_host = collections.defaultdict(list)
    for u in urls:
        if u not in done:
            by_host[urlparse(u).netloc].append(u)
    print(f'{len(urls)} links, {sum(map(len, by_host.values()))} to fetch, {len(by_host)} hosts', flush=True)
    lock = threading.Lock(); fo = open(outp, 'a', encoding='utf-8'); cnt = collections.Counter()

    def host_job(host, us):
        rp = robotparser.RobotFileParser()
        try:
            r = requests.get(f'https://{host}/robots.txt', headers={'User-Agent': UA}, timeout=15)
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except Exception:
            rp.parse([])
        sess = requests.Session(); sess.headers['User-Agent'] = UA
        for u in us:
            rec = {'url': u, 'status': None, 'tier': None, 'label': None}
            if not rp.can_fetch('*', u):
                rec['status'] = 'robots'
            else:
                t0 = time.time()
                try:
                    r = sess.get(u, timeout=20)
                    rec['status'] = r.status_code
                    if r.status_code == 200 and 'html' in r.headers.get('content-type', ''):
                        sig = extract_signals(u, r.content)
                        lab, tier, fam = label_page({'url': u, **sig})
                        rec.update(tier=tier, label=lab, fam=fam)
                except Exception as e:
                    rec['status'] = 'error'
                time.sleep(max(0, 1.0 - (time.time() - t0)))
            with lock:
                fo.write(json.dumps(rec) + '\n'); fo.flush(); cnt[rec['tier'] or str(rec['status'])] += 1

    with ThreadPoolExecutor(THREADS) as ex:
        list(ex.map(lambda kv: host_job(*kv), by_host.items()))
    print(dict(cnt))


if __name__ == '__main__':
    main()
