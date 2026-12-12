"""Referee revision (antigravity2 M4a): which categories change between page and screen on E8, and what that means for
advertising. Descriptive only, on the judges' labels of the 1,268 E8 screens (same loading as p9_referee_stats.py, part 3).
  - top page -> screen transitions among screens whose label differs from their page's (judge 1, judge 2, full-pair consensus)
  - brand-suitability: screens in a sensitive news category (Crime, Disasters, War and Conflicts) on a page that is not
  - commercial value: moves between commerce-oriented verticals (Automotive, Personal Finance, Real Estate, Shopping,
    Technology & Computing, Travel) and other categories
The category groups are our own descriptive choice, not a market price list. Writes data/p9/e8_transitions.json."""
import glob, json, sys
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from p8_e8_cc import CATS
from p9_util import cluster_boot
ROOT = Path(__file__).resolve().parents[1]; E8 = ROOT / 'data' / 'e8'
SENS = {'Crime', 'Disasters', 'War and Conflicts'}
COMM = {'Automotive', 'Personal Finance', 'Real Estate', 'Shopping', 'Technology & Computing', 'Travel'}

keys, lab = [], {}
for ri, D in enumerate([E8 / 'cc', E8 / 'cc2']):
    k = pd.read_json(D / 'key.jsonl', lines=True); k['bid'] = f'r{ri + 1}-' + k.bid.astype(str); keys.append(k)
    for j, col in [('out', 'j1'), ('out_codex_full', 'j2')]:
        for f in glob.glob(str(D / j / 'batch_*.json')):
            for r in json.load(open(f, encoding='utf-8')):
                c = r['category'] if r['category'] in CATS else 'Other'
                lab.setdefault(f'r{ri + 1}-' + r['bid'], {})[col] = c
key = pd.concat(keys, ignore_index=True)
for c in ['j1', 'j2']: key[c] = key.bid.map(lambda b: lab.get(b, {}).get(c))
A = key[key.part == 'A']; pg = A[A.unit == 'page'].set_index('gid')
v = A[A.unit == 'view'].copy(); v['pk'] = v.gid.str.split('#').str[0]
for c in ['j1', 'j2']: v['p' + c] = v.pk.map(pg[c])
v = v.dropna(subset=['j1', 'j2', 'pj1', 'pj2']).reset_index(drop=True)
cl = v.dom.values
cons = ((v.j1 == v.j2) & (v.pj1 == v.pj2)).values

RES = {'n_screens': len(v), 'sensitive': sorted(SENS), 'commercial': sorted(COMM)}
for name, s, p, m in [('judge1', v.j1, v.pj1, np.ones(len(v), bool)), ('judge2', v.j2, v.pj2, np.ones(len(v), bool)),
                      ('consensus', v.j1, v.pj1, cons)]:
    s, p = s.values, p.values
    d = (s != p) & m
    noo = d & (s != 'Other') & (p != 'Other')
    sens = d & np.isin(s, list(SENS)) & ~np.isin(p, list(SENS))
    c_in = d & np.isin(s, list(COMM)) & ~np.isin(p, list(COMM))
    c_out = d & ~np.isin(s, list(COMM)) & np.isin(p, list(COMM))
    tr = Counter(zip(p[noo], s[noo]))
    RES[name] = {
        'n': int(m.sum()), 'differs': int(d.sum()), 'differs_excl_other': int(noo.sum()),
        'to_other': int((d & (s == 'Other')).sum()), 'from_other_page': int((d & (p == 'Other')).sum()),
        'sensitive_screen_on_non_sensitive_page': [int(sens.sum()), round(float(sens[m].mean()), 4),
                                                   cluster_boot(sens[m].astype(float), cl[m])],
        'sensitive_pages_involved': int(pd.Series(v.pk.values[sens]).nunique()),
        'into_commercial': [int(c_in.sum()), round(float(c_in[m].mean()), 4)],
        'out_of_commercial': [int(c_out.sum()), round(float(c_out[m].mean()), 4)],
        'page_category_of_differing_screens': Counter(p[noo]).most_common(8),
        'screen_category_of_differing_screens': Counter(s[noo]).most_common(8),
        'top_transitions': [[a, b, n] for (a, b), n in tr.most_common(12)]}
json.dump(RES, open(ROOT / 'data' / 'p9' / 'e8_transitions.json', 'w'), indent=1, default=str)
print(json.dumps(RES, indent=1, default=str))
