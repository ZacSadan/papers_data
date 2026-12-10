"""P3 / D4x step 1: homepages of indexed news domains that do NOT occur anywhere in D1 (no split, no top-up).

These domains never contributed a training, validation or test page, so their templates cannot leak into the
trained classifiers. Homepage only (multi-topic by nature). robots.txt checked (user agent '*').
Host = the most frequent host of the domain in the Common Crawl index sample.
Output: data/p3/d4x_pages.jsonl {pid, domain, url, kind}
"""
import json, collections
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, requests

ROOT = Path(__file__).resolve().parent.parent
P1, P3 = ROOT / 'data' / 'p1', ROOT / 'data' / 'p3'
UA = 'Mozilla/5.0 (research crawler; academic study of web page classification)'

d1_domains = set(pd.read_parquet(P1 / 'd1.parquet', columns=['domain']).domain)
used = set(d1_domains)
for st in ('probe', 'collect', 'topup'):          # also exclude every domain we fetched pages from in P1
    f = P1 / f'pages_{st}.jsonl'
    if f.exists() and st != 'probe':
        used |= set(pd.read_json(f, lines=True).domain)
s = pd.read_parquet(P1 / 'index_sample_CC-MAIN-2026-47.parquet', columns=['domain', 'url'])
s = s[~s.domain.isin(used)]
hosts = s.assign(host=s.url.map(lambda u: urlparse(u).netloc)).groupby('domain').host.agg(lambda x: x.value_counts().index[0])
print(len(hosts), 'candidate domains not in D1')


def check(item):
    dom, host = item
    u = f'https://{host}/'
    rp = robotparser.RobotFileParser()
    try:
        r = requests.get(f'https://{host}/robots.txt', headers={'User-Agent': UA}, timeout=15)
        rp.parse(r.text.splitlines() if r.status_code == 200 else [])
    except Exception:
        rp.parse([])
    return dom, u, rp.can_fetch('*', u)


with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(check, sorted(hosts.items())))
ok = [(d, u) for d, u, a in res if a]
with open(P3 / 'd4x_pages.jsonl', 'w', encoding='utf-8') as f:
    for i, (d, u) in enumerate(ok):
        f.write(json.dumps({'pid': i, 'domain': d, 'url': u, 'kind': 'home'}) + '\n')
print(len(ok), 'homepages allowed;', len(res) - len(ok), 'disallowed by robots.txt')
