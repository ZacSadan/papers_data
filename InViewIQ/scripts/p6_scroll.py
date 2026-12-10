"""How often the category changes while the reader scrolls (D4, D4x), from gold viewport labels and from predictions.
Per page rendering (id@WxH): number of distinct gold categories among its labelled viewports, and the share of consecutive
labelled viewport pairs (k, k+1; viewports overlap by half a screen) whose category differs. Also for S3 view-only predictions
(v0_all) and the crawler label (constant per page, so 0 switches by construction).
Usage: python p6_scroll.py   -> prints a table, writes data/p6/scroll.csv"""
import json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'
meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)[['iid', 'exp', 'cond', 'gid', 'label']]
pred = {}
for f in (P6 / 'scores').glob('s3_[0-9]*.jsonl'):
    for l in open(f, encoding='utf-8'):
        r = json.loads(l)
        if r['iid'].startswith('D4'): pred[r['iid']] = r['label']
rng = np.random.default_rng(0)
rows = []
for exp in ['D4', 'D4X']:
    v = meta[(meta.exp == exp) & (meta.cond == 'v0_all')].copy()
    v['pk'] = v.gid.str.split('#').str[0]; v['k'] = v.gid.str.split('#').str[1].astype(int)
    v['pred'] = v.iid.map(pred)
    v['device'] = np.where(v.pk.str.contains('@390x'), 'mobile', 'desktop')
    for dev, vd in [('all', v)] + list(v.groupby('device')):
        per = []
        for pk, g in vd.sort_values('k').groupby('pk'):
            ks = g.k.values; lab = dict(zip(g.k, g.label)); pr = dict(zip(g.k, g.pred))
            pairs = [(a, a + 1) for a in ks if a + 1 in lab]
            per.append(dict(pk=pk, n=len(g), distinct=g.label.nunique(), pairs=len(pairs),
                            sw_gold=sum(lab[a] != lab[b] for a, b in pairs),
                            sw_pred=sum(pr[a] != pr[b] for a, b in pairs if pr.get(a) and pr.get(b))))
        per = pd.DataFrame(per)
        sw = per.sw_gold.sum() / max(per.pairs.sum(), 1)
        # bootstrap over page renderings for the switch rate
        bs = []
        for _ in range(1000):
            s = per.sample(len(per), replace=True, random_state=int(rng.integers(1e9)))
            bs.append(s.sw_gold.sum() / max(s.pairs.sum(), 1))
        rows.append(dict(set=exp, device=dev, renderings=len(per), viewports=int(per.n.sum()), pairs=int(per.pairs.sum()),
                         mean_distinct=round(per.distinct.mean(), 2), median_distinct=float(per.distinct.median()),
                         pct_renderings_2plus=round(100 * (per.distinct >= 2).mean(), 1),
                         pct_renderings_3plus=round(100 * (per.distinct >= 3).mean(), 1),
                         switch_rate_gold=round(100 * sw, 1),
                         switch_ci=f'[{100 * np.percentile(bs, 2.5):.1f}, {100 * np.percentile(bs, 97.5):.1f}]',
                         switch_rate_s3_view=round(100 * per.sw_pred.sum() / max(per.pairs.sum(), 1), 1)))
out = pd.DataFrame(rows)
print(out.to_string(index=False))
out.to_csv(P6 / 'scroll.csv', index=False)
