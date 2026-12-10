"""E1: pairwise exact McNemar tests of page-level accuracy between systems on D1-test and D2 (first 1,500 words), Holm-corrected
within each test set. Also the cluster-bootstrap CI of the accuracy difference (domains for D1-test, pages for D2).
Usage: python p6_mcnemar.py -> prints, writes data/p6/mcnemar_e1.csv"""
import json, itertools
from pathlib import Path
from urllib.parse import urlparse
import numpy as np, pandas as pd
from scipy.stats import binomtest
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'
meta = pd.concat([pd.read_json(P6 / f, lines=True)[['iid', 'exp', 'cond', 'gid', 'label']] for f in ['items_all.jsonl', 'items_d2.jsonl']])
meta = meta[meta.exp.isin(['E1', 'D2']) & (meta.cond == 'w1500')].set_index('iid')
pred = {}
for s in ['s1', 's2', 's3', 's4']:
    for d in ['scores', 'scores_d2']:
        for f in (P6 / d).glob(f'{s}_[0-9]*.jsonl'):
            for l in open(f, encoding='utf-8'):
                r = json.loads(l)
                if r['iid'] in meta.index: pred.setdefault(s, {})[r['iid']] = r['label']
for f in ['llm/s5_v3.jsonl', 'llm/s5_v3_d2.jsonl', 'llm/s6_v2.jsonl']:
    if not (P6 / f).exists(): continue
    for l in open(P6 / f, encoding='utf-8'):
        r = json.loads(l)
        if r['iid'] in meta.index and not str(r.get('err') or '').startswith('driver:'): pred.setdefault(r['sys'], {})[r['iid']] = r.get('label')
for s in pred: meta[s] = pd.Series(pred[s])
dom = lambda u: '.'.join(urlparse(u).netloc.lower().replace('www.', '').split('.')[-2:])
rows = []
rng = np.random.default_rng(0)
for exp, g in meta.groupby('exp'):
    systems = [s for s in ['s1', 's2', 's3', 's4', 's5', 's6'] if s in g and g[s].notna().mean() > 0.95]
    cl = g.gid.map(dom).values if exp == 'E1' else g.gid.values
    for a, b in itertools.combinations(systems, 2):
        h = g.dropna(subset=[a, b]); ca = (h[a] == h.label).values; cb = (h[b] == h.label).values
        n10, n01 = int((ca & ~cb).sum()), int((~ca & cb).sum())
        pv = binomtest(n10, n10 + n01).pvalue if n10 + n01 else 1.0
        c = cl[g.index.get_indexer(h.index)]; uc = np.unique(c); idx = {u: np.where(c == u)[0] for u in uc}; dif = ca.astype(float) - cb
        bs = [dif[np.concatenate([idx[u] for u in rng.choice(uc, len(uc))])].mean() for _ in range(1000)]
        rows.append(dict(set=exp, a=a, b=b, n=len(h), acc_a=round(ca.mean(), 3), acc_b=round(cb.mean(), 3), a_only=n10, b_only=n01, p=pv,
                         diff_ci=f'{dif.mean():+.3f} [{np.percentile(bs, 2.5):+.3f}, {np.percentile(bs, 97.5):+.3f}]'))
out = pd.DataFrame(rows)
for exp in out.set.unique():  # Holm within set
    m = out.set == exp; ps = out.loc[m, 'p'].values; order = np.argsort(ps); k = len(ps); adj = np.empty(k); run = 0
    for r, i in enumerate(order): run = max(run, min(1, (k - r) * ps[i])); adj[i] = run
    out.loc[m, 'p_holm'] = adj
out['p'] = out.p.map(lambda v: float(f'{v:.2g}')); out['p_holm'] = out.p_holm.map(lambda v: float(f'{v:.2g}'))
print(out.to_string(index=False)); out.to_csv(P6 / 'mcnemar_e1.csv', index=False)
