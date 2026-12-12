"""Referee revision (antigravity2 M1, codex1 3): Gemini Nano's crawler label on the same input as S1-S4, i.e. the first 1,500
words of ALL rendered text of the page snapshot (data/p9/s5_v3_d4p_all.jsonl, run on data/p9/d4p_all.jsonl), instead of the
first 1,500 words of the main content used so far. The view label is unchanged (S5 V0 on all visible text, data/p6/llm).
Reports the tab:crawler columns for both crawler inputs, with the domain-level gain test. Writes data/p9/nano_crawler_all.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from p9_util import cluster_boot, signflip_p
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'; P9 = ROOT / 'data' / 'p9'


def llm(paths):
    out = {}
    for p in paths:
        for l in open(p, encoding='utf-8'):
            try: r = json.loads(l)
            except Exception: continue
            if r.get('label') and not r.get('err'): out[r['iid']] = r['label']
    return out


meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)[['iid', 'exp', 'cond', 'gid', 'label']]
jobs = {}
for t in ['d4', 'd4x']:
    for l in open(ROOT / 'data' / 'p3' / f'{t}_jobs.jsonl', encoding='utf-8'):
        j = json.loads(l); u = next(iter(j['labels']), '') if j.get('labels') else ''
        jobs[j['id']] = u.split('/')[2].replace('www.', '') if u.count('/') >= 2 else j['id']
S5 = llm([P6 / 'llm' / 's5_v3.jsonl']); ALL = llm([P9 / 's5_v3_d4p_all.jsonl'])
RES = {}
for exp in ['D4', 'D4X']:
    v = meta[(meta.exp == exp) & (meta.cond == 'v0_all')].copy(); v['pk'] = v.gid.str.split('#').str[0]
    v['dom'] = v.pk.str.split('@').str[0].map(jobs)
    maj = v.groupby('pk').label.agg(lambda x: x.value_counts().index[0]); v['shift'] = v.label.values != maj.loc[v.pk].values
    v['view'] = v.iid.map(S5)
    v['crawl_main'] = v.pk.map(lambda p: S5.get(f'{exp}P|{p}|full_read_w1500'))
    v['crawl_all'] = v.pk.map(lambda p: ALL.get(f'{exp}P|{p}|full_all_w1500'))
    v = v.dropna(subset=['view', 'crawl_main', 'crawl_all']).reset_index(drop=True)
    y = v.label.values; view = v.view.values; dom = v.dom.values; sh = v['shift'].values
    R = {'n': len(v), 'n_pages': int(v.pk.nunique()), 'n_domains': int(len(np.unique(dom)))}
    for cname in ['crawl_main', 'crawl_all']:
        c = v[cname].values; d = view != c
        diff = (view == y).astype(float) - (c == y)
        R[cname] = {'differs': round(float(d.mean()), 3),
                    'right_when_differs_view': round(float((view == y)[d].mean()), 3), 'right_when_differs_crawler': round(float((c == y)[d].mean()), 3),
                    'acc_view': round(float((view == y).mean()), 3), 'acc_crawler': round(float((c == y).mean()), 3),
                    'shift_acc_view': round(float((view == y)[sh].mean()), 3), 'shift_acc_crawler': round(float((c == y)[sh].mean()), 3),
                    'gain': round(float(diff.mean()), 3), 'ci_domain': cluster_boot(diff, dom), 'p_domain': signflip_p(diff, dom)}
    RES[exp] = R
json.dump(RES, open(P9 / 'nano_crawler_all.json', 'w'), indent=1, default=str)
print(json.dumps(RES, indent=1, default=str))
