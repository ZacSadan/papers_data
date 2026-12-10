"""Score the S5 '1-hour version' of tiers 2/3: D4X view conditions (accuracy, macro-F1 vs viewport labels)
and E3 first32/first128 on 300 random test pages vs w1500 on the same pages, with S1-S4 on the same items."""
import glob, json, os, sys
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from p6_eval import macro_f1
it = [json.loads(l) for l in open(os.path.join(ROOT, 'data/p6/items_llm_small.jsonl'), encoding='utf-8')]
allit = {}
for l in open(os.path.join(ROOT, 'data/p6/items_llm.jsonl'), encoding='utf-8'):
    d = json.loads(l)
    if d['exp'] in ('D4X', 'E1', 'E3'): allit[d['iid']] = d
e3g = {d['gid'] for d in it if d['exp'] == 'E3'}
want = [d for d in allit.values() if (d['exp'] == 'D4X') or (d['exp'] in ('E1', 'E3') and d['gid'] in e3g and d['cond'] in ('w1500', 'first32', 'first128'))]
wid = {d['iid'] for d in want}
P = {}
for f in ['data/p6/llm/s5_v3.jsonl', 'data/p6/llm/s5_v3_small.jsonl']:
    for l in open(os.path.join(ROOT, f), encoding='utf-8'):
        r = json.loads(l)
        if r['iid'] in wid and r.get('err') is None: P.setdefault('s5', {})[r['iid']] = r['label']
for s in ['s1', 's2', 's3', 's4']:
    cls = np.array(json.load(open(os.path.join(ROOT, 'data/p6/scores', f'{s}_classes.json'))))
    for f in glob.glob(os.path.join(ROOT, 'data/p6/scores', f'{s}_[0-9]*.jsonl')):
        for l in open(f, encoding='utf-8'):
            i = l[8:l.index('"', 8)]
            if i in wid: P.setdefault(s, {})[i] = cls[int(np.argmax(json.loads(l)['s']))]
rows = []
for (exp, cond), g in pd.DataFrame(want).groupby(['exp', 'cond']):
    for s in ['s1', 's2', 's3', 's4', 's5']:
        p = P.get(s, {}); g2 = g[g.iid.isin(p)]
        if len(g2) == 0: continue
        y = g2.label.values; pr = np.array([p[i] for i in g2.iid])
        rows.append({'exp': exp, 'cond': cond, 'sys': s, 'n': len(g2), 'acc': round(float((y == pr).mean()), 3), 'f1': round(macro_f1(y, pr), 3)})
df = pd.DataFrame(rows); df.to_csv(os.path.join(ROOT, 'data/p6/s5_small_eval.csv'), index=False)
print(df.pivot_table(index=['exp', 'cond'], columns='sys', values=['acc', 'f1']).round(3).to_string())
