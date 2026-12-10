"""P3 / D4 step 1: choose real multi-topic pages (homepage + section fronts) of the D1 test-split domains.

For each of the 45 test domains: the homepage, plus the fronts of the (up to) 6 most frequent URL sections
among that domain's D1 test pages (sections seen >= 3 times), at https://<host>/<section>/.
robots.txt is checked for every page (user agent '*'); disallowed pages are skipped and counted.
Output: data/p3/d4_pages.jsonl {pid, domain, url, kind}
"""
import json, collections
from pathlib import Path
from urllib.parse import urlparse
from urllib import robotparser
import pandas as pd, requests
import sys
sys.path.insert(0, str(Path(__file__).parent))
from cc_fetch import url_section

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'p3'; OUT.mkdir(parents=True, exist_ok=True)
UA = 'Mozilla/5.0 (research crawler; academic study of web page classification)'

d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet', columns=['url', 'domain', 'split'])
t = d1[d1.split == 'test'].copy()
t['host'] = t.url.map(lambda u: urlparse(u).netloc)
t['sec'] = t.url.map(url_section)
pages, skipped = [], collections.Counter()
for dom, g in t.groupby('domain'):
    host = g.host.value_counts().index[0]
    rp = robotparser.RobotFileParser()
    try:
        r = requests.get(f'https://{host}/robots.txt', headers={'User-Agent': UA}, timeout=15)
        rp.parse(r.text.splitlines() if r.status_code == 200 else [])
    except Exception:
        rp.parse([])
    secs = [s for s, n in g.sec.value_counts().items() if n >= 3][:6]
    cands = [(f'https://{host}/', 'home')] + [(f'https://{host}/{s}/', 'section') for s in secs]
    for u, kind in cands:
        if not rp.can_fetch('*', u):
            skipped['robots'] += 1; continue
        pages.append({'domain': dom, 'url': u, 'kind': kind})
with open(OUT / 'd4_pages.jsonl', 'w', encoding='utf-8') as f:
    for i, p in enumerate(pages):
        f.write(json.dumps({'pid': i, **p}) + '\n')
print(len(pages), 'pages;', collections.Counter(p['kind'] for p in pages), 'skipped', dict(skipped))
