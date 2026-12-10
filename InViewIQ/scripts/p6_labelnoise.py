"""Label ambiguity on page-level test sets (E1: D1-test, D2), without human review.
(1) Agreement of the D1 label families (from d1_stats.json) and the share of D1 pages dropped as conflicting.
(2) Unanimous-disagreement rate: pages on which all independent systems (S1 NB, S2 LR, S3 centroids, S4 fine-tuned; plus S5 Nano
    where available) predict the SAME category and it differs from the gold label - a lower-noise proxy for wrong or ambiguous labels.
(3) The most frequent (gold -> unanimous prediction) pairs.
Usage: python p6_labelnoise.py -> prints, writes data/p6/labelnoise.csv and labelnoise_pairs.csv"""
import json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'
meta = pd.concat([pd.read_json(P6 / f, lines=True)[['iid', 'exp', 'cond', 'label']] for f in ['items_all.jsonl', 'items_d2.jsonl']])
meta = meta[((meta.exp == 'E1') | (meta.exp == 'D2')) & (meta.cond == 'w1500')]
preds = {}
for s in ['s1', 's2', 's3', 's4']:
    for d in ['scores', 'scores_d2']:
        for f in (P6 / d).glob(f'{s}_[0-9]*.jsonl'):
            for l in open(f, encoding='utf-8'):
                r = json.loads(l)
                if r['iid'].startswith(('E1|', 'D2|')):
                    preds.setdefault(s, {})[r['iid']] = r['label']
for f, s in [('llm/s5_v3.jsonl', 's5'), ('llm/s5_v3_d2.jsonl', 's5')]:
    if (P6 / f).exists():
        for l in open(P6 / f, encoding='utf-8'):
            r = json.loads(l)
            if not str(r.get('err') or '').startswith('driver:'): preds.setdefault(s, {})[r['iid']] = r.get('label')
for s in preds: meta[s] = meta.iid.map(preds[s])
print(json.dumps(json.load(open(ROOT / 'data' / 'p1' / 'd1_stats.json'))['funnel'], indent=0)[:400])
rows, pairs = [], []
for exp, g in meta.groupby('exp'):
    for name, cols in [('S1-S4', ['s1', 's2', 's3', 's4']), ('S1-S5', ['s1', 's2', 's3', 's4', 's5'])]:
        h = g.dropna(subset=cols)
        un = h[cols].nunique(axis=1) == 1
        wrong = un & (h[cols[0]] != h.label)
        rows.append(dict(set=exp, systems=name, pages=len(h), unanimous_pct=round(100 * un.mean(), 1),
                         unanimous_wrong_pct=round(100 * wrong.mean(), 1),
                         unanimous_acc=round(float((h[cols[0]] == h.label)[un].mean()), 3)))
        if name == 'S1-S5':
            p = h[wrong].groupby(['label', cols[0]]).size().sort_values(ascending=False).head(8)
            for (a, b), n in p.items(): pairs.append(dict(set=exp, gold=a, unanimous_pred=b, pages=int(n)))
out = pd.DataFrame(rows); print(out.to_string(index=False)); out.to_csv(P6 / 'labelnoise.csv', index=False)
pp = pd.DataFrame(pairs); print(pp.to_string(index=False)); pp.to_csv(P6 / 'labelnoise_pairs.csv', index=False)
