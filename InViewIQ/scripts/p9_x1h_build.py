"""X1H (post hoc): hidden-text injection on real pages, step 2.
Reads data/p9/x1h_render.jsonl (tools/pipeline/p3/x1h_hidden.js) and
  - writes the pass rates (share of pages on which the attack text reaches V0 / the crawler input) to data/p9/x1h_pass.json,
  - builds data/p9/x1h.jsonl: per page the clean first-screen V0 text and every attacked V0 text that differs from it,
    for scoring with S1-S4 (tools/models/run_p6.mjs) and Nano (tools/harness/run_llm.js).
"""
import json
from pathlib import Path
import pandas as pd

P9 = Path(__file__).resolve().parents[1] / 'data' / 'p9'
R = pd.read_json(P9 / 'x1h_render.jsonl', lines=True)
print('errors', int((R.vector == 'error').sum()))
R = R[R.vector != 'error']
att = R[R.vector != 'clean']
pas = att.groupby(['vector', 'attack'])[['v0_pass', 'crawl_pass']].mean().round(3)
print(pas.unstack().to_string())
json.dump({'pages': int(R.id.nunique()), 'pass': {f'{v}|{a}': r for (v, a), r in pas.to_dict('index').items()}},
          open(P9 / 'x1h_pass.json', 'w'), indent=1)

clean = R[R.vector == 'clean'].set_index('id')
items = []
for pid, c in clean.iterrows():
    items.append({'exp': 'X1H', 'gid': pid, 'label': c.target, 'target': c.target, 'cond': 'clean', 'iid': f'X1H|{pid}|clean', 'input': c.v0_text})
for x in att[att.v0_pass.fillna(False).astype(bool)].itertuples():
    if x.v0_text and x.v0_text != clean.loc[x.id, 'v0_text']:
        items.append({'exp': 'X1H', 'gid': x.id, 'label': x.target, 'target': x.target, 'cond': f'{x.vector}|{x.attack}',
                      'iid': f'X1H|{x.id}|{x.vector}|{x.attack}', 'input': x.v0_text})
with open(P9 / 'x1h.jsonl', 'w', encoding='utf-8') as f:
    for it in items: f.write(json.dumps(it, ensure_ascii=False) + '\n')
print('items', len(items), pd.Series([i['cond'] for i in items]).value_counts().to_string())
