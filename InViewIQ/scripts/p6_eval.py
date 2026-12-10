"""P6 evaluation: macro-F1 (31 primary classes) + accuracy, 95% cluster-bootstrap CIs.

Reads data/p6/items_all.jsonl (meta only), data/p6/scores/<sys>_*.jsonl (S1-S4) and data/p6/llm/<sys>_*.jsonl (S5/S6).
Viewport experiments (D3/D4/D4X) also get derived page-level baselines, scored against the *viewport* label:
  page_full_read / page_full_all / page_full_read_w1500 : the full-page prediction applied to every viewport of the page
  first_screen      : the v0_read prediction of the page's first valid viewport (smallest k), applied to every viewport
Clusters for the bootstrap: E1/E3 -> registered domain; D3 -> composite page; D4/D4X -> source page.
Out: data/p6/results.csv, data/p6/results.md
Usage: python p6_eval.py [n_boot=1000]
"""
import glob, json, sys
from pathlib import Path
from urllib.parse import urlparse
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P6 = ROOT / 'data' / 'p6'
PRIMARY = json.load(open(ROOT / 'data' / 'p1' / 'd1_test_frozen.json', encoding='utf-8'))['primary_metric_classes']
NB = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1000


def domain(u):
    h = urlparse(u).netloc.lower().split(':')[0]
    h = h[4:] if h.startswith('www.') else h
    return '.'.join(h.split('.')[-2:])


def macro_f1(y, p):
    f = []
    for c in PRIMARY:
        tp = np.sum((y == c) & (p == c)); fp = np.sum((y != c) & (p == c)); fn = np.sum((y == c) & (p != c))
        if tp + fn == 0:
            continue  # class absent from this evaluation set
        f.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return float(np.mean(f)) if f else float('nan')


def _f1_codes(yc, pc, K, prim):
    """macro-F1 over primary classes present in yc, labels as int codes (fast path for the bootstrap)."""
    tp = np.bincount(yc[yc == pc], minlength=K); nt = np.bincount(yc, minlength=K); npd = np.bincount(pc, minlength=K)
    present = prim & (nt > 0)
    if not present.any():
        return float('nan')
    d = nt[present] + npd[present]
    return float(np.mean(2 * tp[present] / d))


def boot(df, nb, rng):
    y, p, cl = df.label.values, df.pred.values, df.cluster.values
    labs = np.unique(np.concatenate([y.astype(str), p.astype(str)])); K = len(labs)
    yc = np.searchsorted(labs, y.astype(str)); pc = np.searchsorted(labs, p.astype(str))
    prim = np.isin(labs, list(PRIMARY))
    uc, inv = np.unique(cl, return_inverse=True)
    idx_by = [np.where(inv == i)[0] for i in range(len(uc))]
    f1s, accs = [], []
    for _ in range(nb):
        pick = rng.integers(0, len(uc), len(uc))
        ii = np.concatenate([idx_by[i] for i in pick])
        f1s.append(_f1_codes(yc[ii], pc[ii], K, prim)); accs.append(np.mean(yc[ii] == pc[ii]))
    return np.nanpercentile(f1s, [2.5, 97.5]), np.percentile(accs, [2.5, 97.5])


def load_preds():
    out = []
    for sys_ in ['s1', 's2', 's3', 's4']:
        fs = glob.glob(str(P6 / 'scores' / f'{sys_}_[0-9]*.jsonl')) + glob.glob(str(P6 / 'scores_d2' / f'{sys_}_[0-9]*.jsonl'))
        rows = [json.loads(l) for f in fs for l in open(f, encoding='utf-8') if l.strip()]
        if rows:
            out.append(pd.DataFrame({'iid': [r['iid'] for r in rows], 'pred': [r['label'] for r in rows], 'sys': sys_}))
    for f in glob.glob(str(P6 / 'llm' / '*.jsonl')):
        rows = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
        rows = [r for r in rows if not str(r.get('err') or '').startswith('driver:')]  # driver failures are re-run
        if rows:
            out.append(pd.DataFrame({'iid': [r['iid'] for r in rows], 'pred': [r.get('label') or 'NONE' for r in rows],
                                     'sys': [f"{r['sys']}_{r['variant']}" for r in rows]}).drop_duplicates(['iid', 'sys'], keep='last'))
    return pd.concat(out, ignore_index=True)


def main():
    cols = ['iid', 'exp', 'cond', 'gid', 'set', 'label']
    meta = pd.concat([pd.read_json(P6 / f, lines=True)[cols] for f in ['items_all.jsonl', 'items_d2.jsonl'] if (P6 / f).exists()],
                     ignore_index=True)  # D2: one domain, so its bootstrap clusters are pages (gid = URL)
    pr = load_preds().merge(meta, on='iid', how='inner')
    # derived page-level baselines for viewport experiments
    der = []
    for exp in ['D3', 'D4', 'D4X']:
        v = pr[pr.exp == exp].copy()
        if v.empty:
            continue
        v['pk'] = v.gid.str.split('#').str[0]; v['k'] = v.gid.str.split('#').str[1].astype(int)
        lab = v.drop_duplicates('gid')[['gid', 'pk', 'k', 'set', 'label']]
        pg = pr[pr.exp == exp + 'P']
        for c in ['full_read', 'full_all', 'full_read_w1500']:
            x = pg[pg.cond == c][['gid', 'sys', 'pred']].rename(columns={'gid': 'pk'})
            m = lab.merge(x, on='pk')
            der.append(m.assign(exp=exp, cond='page_' + c, iid=None))
        fs = v[v.cond == 'v0_read'].sort_values('k').drop_duplicates(['pk', 'sys'])[['pk', 'sys', 'pred']]
        der.append(lab.merge(fs, on='pk').assign(exp=exp, cond='first_screen', iid=None))
    allp = pd.concat([pr[~pr.exp.str.endswith('P')]] + der, ignore_index=True)
    allp['cluster'] = np.where(allp.exp.isin(['E1', 'E3']), allp.gid.map(lambda g: domain(g) if g.startswith('http') else g),
                               allp.gid.str.split('@').str[0])
    rng = np.random.default_rng(7)
    res = []
    for (exp, st, cond, s), g in allp.groupby(['exp', 'set', 'cond', 'sys']):
        g = g[g.label.notna()]
        f1 = macro_f1(g.label.values, g.pred.values); acc = float(np.mean(g.label.values == g.pred.values))
        (flo, fhi), (alo, ahi) = boot(g, NB, rng) if NB else ((np.nan, np.nan), (np.nan, np.nan))
        res.append(dict(exp=exp, set=st, cond=cond, sys=s, n=len(g), clusters=g.cluster.nunique(), macro_f1=round(f1, 4),
                        f1_lo=round(flo, 4), f1_hi=round(fhi, 4), acc=round(acc, 4), acc_lo=round(alo, 4), acc_hi=round(ahi, 4)))
    r = pd.DataFrame(res).sort_values(['exp', 'set', 'cond', 'sys'])
    r.to_csv(P6 / 'results.csv', index=False)
    with open(P6 / 'results.md', 'w', encoding='utf-8') as f:
        f.write(r.to_markdown(index=False))
    print(r.to_string(index=False))


if __name__ == '__main__':
    main()
