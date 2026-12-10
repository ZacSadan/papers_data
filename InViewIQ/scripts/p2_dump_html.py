"""P2: dump a fixed random sample of D1 test pages as HTML files for browser-side checks (mapping fidelity, E5).

Writes data/p2/html/<i>.html and data/p2/sample.jsonl {i, url, domain, label, file, jsdom_text}.
jsdom_text is the Readability (jsdom) text from data/p1/text.jsonl, i.e. the text the models are trained on
(before the header-line leakage cleaning, which is applied identically in browser and offline).
"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from cc_fetch import record_html_text

N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
P1, OUT = ROOT / 'data' / 'p1', ROOT / 'data' / 'p2'
(OUT / 'html').mkdir(parents=True, exist_ok=True)
d1 = pd.read_parquet(P1 / 'd1.parquet', columns=['url', 'domain', 'label', 'split'])
s = d1[d1.split == 'test'].sample(N, random_state=7)
want = set(s.url)
recs = {}
for st in ('probe', 'collect', 'topup'):
    f = P1 / f'pages_{st}.jsonl'
    if f.exists():
        for l in open(f, encoding='utf-8'):
            p = json.loads(l)
            if p['url'] in want: recs[p['url']] = p
txt = {}
for l in open(P1 / 'text.jsonl', encoding='utf-8'):
    t = json.loads(l)
    if t['url'] in want: txt[t['url']] = t.get('text') or ''
with open(OUT / 'sample.jsonl', 'w', encoding='utf-8') as fo:
    for i, r in enumerate(s.itertuples()):
        p = recs[r.url]
        with open(P1 / 'warc' / f"{p['domain']}.warc.gz", 'rb') as f:
            f.seek(p['local_offset']); raw = f.read(p['warc_length'])
        _, html = record_html_text(raw)
        (OUT / 'html' / f'{i}.html').write_text(html, encoding='utf-8')
        fo.write(json.dumps({'i': i, 'url': r.url, 'domain': r.domain, 'label': r.label, 'file': f'{i}.html',
                             'jsdom_text': txt.get(r.url, '')}, ensure_ascii=False) + '\n')
print(f'wrote {N} pages')
