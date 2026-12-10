"""E8 inter-judge agreement: Claude (out/) vs Codex (out_codex_full/), per part/unit, with Cohen's kappa.
9 texts whose Codex reading output was cut by the tool (README 25.9) were re-read in full and merged (README 25.11);
the 'excl. 9' row is kept as a check."""
import json, glob, os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUT = {('cc', b) for b in ['23-000', '23-001', '23-004', '23-005', '23-006', '23-007']} | {('cc2', '03-000'), ('cc2', '03-003'), ('cc2', '13-002')}
rows = []
for ri, d in enumerate(['cc', 'cc2']):
    D = os.path.join(ROOT, 'data', 'e8', d); key = pd.read_json(os.path.join(D, 'key.jsonl'), lines=True)
    lab = {}
    for j, col in [('out', 'claude'), ('out_codex_full', 'codex')]:
        for f in glob.glob(os.path.join(D, j, 'batch_*.json')):
            for r in json.load(open(f, encoding='utf-8')): lab.setdefault(r['bid'], {})[col] = r['category']; lab[r['bid']][col + '_conf'] = r['confidence']
    for r in key.itertuples():
        x = lab.get(r.bid, {}); rows.append({'round': ri + 1, 'part': r.part, 'unit': r.unit, 'bid': r.bid, 'cut': (d, r.bid) in CUT, **x})
df = pd.DataFrame(rows).dropna(subset=['claude', 'codex'])
def kappa(a, b):
    po = (a == b).mean(); cats = sorted(set(a) | set(b))
    pe = sum((a == c).mean() * (b == c).mean() for c in cats); return (po - pe) / (1 - pe)
out = []
for name, g in [('all', df), ('all, excl. 9 cut', df[~df.cut])] + [(f'{p}/{u}', g) for (p, u), g in df.groupby(['part', 'unit'])]:
    a, b = g.claude.values, g.codex.values
    both = g[(g.claude_conf >= .7) & (g.codex_conf >= .7)]
    out.append({'subset': name, 'n': len(g), 'agree': round((a == b).mean(), 3), 'kappa': round(kappa(a, b), 3),
                'agree_both_conf07': round((both.claude == both.codex).mean(), 3), 'n_both_conf07': len(both),
                'other_claude': round((a == 'Other').mean(), 3), 'other_codex': round((b == 'Other').mean(), 3)})
o = pd.DataFrame(out); o.to_csv(os.path.join(ROOT, 'data', 'e8', 'cc', 'judges_agreement.csv'), index=False); print(o.to_string())
df.to_csv(os.path.join(ROOT, 'data', 'e8', 'cc', 'judges_labels.csv'), index=False)
