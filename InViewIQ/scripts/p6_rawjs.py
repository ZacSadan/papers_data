"""Claim test: a crawler that does not run JavaScript sees different text than the reader's browser (D4/D4x pages).
Stage 'items': build data/p6/rawjs/items.jsonl (two items per page: nojs, js; first 1,500 words) for tools/models/run_p6.mjs.
Stage 'eval' : word counts, share of rendered words missing without JS, and how often S2/S3 assign a different category.
Usage: python p6_rawjs.py items | eval"""
import json, sys, glob
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; RJ = ROOT / 'data' / 'p6' / 'rawjs'
rows = [json.loads(l) for l in open(RJ / 'rawjs.jsonl', encoding='utf-8') if l.strip()]
cut = lambda t: ' '.join(t.split()[:1500])
if sys.argv[1] == 'items':
    with open(RJ / 'items.jsonl', 'w', encoding='utf-8') as o:
        for r in rows:
            for c in ['nojs', 'js']:
                o.write(json.dumps(dict(iid=f"RJ|{r['id']}|{c}", exp='RJ', cond=c, gid=r['id'], set='rj', label='UNK',
                                        input=cut(r[c]['text']) or '(empty)')) + '\n')
    print('items', 2 * len(rows))
else:
    d = pd.DataFrame([dict(id=r['id'], kind='d4x' if r['id'].startswith('d4x') else 'd4',
                           err=bool(r['nojs'].get('err') or r['js'].get('err')),
                           w_nojs=len(r['nojs']['text'].split()), w_js=len(r['js']['text'].split()),
                           v_nojs=set(r['nojs']['text'].lower().split()), v_js=set(r['js']['text'].lower().split())) for r in rows])
    d = d[~d.err & (d.w_js >= 50)].copy()
    # share of the rendered page's distinct words that the no-JS crawler never sees
    d['missing_vocab'] = [len(b - a) / max(len(b), 1) for a, b in zip(d.v_nojs, d.v_js)]
    d['ratio'] = d.w_nojs / d.w_js
    for s in ['s2', 's3']:
        p = {}
        for f in glob.glob(str(RJ / 'scores' / f'{s}_*.jsonl')):
            for l in open(f, encoding='utf-8'):
                x = json.loads(l); p[x['iid']] = x['label']
        d[f'{s}_nojs'] = d.id.map(lambda i: p.get(f'RJ|{i}|nojs')); d[f'{s}_js'] = d.id.map(lambda i: p.get(f'RJ|{i}|js'))
    out = dict(pages=len(d), median_words_nojs=int(d.w_nojs.median()), median_words_js=int(d.w_js.median()),
               pct_pages_nojs_lt_10pct_of_words=round(100 * (d.ratio < 0.10).mean(), 1),
               pct_pages_nojs_lt_50pct_of_words=round(100 * (d.ratio < 0.50).mean(), 1),
               median_missing_vocab_pct=round(100 * d.missing_vocab.median(), 1))
    for s in ['s2', 's3']:
        h = d.dropna(subset=[f'{s}_nojs', f'{s}_js'])
        out[f'{s}_category_differs_pct'] = round(100 * (h[f'{s}_nojs'] != h[f'{s}_js']).mean(), 1)
        out[f'{s}_differs_pct_among_nojs_ge_50pct'] = round(100 * (h[f'{s}_nojs'] != h[f'{s}_js'])[h.ratio >= 0.5].mean(), 1)
    print(json.dumps(out, indent=1))
    json.dump(out, open(RJ / 'summary.json', 'w'), indent=1)
    d.drop(columns=['v_nojs', 'v_js']).to_csv(RJ / 'pages.csv', index=False)
