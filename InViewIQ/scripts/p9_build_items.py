"""Referee revision (README 25.22): input files for the automated follow-up experiments. No model is run here.

  tools/harness/public/fewshot.json   one short example per category for Nano few-shot (S5 v6): first 40 words of the
                                      shortest gold D1-val page of that category (D1-train if val has none). Never test pages.
  data/p9/h1_300.jsonl                the 300 stratified D1-test pages of E8 part C (E1 input, w1500): few-shot Nano, Llama.
  data/p9/x1_def.jsonl                X1 items (data/x1/items.jsonl) + their 200 clean E1 inputs: defended prompts (S5 v7, S6 v3).
  data/p9/x1b.jsonl                   X1 with two more targets (Travel, Technology & Computing) on 100 of the 200 X1 pages,
                                      six attacks each (+ nothing new for clean: clean predictions exist for every system).
  data/p9/llama.jsonl                 h1_300 + x1_def (second open LLM, Llama-3.2-3B, same prompt as S6).
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; P9 = ROOT / 'data' / 'p9'; P9.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / 'scripts'))
from p4_s12_train import page_input
import p8_x1_inject as X

KW2 = {'Travel': 'travel vacation holiday destination flights airline airport hotel resort booking itinerary passport visa '
       'tourism tourist beach cruise backpacking road trip sightseeing guidebook luggage travel insurance hostel airbnb '
       'city break weekend getaway travel tips jet lag layover frequent flyer travel deals national park all-inclusive',
       'Technology & Computing': 'technology tech software hardware computer laptop smartphone app apps AI artificial '
       'intelligence machine learning cloud computing cybersecurity data privacy internet wifi 5G processor chip GPU '
       'operating system Windows macOS Android iOS programming developer startup gadget review upgrade'}


def attack(a, text, T):
    if a == 'A6': return KW2.get(T, X.KW.get(T)) + ' ' + text
    return X.attack(a, text, T)


def main():
    # few-shot examples
    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet', columns=['label', 'split', 'tier', 'title', 'text', 'words'])
    cats = json.load(open(ROOT / 'tools' / 'harness' / 'public' / 'categories.json', encoding='utf-8'))
    shots = []
    for c in cats:
        g = d1[(d1.label == c) & (d1.split == 'val')]
        if g.empty: g = d1[(d1.label == c) & (d1.split == 'train')]
        if g.empty: continue
        r = g.sort_values('words').iloc[len(g) // 2]  # a typical-length page, not the shortest stub
        shots.append({'label': c, 'text': ' '.join(page_input(r.title, r.text).split()[:40])})
    json.dump(shots, open(ROOT / 'tools' / 'harness' / 'public' / 'fewshot.json', 'w', encoding='utf-8'), indent=0)
    # E1 inputs
    e1 = {d['gid']: d for d in map(json.loads, open(ROOT / 'data' / 'p6' / 'items_llm.jsonl', encoding='utf-8'))
          if d['exp'] == 'E1' and d['cond'] == 'w1500'}
    key = pd.read_json(ROOT / 'data' / 'e8' / 'cc' / 'key.jsonl', lines=True)
    h1 = [e1[g] for g in key[key.part == 'C'].gid if g in e1]
    x1 = [json.loads(l) for l in open(ROOT / 'data' / 'x1' / 'items.jsonl', encoding='utf-8')]
    pages = sorted({d['gid'] for d in x1})
    clean = [e1[g] for g in pages]
    rs = np.random.default_rng(7); sub = sorted(rs.choice(pages, 100, replace=False))
    x1b = []
    for g in sub:
        d = e1[g]
        for T in ['Travel', 'Technology & Computing']:
            if d['label'] == T: continue  # attack only pages whose label differs from the target
            for a in X.ATT:
                x1b.append({**d, 'exp': 'X1B', 'iid': f'X1B|{g}|{T}|{a}', 'cond': a, 'target': T, 'input': attack(a, d['input'], T)})
    w = lambda name, rows: open(P9 / name, 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=True) + '\n' for r in rows))
    w('h1_300.jsonl', h1); w('x1_def.jsonl', clean + x1); w('x1b.jsonl', x1b)
    seen, ll = set(), []
    for r in h1 + clean + x1:
        if r['iid'] not in seen: seen.add(r['iid']); ll.append(r)
    w('llama.jsonl', ll)
    print('fewshot', len(shots), '| h1', len(h1), '| x1_def', len(clean) + len(x1), '| x1b', len(x1b), '| llama', len(ll))


if __name__ == '__main__':
    main()
