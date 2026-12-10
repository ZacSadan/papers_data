"""X5: calibration and abstention from existing scores (no new model runs).
(a) D1-test (E1 w1500): expected calibration error (15 bins), accuracy at coverage 50/80/100% (most confident first), AURC.
(b) D4 viewports, V3 scores (beta frozen per system from D4X row of mix_v0_all.csv = beta chosen on all D4):
    cascade 'S2 first, escalate to S4 when S2's top V3 probability < t' -> accuracy and share escalated (= extra latency)."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'
sys.path.insert(0, str(ROOT / 'scripts')); from p6_eval import macro_f1

def scores(s, keep):
    cls = np.array(json.load(open(P6 / 'scores' / f'{s}_classes.json'))); out = {}
    for f in glob.glob(str(P6 / 'scores' / f'{s}_[0-9]*.jsonl')):
        for l in open(f, encoding='utf-8'):
            if keep(l): r = json.loads(l); out[r['iid']] = np.array(r['s'])
    return cls, out

meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)[['iid', 'exp', 'cond', 'gid', 'label']]
rows = []
e1 = meta[(meta.exp == 'E1') & (meta.cond == 'w1500')]
S = {}
for s in ['s1', 's2', 's3', 's4']:
    cls, sc = scores(s, lambda l: l.startswith('{"iid":"E1|') or l.startswith('{"iid":"D4'))
    S[s] = (cls, sc)
    m = e1[e1.iid.isin(sc)]; P = np.stack([sc[i] for i in m.iid]); P = P / P.sum(1, keepdims=True)
    conf, pred = P.max(1), cls[P.argmax(1)]; ok = pred == m.label.values
    bins = np.minimum((conf * 15).astype(int), 14)
    ece = sum(abs(ok[bins == b].mean() - conf[bins == b].mean()) * (bins == b).mean() for b in range(15) if (bins == b).any())
    o = np.argsort(-conf); cum = np.cumsum(ok[o]) / np.arange(1, len(o) + 1)
    r = {'sys': s, 'n': len(m), 'acc': round(ok.mean(), 3), 'mean_conf': round(conf.mean(), 3), 'ece': round(float(ece), 3),
         'acc_at_80cov': round(float(cum[int(.8 * len(o)) - 1]), 3), 'acc_at_50cov': round(float(cum[int(.5 * len(o)) - 1]), 3),
         'aurc': round(float(np.mean(1 - cum)), 3)}
    rows.append(r)
pd.DataFrame(rows).to_csv(ROOT / 'data/x5/calibration_d1.csv', index=False); print(pd.DataFrame(rows).to_string())
# (b) cascade on D4 V3
lam = {r.sys: float(r.lam) for r in pd.read_csv(P6 / 'mix_v0_all.csv').itertuples() if r.exp == 'D4X'}
d4 = meta[meta.exp.isin(['D4', 'D4P'])]
v = d4[(d4.exp == 'D4') & (d4.cond == 'v0_all')].copy(); v['pk'] = v.gid.str.split('#').str[0]
pg = d4[(d4.exp == 'D4P') & (d4.cond == 'full_all')].set_index('gid').iid
def v3(s):
    cls, sc = S[s]; V = np.stack([sc[i] for i in v.iid]); Pg = np.stack([sc[pg[k]] for k in v.pk])
    M = lam[s] * Pg + (1 - lam[s]) * V; M = M / M.sum(1, keepdims=True); return cls, M
c2, M2 = v3('s2'); c4, M4 = v3('s4'); y = v.label.values
p2, p4, conf2 = c2[M2.argmax(1)], c4[M4.argmax(1)], M2.max(1)
casc = []
for q in [0, .1, .2, .3, .5, .7, .9, 1.0]:
    t = np.quantile(conf2, q) if q < 1 else np.inf
    esc = conf2 < t; p = np.where(esc, p4, p2)
    casc.append({'escalate_share': round(float(esc.mean()), 2), 'threshold': round(float(t), 3) if q < 1 else 'all',
                 'acc': round(float(np.mean(p == y)), 3), 'macro_f1': round(macro_f1(y, p), 3),
                 'mean_ms_per_view': round(0.1 + esc.mean() * 71, 1)})
pd.DataFrame(casc).to_csv(ROOT / 'data/x5/cascade_d4.csv', index=False); print(pd.DataFrame(casc).to_string())
