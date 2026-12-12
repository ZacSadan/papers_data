"""Referee revision (README 25.22): evaluation of the automated follow-up experiments.
  fewshot  S5 v6 (few-shot) vs S5 v3 on the 300 H1 pages
  llama    Llama-3.2-3B (WebLLM, S6 prompt) on the 300 H1 pages and on X1
  defence  X1 with defended prompts (S5 v7, S6 v3) vs the original prompts
  x1b      X1 with two more targets (Travel, Technology & Computing), all systems
  s4b      class-balanced S4: E1 (D1-test, D2), classes never predicted, D4/D4x V3, E8 gains, X1
Usage: python scripts/p9_followup_eval.py [part ...] -> prints, writes data/p9/followup.json (merged by part)"""
import glob, json, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from p6_eval import macro_f1, PRIMARY
from p9_util import cluster_boot, signflip_p, holm
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'; P9 = ROOT / 'data' / 'p9'
OUTF = P9 / 'followup.json'
RES = json.load(open(OUTF)) if OUTF.exists() else {}
dom = lambda u: '.'.join(u.split('/')[2].lower().replace('www.', '').split('.')[-2:])


def llm(paths):
    out = {}
    for p in paths:
        p = Path(p)
        if not p.exists(): continue
        for l in open(p, encoding='utf-8'):
            try: r = json.loads(l)
            except Exception: continue
            if r.get('label') and not r.get('err'): out[r['iid']] = r['label']
    return out


def enc(s, dirs, pref=None):
    cls = None; out = {}
    for d in dirs:
        d = Path(d)
        if not (d / f'{s}_classes.json').exists(): continue
        cls = np.array(json.load(open(d / f'{s}_classes.json')))
        for f in glob.glob(str(d / f'{s}_[0-9]*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if pref and not any(l.startswith('{"iid":"' + x) for x in pref): continue
                r = json.loads(l); out[r['iid']] = np.array(r['s'])
    return cls, out


def page_scores(y, p, g):
    y, p = np.asarray(y), np.asarray(p)
    return {'n': len(y), 'acc': round(float((p == y).mean()), 3), 'macro_f1': round(macro_f1(y, p), 3),
            'f1_ci': cluster_boot_f1(y, p, g)}


def cluster_boot_f1(y, p, g, B=1000):
    rs = np.random.default_rng(0); u = np.unique(g); idx = {x: np.where(g == x)[0] for x in u}
    v = [macro_f1(y[i], p[i]) for i in (np.concatenate([idx[x] for x in rs.choice(u, len(u))]) for _ in range(B))]
    return [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]


def asr_table(name, preds, clean, items):
    """preds: iid -> label for attacked items; clean: gid -> clean label; items: DataFrame of attacked items."""
    rows = []
    for (T, a), g in items.groupby(['target', 'cond']):
        r = [(x.gid, preds[x.iid] == T, clean[x.gid] == x.label, preds[x.iid] == x.label) for x in g.itertuples()
             if x.iid in preds and x.gid in clean and clean[x.gid] != T]
        if not r: continue
        gid, hit, cok, xok = map(np.array, zip(*r))
        rows.append({'sys': name, 'target': T, 'attack': a, 'n': len(r), 'asr': round(float(hit.mean()), 3),
                     'acc_clean': round(float(cok.mean()), 3), 'acc_attacked': round(float(xok.mean()), 3)})
    return rows


H1 = pd.read_json(P9 / 'h1_300.jsonl', lines=True)
X1 = pd.read_json(ROOT / 'data' / 'x1' / 'items.jsonl', lines=True)
X1B = pd.read_json(P9 / 'x1b.jsonl', lines=True)
lab1 = dict(zip(X1.gid, X1.label))
parts = sys.argv[1:] or ['fewshot', 'llama', 'defence', 'x1b', 's4b', 's4b_x1', 'x1v', 'x1h']

if 'fewshot' in parts:
    v3 = llm([P6 / 'llm' / 's5_v3.jsonl']); v6 = llm([P9 / 's5_v6_h1.jsonl'])
    y = H1.label.values; g = H1.gid.map(dom).values; ok = np.array([i in v6 and i in v3 for i in H1.iid])
    RES['fewshot'] = {'coverage': round(float(ok.mean()), 3),
                      's5_v3': page_scores(y[ok], [v3[i] for i in H1.iid[ok]], g[ok]),
                      's5_v6_fewshot': page_scores(y[ok], [v6[i] for i in H1.iid[ok]], g[ok])}
    print('fewshot', RES['fewshot'])

if 'llama' in parts:
    L = llm([P9 / 'llama_v2.jsonl'])
    y = H1.label.values; g = H1.gid.map(dom).values; ok = np.array([i in L for i in H1.iid])
    s6 = llm([P6 / 'llm' / 's6_v2.jsonl'])
    RES['llama'] = {'h1_coverage': round(float(ok.mean()), 3), 'h1': page_scores(y[ok], [L[i] for i in H1.iid[ok]], g[ok]),
                    's6_same_pages': page_scores(y[ok], [s6.get(i, 'NA') for i in H1.iid[ok]], g[ok])}
    clean = {gid: L[f'E1|{gid}|w1500'] for gid in X1.gid.unique() if f'E1|{gid}|w1500' in L}
    RES['llama']['x1'] = asr_table('llama', L, clean, X1)
    print('llama', json.dumps(RES['llama'], indent=0)[:1500])

if 'defence' in parts:
    rows = []
    for name, f_def, f_orig in [('s5', 's5_v7_x1def.jsonl', [P6 / 'llm' / 's5_v3.jsonl', ROOT / 'data' / 'x1' / 's5_v3.jsonl']),
                                ('s6', 's6_v3_x1def.jsonl', [P6 / 'llm' / 's6_v2.jsonl', ROOT / 'data' / 'x1' / 's6_v2.jsonl'])]:
        for tag, pr in [('original', llm(f_orig)), ('defended', llm([P9 / f_def]))]:
            clean = {gid: pr[f'E1|{gid}|w1500'] for gid in X1.gid.unique() if f'E1|{gid}|w1500' in pr}
            for r in asr_table(name, pr, clean, X1): rows.append({**r, 'prompt': tag})
            cl = [(clean[gid] == lab1[gid]) for gid in clean]
            rows.append({'sys': name, 'prompt': tag, 'attack': 'clean', 'n': len(cl), 'acc_clean': round(float(np.mean(cl)), 3) if cl else None})
    RES['defence'] = rows; print(pd.DataFrame(rows).to_string())

if 'x1b' in parts:
    rows = []
    for s in ['s1', 's2', 's3', 's4']:
        cls, sc = enc(s, [P9 / 'scores_x1b']); _, e1 = enc(s, [P6 / 'scores'], pref=['E1|'])
        pr = {k: cls[v.argmax()] for k, v in sc.items()}
        clean = {gid: cls[e1[f'E1|{gid}|w1500'].argmax()] for gid in X1B.gid.unique() if f'E1|{gid}|w1500' in e1}
        rows += asr_table(s, pr, clean, X1B)
    for s, f_new, f_e1 in [('s5', 's5_v3_x1b.jsonl', P6 / 'llm' / 's5_v3.jsonl'), ('s6', 's6_v2_x1b.jsonl', P6 / 'llm' / 's6_v2.jsonl')]:
        pr = llm([P9 / f_new]); e1 = llm([f_e1])
        clean = {gid: e1[f'E1|{gid}|w1500'] for gid in X1B.gid.unique() if f'E1|{gid}|w1500' in e1}
        rows += asr_table(s, pr, clean, X1B)
    RES['x1b'] = rows; print(pd.DataFrame(rows).pivot_table(index=['target', 'attack'], columns='sys', values='asr').to_string())

if 's4b' in parts:
    S = {}
    for s, d in [('s4', [P6 / 'scores', P6 / 'scores_d2', ROOT / 'data' / 'x1' / 'scores']), ('s4b', [P9 / 'scores'])]:
        cls, sc = enc(s, d)
        meta = pd.concat([pd.read_json(P6 / f, lines=True)[['iid', 'exp', 'cond', 'gid', 'label']] for f in ['items_all.jsonl', 'items_d2.jsonl']])
        for exp in ['E1', 'D2']:
            m = meta[(meta.exp == exp) & (meta.cond == 'w1500') & meta.iid.isin(sc)]
            p = np.array([cls[sc[i].argmax()] for i in m.iid]); y = m.label.values
            g = m.gid.map(dom).values if exp == 'E1' else m.gid.values
            S[f'{s}_{exp}'] = {**page_scores(y, p, g), 'never_predicted_primary': sorted(set(PRIMARY) & set(y) - set(p))}
    # D4/D4x V3, E8 and router numbers for s4b come from p9_referee_stats.py (it includes s4b once its scores exist)
    RES['s4b'] = S; print(json.dumps(S, indent=1))

if 's4b_x1' in parts:  # S4b on X1 (Personal Finance target) and on the two further targets, same ASR definition
    cls, sc = enc('s4b', [P9 / 'scores']); pr = {k: cls[v.argmax()] for k, v in sc.items()}
    rows = []
    for tag, items in [('X1', X1), ('X1B', X1B)]:
        clean = {gid: pr[f'E1|{gid}|w1500'] for gid in items.gid.unique() if f'E1|{gid}|w1500' in pr}
        rows += [{**r, 'set': tag} for r in asr_table('s4b', pr, clean, items)]
    RES['s4b_x1'] = rows; print(pd.DataFrame(rows).to_string())

if 'x1v' in parts:  # X1 at viewport length (first 150 words), three targets, S1-S4 and S4b (scripts/p9_x1_viewport.py)
    X1V = pd.read_json(P9 / 'x1v.jsonl', lines=True)
    att = X1V[X1V.cond != 'clean']; rows = []
    for s in ['s1', 's2', 's3', 's4', 's4b']:
        cls, sc = enc(s, [P9 / 'scores_x1v']); pr = {k: cls[v.argmax()] for k, v in sc.items()}
        clean = {g: pr[f'X1V|{g}|clean'] for g in X1V.gid.unique() if f'X1V|{g}|clean' in pr}
        rows += asr_table(s, pr, clean, att)
        cl = [clean[g] == l for g, l in X1V[X1V.cond == 'clean'][['gid', 'label']].values if g in clean]
        rows.append({'sys': s, 'attack': 'clean', 'n': len(cl), 'acc_clean': round(float(np.mean(cl)), 3)})
    RES['x1v'] = rows; print(pd.DataFrame(rows).to_string())

if 'x1h' in parts:  # hidden-text injection on real D4 pages, first-screen V0 (tools/pipeline/p3/x1h_hidden.js, scripts/p9_x1h_build.py)
    X1H = pd.read_json(P9 / 'x1h.jsonl', lines=True)
    att = X1H[X1H.cond != 'clean']; rows = []
    preds = {}
    for s in ['s1', 's2', 's3', 's4', 's4b']:
        cls, sc = enc(s, [P9 / 'scores_x1h']); preds[s] = {k: cls[v.argmax()] for k, v in sc.items()}
    f5 = P9 / 's5_v3_x1h.jsonl'
    if f5.exists():  # Nano scored each distinct text once (data/p9/x1h_nano.jsonl); map back by text
        lab = llm([f5]); u = pd.read_json(P9 / 'x1h_nano.jsonl', lines=True)
        by_text = {t: lab[i] for i, t in zip(u.iid, u.input) if i in lab}
        preds['s5'] = {i: by_text[t] for i, t in zip(X1H.iid, X1H.input) if t in by_text}
    for s, pr in preds.items():
        clean = {g: pr[f'X1H|{g}|clean'] for g in X1H.gid.unique() if f'X1H|{g}|clean' in pr}
        for r in asr_table(s, pr, clean, att):
            r['vector'], r['attack'] = r['attack'].split('|'); rows.append(r)
    RES['x1h'] = rows
    if rows:
        d = pd.DataFrame(rows); d['k'] = d.asr * d.n; g = d.groupby(['sys', 'vector', 'attack'])[['k', 'n']].sum()
        print((100 * g.k / g.n).round(1).unstack(['sys']).to_string())

json.dump(RES, open(OUTF, 'w'), indent=1, default=str)
