"""P3 / D4 step 4: renderer jobs for the D4 snapshots (desktop 1366x768 and mobile 390x844 reflow of the MHTML).
Teaser label = gold label of the linked article (d4_links.jsonl); other article links -> None (counted as 'UNK').
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P3 = ROOT / 'data' / 'p3'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'd4'
lab = {}
for l in open(P3 / f'{TAG}_links.jsonl', encoding='utf-8'):
    r = json.loads(l)
    lab[r['url']] = r['label'] if r.get('tier') == 'gold' else None
n = 0
with open(P3 / f'{TAG}_jobs.jsonl', 'w', encoding='utf-8') as f:
    for l in open(P3 / f'{TAG}_snap.jsonl', encoding='utf-8'):
        s = json.loads(l)
        mh = P3 / TAG / f"{s['pid']}.mhtml"
        if not s.get('ok') or not mh.exists():
            continue
        labels = {u: lab.get(u) for u in s.get('links', [])}
        for vw, vh, mob in [(1366, 768, False), (390, 844, True)]:
            f.write(json.dumps({'id': f"{TAG}_{s['pid']:04d}", 'set': TAG, 'file': str(mh), 'viewport': [vw, vh], 'mobile': mob,
                                'kind': 'd4', 'labels': labels}) + '\n'); n += 1
print(n, 'jobs;', sum(v is not None for v in lab.values()), 'gold-labelled links of', len(lab))
