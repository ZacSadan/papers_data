"""Referee revision (antigravity2 m6): H1 against the second judge (gpt-6.2-sol) as well as the first. Same 300 stratified
D1-test pages (E8 part C), same system predictions as p8_e8_cc.py part C, plus S4b and Llama-3.2-3B. Gap = judge macro-F1
minus system macro-F1 (editorial labels), 95% CI by bootstrap over domains. Writes data/p9/h1_judge2.json."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from p8_e8_cc import load_scores, load_s5, boot_ci, CATS
from p6_eval import macro_f1
ROOT = Path(__file__).resolve().parents[1]; D = ROOT / 'data' / 'e8' / 'cc'

key = pd.read_json(D / 'key.jsonl', lines=True)
lab = {}
for j in ['out', 'out_codex_full']:
    for f in glob.glob(str(D / j / 'batch_*.json')):
        for r in json.load(open(f, encoding='utf-8')):
            lab.setdefault(str(r['bid']), {})[j] = r['category'] if r['category'] in CATS else 'Other'
key['j1'] = key.bid.astype(str).map(lambda b: lab.get(b, {}).get('out'))
key['j2'] = key.bid.astype(str).map(lambda b: lab.get(b, {}).get('out_codex_full'))
C = key[(key.part == 'C') & key.j1.notna() & key.j2.notna()].reset_index(drop=True)
y = C.ref.values; g = C.dom.values
preds = {}
for s, (cls, M) in load_scores(ROOT / 'data' / 'p6' / 'scores', 'E1', '|w1500').items():
    preds[s] = np.array([cls[M[f'E1|{u}|w1500'].argmax()] if f'E1|{u}|w1500' in M else 'NA' for u in C.gid])
cls4b = np.array(json.load(open(ROOT / 'data' / 'p9' / 'scores' / 's4b_classes.json'))); M4b = {}
for l in open(ROOT / 'data' / 'p9' / 'scores' / 's4b_0.jsonl', encoding='utf-8'):
    if l.startswith('{"iid":"E1|'): r = json.loads(l); M4b[r['iid']] = np.array(r['s'])
preds['s4b'] = np.array([cls4b[M4b[f'E1|{u}|w1500'].argmax()] if f'E1|{u}|w1500' in M4b else 'NA' for u in C.gid])
for s, f in [('s5', ROOT / 'data' / 'p6' / 'llm' / 's5_v3.jsonl'), ('s6', ROOT / 'data' / 'p6' / 'llm' / 's6_v2.jsonl'),
             ('llama', ROOT / 'data' / 'p9' / 'llama_v2.jsonl')]:
    L = load_s5([f], 'E1'); preds[s] = np.array([L.get(f'E1|{u}|w1500', 'NA') for u in C.gid])
RES = {'n': len(C), 'judge1_f1': round(macro_f1(y, C.j1.values), 3), 'judge2_f1': round(macro_f1(y, C.j2.values), 3), 'systems': []}
for s, p in preds.items():
    r = {'sys': s, 'coverage': round(float(np.mean(p != 'NA')), 3), 'macro_f1': round(macro_f1(y, p), 3)}
    for jn in ['j1', 'j2']:
        jc = C[jn].values
        r[f'gap_{jn}'] = round(macro_f1(y, jc) - macro_f1(y, p), 3)
        r[f'gap_{jn}_ci'] = boot_ci(g, lambda i: macro_f1(y[i], jc[i]) - macro_f1(y[i], p[i]), B=1000)
    RES['systems'].append(r)
json.dump(RES, open(ROOT / 'data' / 'p9' / 'h1_judge2.json', 'w'), indent=1, default=str)
print(json.dumps(RES, indent=1, default=str))
