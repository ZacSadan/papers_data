"""Real-time classifier = mixture of page prior and current-view scores: p = lam*p_page + (1-lam)*p_view.
lam is chosen on one half of the D4 domains and tested on the other half (2-fold by domain, swapped); D4x is a further held-out test
with the lam chosen on all of D4. Reports accuracy and macro-F1 of crawler (page only), view only, mixture, and on topic-shift viewports."""
import glob, json, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import binomtest
sys.path.insert(0, str(Path(__file__).parent))
from p6_eval import macro_f1
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'
meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)[['iid', 'exp', 'cond', 'gid', 'label']]
meta = meta[meta.exp.isin(['D4', 'D4P', 'D4X', 'D4XP'])]
jobs = {}
for t in ['d4', 'd4x']:
    for l in open(ROOT / 'data' / 'p3' / f'{t}_jobs.jsonl', encoding='utf-8'):
        j = json.loads(l); u = next(iter(j['labels']), '') if j.get('labels') else ''
        jobs[j['id']] = u.split('/')[2].replace('www.', '') if u.count('/') >= 2 else j['id']
allrows = []
LAMS = np.round(np.arange(0, 1.01, 0.05), 2)
VIEW = sys.argv[1] if len(sys.argv) > 1 else 'v0_all'
for s in ['s1', 's2', 's3', 's4']:
    fs = glob.glob(str(P6 / 'scores' / f'{s}_[0-9]*.jsonl'))
    if not fs: continue
    cls = json.load(open(P6 / 'scores' / f'{s}_classes.json'))
    sc = {}
    for f in fs:
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r['iid'].startswith('D4'): sc[r['iid']] = np.array(r['s'])
    m = meta[meta.iid.isin(sc)]
    out = []
    data = {}
    for exp in ['D4', 'D4X']:
        v = m[(m.exp == exp) & (m.cond == VIEW)].copy(); v['pk'] = v.gid.str.split('#').str[0]
        pg = {r.gid: sc[r.iid] for r in m[(m.exp == exp + 'P') & (m.cond == 'full_all')].itertuples()}
        v = v[v.pk.isin(pg)]
        if v.empty: continue
        V = np.stack([sc[i] for i in v.iid]); Pg = np.stack([pg[k] for k in v.pk])
        maj = v.groupby('pk').label.agg(lambda x: x.value_counts().index[0])
        v['shift'] = v.label.values != maj.loc[v.pk].values
        v['dom'] = v.pk.str.split('@').str[0].map(jobs)
        data[exp] = (v.reset_index(drop=True), V, Pg)
    if 'D4' not in data: continue
    def pred(V, Pg, lam): return np.array(cls)[np.argmax(lam * Pg + (1 - lam) * V, 1)]
    v, V, Pg = data['D4']
    fold = v.dom.map(lambda d: int(hashlib.md5(d.encode()).hexdigest(), 16) % 2).values
    chosen, preds = [], np.empty(len(v), dtype=object)
    for f in [0, 1]:
        tr, te = fold != f, fold == f
        best = max(LAMS, key=lambda l: macro_f1(v.label.values[tr], pred(V[tr], Pg[tr], l)))
        chosen.append(best); preds[te] = pred(V[te], Pg[te], best)
    lam_all = max(LAMS, key=lambda l: macro_f1(v.label.values, pred(V, Pg, l)))
    for exp in data:
        vv, VV, PP = data[exp]
        mix = preds if exp == 'D4' else pred(VV, PP, lam_all)
        y = vv.label.values; crawl = pred(VV, PP, 1.0); view = pred(VV, PP, 0.0)
        sh = vv['shift'].values
        row = dict(sys=s, exp=exp, view=VIEW, lam=(chosen if exp == 'D4' else lam_all), n=len(vv), shift_n=int(sh.sum()))
        for name, p in [('crawler', crawl), ('view', view), ('mix', mix)]:
            row[f'acc_{name}'] = round(float(np.mean(p == y)), 3); row[f'f1_{name}'] = round(macro_f1(y, p), 3)
            row[f'shift_acc_{name}'] = round(float(np.mean(p[sh] == y[sh])), 3)
        row['mix_differs_from_crawler_pct'] = round(100 * float(np.mean(mix != crawl)), 1)
        d = mix != crawl
        row['when_differ_mix_right_pct'] = round(100 * float(np.mean(mix[d] == y[d])), 1)
        row['when_differ_crawler_right_pct'] = round(100 * float(np.mean(crawl[d] == y[d])), 1)
        b = int(np.sum((mix == y) & (crawl != y))); c = int(np.sum((mix != y) & (crawl == y)))
        row['mcnemar_b_c'] = f'{b}/{c}'; row['mcnemar_p'] = float(f'{binomtest(b, b + c).pvalue:.2g}') if b + c else 1.0
        # page-cluster bootstrap 95% CI of the accuracy gain (mix - crawler)
        g = (mix == y).astype(float) - (crawl == y).astype(float); pk = vv.pk.values; ups = np.unique(pk)
        idx = {u: np.where(pk == u)[0] for u in ups}; rng = np.random.default_rng(0); bs = []
        for _ in range(1000):
            ii = np.concatenate([idx[u] for u in rng.choice(ups, len(ups))]); bs.append(g[ii].mean())
        row['acc_gain_ci'] = f'{g.mean():+.3f} [{np.percentile(bs, 2.5):+.3f}, {np.percentile(bs, 97.5):+.3f}]'
        out.append(row)
    print(pd.DataFrame(out).to_string(index=False)); allrows.extend(out)
pd.DataFrame(allrows).to_csv(P6 / f'mix_{VIEW}.csv', index=False)
