"""V2 (reading history): s_t(c) = sum_{k<=t} lam^(t-k) d_k p(c|V_k), for a simulated reader who scrolls from the top of the page
to the bottom through the labelled viewports in order (no real dwell logs exist in our data).
Dwell d_k: 'uniform' (1 per viewport) or 'words' (proportional to the words in view, i.e. reading time at constant speed).
Also V2+V3: beta*p(page) + (1-beta)*normalised V2 scores.
Parameter choice (exploratory, like V3): D3-test uses the values chosen on D3-val; D4 uses 2-fold CV over domains; D4x uses the
values chosen on all of D4. Reports macro-F1 / accuracy vs V0 and V3.
Usage: python p6_v2.py  -> prints, writes data/p6/v2.csv"""
import glob, json, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from p6_eval import macro_f1
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'
meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)
meta = meta[meta.exp.isin(['D3', 'D3P', 'D4', 'D4P', 'D4X', 'D4XP'])]
meta['words'] = meta.input.str.split().str.len()
meta = meta.drop(columns='input')
jobs = {}
for t in ['d4', 'd4x']:
    for l in open(ROOT / 'data' / 'p3' / f'{t}_jobs.jsonl', encoding='utf-8'):
        j = json.loads(l); u = next(iter(j['labels']), '') if j.get('labels') else ''
        jobs[j['id']] = u.split('/')[2].replace('www.', '') if u.count('/') >= 2 else j['id']
LAMS = [0.0, 0.25, 0.5, 0.75, 0.9, 1.0]; BETAS = [0.0, 0.2, 0.3, 0.4, 0.5]
VIEW = {'D3': 'v0_read', 'D4': 'v0_all', 'D4X': 'v0_all'}; PAGE = {'D3': 'full_read', 'D4': 'full_all', 'D4X': 'full_all'}


def history(df, P, lam, dwell):
    """df sorted by (pk, k); P rows aligned with df. Returns normalised history scores."""
    H = np.empty_like(P); prev_pk = None; acc = None
    d = np.ones(len(df)) if dwell == 'uniform' else np.maximum(df.words.values, 10) / 100.0
    for i, pk in enumerate(df.pk.values):
        acc = d[i] * P[i] if pk != prev_pk else lam * acc + d[i] * P[i]
        prev_pk = pk; H[i] = acc / acc.sum()
    return H


rows = []
for s in ['s2', 's3', 's4']:
    cls = np.array(json.load(open(P6 / 'scores' / f'{s}_classes.json')))
    sc = {}
    for f in glob.glob(str(P6 / 'scores' / f'{s}_[0-9]*.jsonl')):
        for l in open(f, encoding='utf-8'):
            r = json.loads(l)
            if r['iid'].startswith('D'): sc[r['iid']] = np.array(r['s'], dtype=float)
    data = {}
    for exp in ['D3', 'D4', 'D4X']:
        m = meta[meta.iid.isin(sc)]
        v = m[(m.exp == exp) & (m.cond == VIEW[exp])].copy(); v['pk'] = v.gid.str.split('#').str[0]
        v['k'] = v.gid.str.split('#').str[1].astype(int)
        pg = {r.gid: sc[r.iid] for r in m[(m.exp == exp + 'P') & (m.cond == PAGE[exp])].itertuples()}
        v = v[v.pk.isin(pg)].sort_values(['pk', 'k']).reset_index(drop=True)
        P = np.stack([sc[i] for i in v.iid]); P = P / P.sum(1, keepdims=True)
        Pg = np.stack([pg[k] for k in v.pk]); Pg = Pg / Pg.sum(1, keepdims=True)
        v['dom'] = v.pk.str.split('@').str[0].map(jobs) if exp != 'D3' else v.pk
        data[exp] = (v, P, Pg)
    for dwell in ['uniform', 'words']:
        Hc = {}
        def H(exp, lam):
            if (exp, lam) not in Hc: Hc[(exp, lam)] = history(data[exp][0], data[exp][1], lam, dwell)
            return Hc[(exp, lam)]
        def pred(exp, lam, beta, idx=slice(None)):
            v, P, Pg = data[exp]; return cls[np.argmax(beta * Pg[idx] + (1 - beta) * H(exp, lam)[idx], 1)]
        def best(exp, idx, grid):
            y = data[exp][0].label.values[idx]
            return max(grid, key=lambda lb: macro_f1(y, pred(exp, lb[0], lb[1], idx)))
        for variant, grid in [('V2', [(l, 0.0) for l in LAMS]), ('V2+V3', [(l, b) for l in LAMS for b in BETAS])]:
            # D3: choose on val, test on test
            v3 = data['D3'][0]; val = (v3.set == 'val').values; te = (v3.set == 'test').values
            lb = best('D3', val, grid); y = v3.label.values[te]; p = pred('D3', *lb, te)
            p0 = pred('D3', 0.0, 0.0, te)
            rows.append(dict(sys=s, dwell=dwell, variant=variant, set='D3-test', lam_beta=str(lb), f1=round(macro_f1(y, p), 3),
                             acc=round(float(np.mean(p == y)), 3), f1_v0=round(macro_f1(y, p0), 3), acc_v0=round(float(np.mean(p0 == y)), 3)))
            # D4: 2-fold CV over domains
            v4 = data['D4'][0]; fold = v4.dom.map(lambda d: int(hashlib.md5(d.encode()).hexdigest(), 16) % 2).values
            p = np.empty(len(v4), dtype=object); ch = []
            for f in [0, 1]:
                lb = best('D4', fold != f, grid); ch.append(lb); p[fold == f] = pred('D4', *lb, fold == f)
            y = v4.label.values; p0 = pred('D4', 0.0, 0.0)
            rows.append(dict(sys=s, dwell=dwell, variant=variant, set='D4', lam_beta=str(ch), f1=round(macro_f1(y, p), 3),
                             acc=round(float(np.mean(p == y)), 3), f1_v0=round(macro_f1(y, p0), 3), acc_v0=round(float(np.mean(p0 == y)), 3)))
            lb = best('D4', np.ones(len(v4), bool), grid); vx = data['D4X'][0]; y = vx.label.values
            p = pred('D4X', *lb); p0 = pred('D4X', 0.0, 0.0)
            rows.append(dict(sys=s, dwell=dwell, variant=variant, set='D4X', lam_beta=str(lb), f1=round(macro_f1(y, p), 3),
                             acc=round(float(np.mean(p == y)), 3), f1_v0=round(macro_f1(y, p0), 3), acc_v0=round(float(np.mean(p0 == y)), 3)))
    print(pd.DataFrame([r for r in rows if r['sys'] == s]).to_string(index=False), flush=True)
pd.DataFrame(rows).to_csv(P6 / 'v2.csv', index=False)
