"""Referee revision (README 25.22): noise floor of the first E8 judge. 10 round-2 batches (6 screen batches, 4 page batches)
were labelled a second time by fresh claude-opus-5-5 subagents with the frozen instruction (data/e8/cc2/out_rerun).
Reports self-agreement on identical texts and the screen != page rate when both runs label screen and page."""
import json, glob
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; D = ROOT / 'data' / 'e8' / 'cc2'
key = pd.read_json(D / 'key.jsonl', lines=True)
lab = {}
for j in ['out', 'out_rerun', 'out_codex_full']:
    for f in glob.glob(str(D / j / 'batch_*.json')):
        for r in json.load(open(f, encoding='utf-8')): lab.setdefault(r['bid'], {})[j] = (r['category'], float(r['confidence']))
for j in ['out', 'out_rerun', 'out_codex_full']:
    key[j] = key.bid.map(lambda b: lab.get(b, {}).get(j, (None, None))[0]); key[j + '_c'] = key.bid.map(lambda b: lab.get(b, {}).get(j, (None, np.nan))[1])
r = key[key.out_rerun.notna()]
def kappa(a, b):
    po = (a == b).mean(); cs = set(a) | set(b); pe = sum((a == c).mean() * (b == c).mean() for c in cs); return (po - pe) / (1 - pe)
S = {}
for name, g in [('screens_all', r[r.unit == 'view']), ('screens_E8', r[(r.unit == 'view') & (r.part == 'A')]), ('screens_D4gold', r[r.part == 'D']), ('pages_E8', r[r.unit == 'page'])]:
    S[name] = {'n': len(g), 'self_agree': round(float((g.out == g.out_rerun).mean()), 3), 'kappa': round(kappa(g.out.values, g.out_rerun.values), 3),
               'self_agree_both_conf07': round(float((g[(g.out_c >= .7) & (g.out_rerun_c >= .7)].out == g[(g.out_c >= .7) & (g.out_rerun_c >= .7)].out_rerun).mean()), 3),
               'run1_vs_judge2': round(float((g.out == g.out_codex_full).mean()), 3), 'run2_vs_judge2': round(float((g.out_rerun == g.out_codex_full).mean()), 3)}
    if name == 'screens_D4gold':
        S[name]['gold_acc_run1'] = round(float((g.out == g.ref).mean()), 3); S[name]['gold_acc_run2'] = round(float((g.out_rerun == g.ref).mean()), 3)
# screen != page with both runs, on E8 screens whose page was also re-labelled
A = key[key.part == 'A']; pg = A[A.unit == 'page'].set_index('gid')
v = A[A.unit == 'view'].copy(); v['pk'] = v.gid.str.split('#').str[0]
for j in ['out', 'out_rerun']: v['p_' + j] = v.pk.map(pg[j])
m = v.out_rerun.notna() & v.p_out_rerun.notna()
w = v[m]
S['screen_ne_page_same_subset'] = {'n': int(m.sum()), 'run1': round(float((w.out != w.p_out).mean()), 3), 'run2': round(float((w.out_rerun != w.p_out_rerun).mean()), 3),
    'cross_run1screen_run2page': round(float((w.out != w.p_out_rerun).mean()), 3),
    'both_runs_agree_on_both': int(((w.out == w.out_rerun) & (w.p_out == w.p_out_rerun)).sum()),
    'rate_where_runs_agree': round(float((w.out != w.p_out)[(w.out == w.out_rerun) & (w.p_out == w.p_out_rerun)].mean()), 3)}
json.dump(S, open(ROOT / 'data' / 'p9' / 'judge_rerun.json', 'w'), indent=1); print(json.dumps(S, indent=1))
