"""E8 inside Claude Code (no API): an independent LLM judge (Claude subagents) labels viewport texts and full-page texts blind.

Plan: README section 24.1 (approved by the author 2026-12-09). Stages:
  build  -> data/e8/cc/key.jsonl (hidden mapping), data/e8/cc/batch_XX.txt (judge input, blind ids, shuffled),
            data/e8/cc/items_s14.jsonl (inputs for S1-S4 via tools/models/run_p6.mjs), data/e8/cc/items_s5.jsonl (S5 via run_llm.js)
  eval   -> data/e8/cc/summary.json, data/e8/cc/e8.csv (needs data/e8/cc/out/batch_XX.json from the judges)
Parts:
  A  confirmatory headline: 60 never-analysed D4x homepage renderings (one per domain, 30 desktop / 30 mobile),
     up to 10 viewports each with >= 30 visible words (v0_all) + the full page text (full_all) = crawler input.
  B  judge validation: 120 D3-test viewports (labels known by construction).
  C  cloud reference for H1 (replaces S7): 300 D1-test pages (w1500, the same input as E1), gold labels.
A page's own text and its viewports never share a batch (page texts and view texts go to separate batches).
"""
import json, random, sys, glob, hashlib
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from iab_map import RULES
from p4_s12_train import page_input

import os
JOUT = os.environ.get('E8_JUDGE_DIR', 'out')  # 'out' = Claude judge; 'out_codex_full' = second judge (Codex)
JSUF = '' if JOUT == 'out' else '_' + JOUT
OUT = ROOT / 'data' / 'e8' / 'cc'; (OUT / 'out').mkdir(parents=True, exist_ok=True)
CATS = list(RULES) + ['Other']
R = random.Random(98)


def words(t, n):
    return ' '.join(str(t or '').split()[:n])


def wrap(t, n=60):
    w = t.split()
    return '\n'.join(' '.join(w[i:i + n]) for i in range(0, len(w), n)) or '(no text)'


def build():
    items = []
    # ---- Part A
    used = set()
    for ch in pd.read_json(ROOT / 'data' / 'p6' / 'items_all.jsonl', lines=True, chunksize=100000):
        used |= set(ch[ch.exp.isin(['D4X', 'D4XP'])].gid.str.split('@').str[0])
    meta = pd.read_json(ROOT / 'data' / 'p3' / 'd4x_pages.jsonl', lines=True)
    dom = {f'd4x_{p:04d}': d for p, d in zip(meta.pid, meta.domain)}
    pages = {}
    for l in open(ROOT / 'data' / 'p3' / 'd4xr_pages.jsonl', encoding='utf-8'):
        p = json.loads(l); pages[(p['id'], p['vw'])] = p
    v = pd.read_parquet(ROOT / 'data' / 'p3' / 'd4xr_viewports.parquet')
    v = v[~v.id.isin(used)]
    v['nw'] = v.texts.map(lambda t: len((t.get('v0_all') or '').split()))
    v = v[v.nw >= 30]
    cnt = v.groupby(['id', 'vw']).size()
    ok = cnt[cnt >= 4].reset_index()
    ok = ok[ok.apply(lambda r: len(str(pages[(r.id, r.vw)]['full'].get('all') or '').split()) >= 100, axis=1)]
    ids = sorted(ok.id.unique()); R.shuffle(ids)
    pick, seen = [], set()
    for want in [1366, 390] * 400:
        for i in ids:
            d = dom.get(i, i)
            if d in seen or not ((ok.id == i) & (ok.vw == want)).any(): continue
            pick.append((i, want)); seen.add(d); break
        if len(pick) >= 60: break
    for i, vw in pick:
        vv = v[(v.id == i) & (v.vw == vw)].sort_values('k')
        sel = vv.iloc[np.unique(np.linspace(0, len(vv) - 1, min(10, len(vv))).round().astype(int))]
        p = pages[(i, vw)]; pk = f"{i}@{vw}x{p['vh']}"
        items.append({'part': 'A', 'unit': 'page', 'gid': pk, 'dom': dom.get(i, i), 'vw': vw, 'ref': None,
                      'text': words(page_input(p['title'], p['full'].get('all')), 2500)})
        for r in sel.itertuples():
            items.append({'part': 'A', 'unit': 'view', 'gid': f'{pk}#{r.k}', 'dom': dom.get(i, i), 'vw': vw, 'ref': None,
                          'text': words(r.texts['v0_all'], 800)})
    # ---- Part B
    d3 = pd.read_parquet(ROOT / 'data' / 'p3' / 'd3r_viewports.parquet')
    d3 = d3[(d3.set == 'test') & d3.valid & d3.label.isin(CATS)]
    d3 = d3[d3.texts.map(lambda t: len((t.get('v0_all') or '').split()) >= 30)].sample(120, random_state=98)
    for r in d3.itertuples():
        items.append({'part': 'B', 'unit': 'view', 'gid': f'{r.id}@{r.vw}x{r.vh}#{r.k}', 'dom': r.id, 'vw': int(r.vw),
                      'ref': r.label, 'text': words(r.texts['v0_all'], 800)})
    # ---- Part C: 300 D1-test pages, stratified (up to 9 per class, rest at random)
    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet'); d1 = d1[d1.split == 'test']
    s = d1.groupby('label', group_keys=False).apply(lambda g: g.sample(min(len(g), 9), random_state=98))
    s = d1.loc[s.index]  # newer pandas drops the grouping column inside apply; restore it (bug found 2026-12-09)
    s = pd.concat([s, d1.drop(s.index).sample(300 - len(s), random_state=98)])
    for r in s.itertuples():
        items.append({'part': 'C', 'unit': 'page', 'gid': r.url, 'dom': r.url.split('/')[2], 'vw': 0, 'ref': r.label,
                      'text': words(page_input(r.title, r.text), 1500)})
    # ---- blind ids, batches
    views = [x for x in items if x['unit'] == 'view']; pgs = [x for x in items if x['unit'] == 'page']
    R.shuffle(views); R.shuffle(pgs)
    batches = [views[i:i + 60] for i in range(0, len(views), 60)] + [pgs[i:i + 20] for i in range(0, len(pgs), 20)]
    R.shuffle(batches)
    key = []
    for b, its in enumerate(batches):
        with open(OUT / f'batch_{b:02d}.txt', 'w', encoding='utf-8') as f:
            f.write(f'BATCH {b:02d}: {len(its)} texts\n\n')
            for j, x in enumerate(its):
                x['bid'] = f'{b:02d}-{j:03d}'
                f.write(f"=== TEXT {x['bid']} ===\n{wrap(x['text'])}\n=== END {x['bid']} ===\n\n")
                key.append({k: x[k] for k in x if k != 'text'})
    with open(OUT / 'key.jsonl', 'w', encoding='utf-8') as f:
        for k in key: f.write(json.dumps(k) + '\n')
    # ---- S1-S5 inputs for part A (same conds as P6: v0_all for views, full_all for pages)
    with open(OUT / 'items_s14.jsonl', 'w', encoding='utf-8') as f, open(OUT / 'items_s5.jsonl', 'w', encoding='utf-8') as g:
        for x in items:
            if x['part'] != 'A': continue
            pid, vwh = x['gid'].split('#')[0].split('@')
            src = pages[(pid, x['vw'])]
            if x['unit'] == 'page':
                inp, iid = page_input(src['title'], src['full'].get('all')), f"E8P|{x['gid']}|full_all"
            else:
                k = int(x['gid'].split('#')[1])
                inp = v[(v.id == pid) & (v.vw == x['vw']) & (v.k == k)].iloc[0].texts['v0_all']; iid = f"E8|{x['gid']}|v0_all"
            row = {'iid': iid, 'exp': 'E8', 'gid': x['gid'], 'label': 'UNK', 'input': inp}
            f.write(json.dumps(row) + '\n')
            g.write(json.dumps({**row, 'input': words(inp, 1500)}) + '\n')
    print(len(items), 'items;', len(batches), 'batches;', pd.Series([x['part'] + x['unit'] for x in items]).value_counts().to_dict())
    print('part A renderings', len(pick), 'domains', len(seen))


def build2():
    """Round 2 (author 2026-12-09): A2 = 90 more unused D4x renderings (new domains, not in round 1);
    D = 300 D4 viewports with gold teaser labels (v0_all), to validate the D4 ground truth. Same frozen prompt."""
    O2 = ROOT / 'data' / 'e8' / 'cc2'; (O2 / 'out').mkdir(parents=True, exist_ok=True)
    R2 = random.Random(982)
    k1 = pd.read_json(OUT / 'key.jsonl', lines=True)
    seen = set(k1[k1.part == 'A'].dom)
    used = set()
    for ch in pd.read_json(ROOT / 'data' / 'p6' / 'items_all.jsonl', lines=True, chunksize=100000):
        used |= set(ch[ch.exp.isin(['D4X', 'D4XP'])].gid.str.split('@').str[0])
    meta = pd.read_json(ROOT / 'data' / 'p3' / 'd4x_pages.jsonl', lines=True)
    dom = {f'd4x_{p:04d}': d for p, d in zip(meta.pid, meta.domain)}
    pages = {}
    for l in open(ROOT / 'data' / 'p3' / 'd4xr_pages.jsonl', encoding='utf-8'):
        p = json.loads(l); pages[(p['id'], p['vw'])] = p
    v = pd.read_parquet(ROOT / 'data' / 'p3' / 'd4xr_viewports.parquet')
    v = v[~v.id.isin(used)]
    v['nw'] = v.texts.map(lambda t: len((t.get('v0_all') or '').split()))
    v = v[v.nw >= 30]
    cnt = v.groupby(['id', 'vw']).size(); ok = cnt[cnt >= 4].reset_index()
    ok = ok[ok.apply(lambda r: len(str(pages[(r.id, r.vw)]['full'].get('all') or '').split()) >= 100, axis=1)]
    ids = sorted(ok.id.unique()); R2.shuffle(ids)
    pick = []
    for want in [1366, 390] * 400:
        for i in ids:
            d = dom.get(i, i)
            if d in seen or not ((ok.id == i) & (ok.vw == want)).any(): continue
            pick.append((i, want)); seen.add(d); break
        if len(pick) >= 90: break
    items = []
    for i, vw in pick:
        vv = v[(v.id == i) & (v.vw == vw)].sort_values('k')
        sel = vv.iloc[np.unique(np.linspace(0, len(vv) - 1, min(10, len(vv))).round().astype(int))]
        p = pages[(i, vw)]; pk = f"{i}@{vw}x{p['vh']}"
        items.append({'part': 'A', 'unit': 'page', 'gid': pk, 'dom': dom.get(i, i), 'vw': vw, 'ref': None,
                      'text': words(page_input(p['title'], p['full'].get('all')), 2500), 'src': page_input(p['title'], p['full'].get('all'))})
        for r in sel.itertuples():
            items.append({'part': 'A', 'unit': 'view', 'gid': f'{pk}#{r.k}', 'dom': dom.get(i, i), 'vw': vw, 'ref': None,
                          'text': words(r.texts['v0_all'], 800), 'src': r.texts['v0_all']})
    # D: D4 gold viewports
    d4 = pd.read_parquet(ROOT / 'data' / 'p3' / 'd4r_viewports.parquet')
    d4 = d4[d4.valid & d4.label.isin(CATS)]
    d4 = d4[d4.texts.map(lambda t: len((t.get('v0_all') or '').split()) >= 30)].sample(300, random_state=982)
    for r in d4.itertuples():
        items.append({'part': 'D', 'unit': 'view', 'gid': f'{r.id}@{r.vw}x{r.vh}#{r.k}', 'dom': r.id, 'vw': int(r.vw),
                      'ref': r.label, 'text': words(r.texts['v0_all'], 800)})
    views = [x for x in items if x['unit'] == 'view']; pgs = [x for x in items if x['unit'] == 'page']
    R2.shuffle(views); R2.shuffle(pgs)
    batches = [views[i:i + 60] for i in range(0, len(views), 60)] + [pgs[i:i + 20] for i in range(0, len(pgs), 20)]
    R2.shuffle(batches)
    key = []
    for b, its in enumerate(batches):
        with open(O2 / f'batch_{b:02d}.txt', 'w', encoding='utf-8') as f:
            f.write(f'BATCH {b:02d}: {len(its)} texts\n\n')
            for j, x in enumerate(its):
                x['bid'] = f'{b:02d}-{j:03d}'
                f.write(f"=== TEXT {x['bid']} ===\n{wrap(x['text'])}\n=== END {x['bid']} ===\n\n")
                key.append({k: x[k] for k in x if k not in ('text', 'src')})
    with open(O2 / 'key.jsonl', 'w', encoding='utf-8') as f:
        for k in key: f.write(json.dumps(k) + '\n')
    with open(O2 / 'items_s14.jsonl', 'w', encoding='utf-8') as f, open(O2 / 'items_s5.jsonl', 'w', encoding='utf-8') as g:
        for x in items:
            if x['part'] != 'A': continue
            iid = f"E8P|{x['gid']}|full_all" if x['unit'] == 'page' else f"E8|{x['gid']}|v0_all"
            row = {'iid': iid, 'exp': 'E8', 'gid': x['gid'], 'label': 'UNK', 'input': x['src']}
            f.write(json.dumps(row) + '\n'); g.write(json.dumps({**row, 'input': words(x['src'], 1500)}) + '\n')
    print(len(items), 'items;', len(batches), 'batches;', pd.Series([x['part'] + x['unit'] for x in items]).value_counts().to_dict(), 'renderings', len(pick))


def boot_ci(groups, stat, B=2000, seed=1):
    """cluster bootstrap: groups = array of cluster ids per row, stat(idx) -> float"""
    rs = np.random.default_rng(seed); u = np.unique(groups); pos = {g: np.where(groups == g)[0] for g in u}
    vals = [stat(np.concatenate([pos[g] for g in rs.choice(u, len(u))])) for _ in range(B)]
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


def mcn(a, b):
    from scipy.stats import binomtest
    x, y = int(np.sum(a & ~b)), int(np.sum(~a & b))
    return x, y, float(binomtest(x, x + y).pvalue) if x + y else 1.0


def load_scores(d, pref, suffix=None):
    res = {}
    for s in ['s1', 's2', 's3', 's4']:
        cls = np.array(json.load(open(Path(d) / f'{s}_classes.json')))
        sc = {}
        for f in glob.glob(str(Path(d) / f'{s}_[0-9]*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if not l.startswith('{"iid":"' + pref): continue
                r = json.loads(l)
                if suffix and not r['iid'].endswith(suffix): continue
                sc[r['iid']] = np.array(r['s'])
        res[s] = (cls, sc)
    return res


def load_s5(paths, pref):
    out = {}
    for p in paths:
        if not Path(p).exists(): continue
        for l in open(p, encoding='utf-8'):
            if l.startswith('{"iid":"' + pref):
                r = json.loads(l)
                if r.get('label') and not r.get('err'): out[r['iid']] = r['label']
    return out


def evaluate():
    sys.path.insert(0, str(ROOT / 'scripts'))
    from p6_eval import macro_f1
    DIRS = [OUT] + ([ROOT / 'data' / 'e8' / 'cc2'] if (ROOT / 'data' / 'e8' / 'cc2' / 'key.jsonl').exists() else [])
    keys, lab = [], {}
    for ri, D in enumerate(DIRS):
        k = pd.read_json(D / 'key.jsonl', lines=True); k['round'] = ri + 1; k['bid'] = f'r{ri + 1}-' + k.bid.astype(str); keys.append(k)
        for f in sorted(glob.glob(str(D / JOUT / 'batch_*.json'))):
            for r in json.load(open(f, encoding='utf-8')):
                lab[f'r{ri + 1}-' + r['bid']] = (r['category'] if r['category'] in CATS else 'Other', float(r.get('confidence', np.nan)))
    key = pd.concat(keys, ignore_index=True)
    key['judge'] = key.bid.map(lambda b: lab.get(b, (None,))[0])
    key['conf'] = key.bid.map(lambda b: lab.get(b, (None, np.nan))[1])
    S = {'judged': int(key.judge.notna().sum()), 'items': len(key), 'judge': 'claude-opus-5-5 (Claude Code subagents)' if JOUT == 'out' else 'Codex (' + JOUT + ')'}
    # ---- Part A
    A = key[key.part == 'A']; pg = A[A.unit == 'page'].set_index('gid').judge
    v = A[(A.unit == 'view') & A.judge.notna()].copy(); v['pk'] = v.gid.str.split('#').str[0]
    v['jpage'] = v.pk.map(pg); v = v[v.jpage.notna()].reset_index(drop=True)
    g = v.pk.values
    d = (v.judge != v.jpage).values
    S['A_n_views'], S['A_n_renderings'] = len(v), int(v.pk.nunique())
    S['A_view_ne_page'] = [round(float(d.mean()), 3), boot_ci(g, lambda i: d[i].mean())]
    for vw, nm in [(1366, 'desktop'), (390, 'mobile')]:
        m = (v.vw == vw).values; S[f'A_view_ne_page_{nm}'] = [round(float(d[m].mean()), 3), int(m.sum())]
    vo = (v.judge != 'Other').values
    S['A_view_ne_page_excl_other'] = round(float(d[vo].mean()), 3)
    S['A_judge_other_share_view'] = round(float((~vo).mean()), 3)
    S['A_renderings_with_2plus_judge_cats'] = round(float(v.groupby('pk').judge.nunique().ge(2).mean()), 3)
    S['A_conf_view_mean'], S['A_conf_page_mean'] = round(float(v.conf.mean()), 3), round(float(A[A.unit == 'page'].conf.mean()), 3)
    lam = {r.sys: float(r.lam) for r in pd.read_csv(ROOT / 'data' / 'p6' / 'mix_v0_all.csv').itertuples() if r.exp == 'D4X'}
    sc = load_scores(OUT / 'scores', 'E8')
    for D in DIRS[1:]:
        s2 = load_scores(D / 'scores', 'E8')
        for s in sc: sc[s][1].update(s2[s][1])
    y = v.judge.values; rows = []
    for s, (cls, M) in sc.items():
        ok = [f'E8|{x}|v0_all' in M and f'E8P|{p}|full_all' in M for x, p in zip(v.gid, v.pk)]
        if not all(ok): print(s, 'missing scores', len(ok) - sum(ok)); continue
        V = np.stack([M[f'E8|{x}|v0_all'] for x in v.gid]); P = np.stack([M[f'E8P|{p}|full_all'] for p in v.pk])
        crawl, view, mix = cls[P.argmax(1)], cls[V.argmax(1)], cls[(lam[s] * P + (1 - lam[s]) * V).argmax(1)]
        rows.append((s, crawl, view, mix))
    s5 = load_s5([D / 's5_v3.jsonl' for D in DIRS], 'E8')
    if all(f'E8|{x}|v0_all' in s5 and f'E8P|{p}|full_all' in s5 for x, p in zip(v.gid, v.pk)):
        rows.append(('s5', np.array([s5[f'E8P|{p}|full_all'] for p in v.pk]), np.array([s5[f'E8|{x}|v0_all'] for x in v.gid]), None))
    else:
        print('s5 incomplete:', sum(f'E8|{x}|v0_all' in s5 for x in v.gid), '/', len(v))
    tab = []
    for s, crawl, view, mix in rows:
        r = {'sys': s, 'n': len(v), 'own_view_ne_crawler': round(float(np.mean(view != crawl)), 3)}
        for nm, p in [('crawler', crawl), ('view', view), ('v3', mix)]:
            if p is None: continue
            r[f'agree_{nm}'] = round(float(np.mean(p == y)), 3)
            r[f'agree_{nm}_shift'] = round(float(np.mean(p[d] == y[d])), 3)  # views whose judge label differs from judge(page)
        best = mix if mix is not None else view
        a, b = best == y, crawl == y
        r['gain_vs_crawler'] = round(float(a.mean() - b.mean()), 3)
        r['gain_ci'] = boot_ci(g, lambda i: a[i].mean() - b[i].mean())
        r['mcnemar_b_c'], r['mcnemar_p'] = mcn(a, b)[:2], mcn(a, b)[2]
        df = best != crawl
        r['when_differ_new_right_pct'] = round(100 * float(np.mean(a[df])), 1) if df.any() else None
        r['when_differ_crawler_right_pct'] = round(100 * float(np.mean(b[df])), 1) if df.any() else None
        tab.append(r)
    S['A_systems'] = tab
    S['A_by_round'] = {int(r): [round(float(d[(v['round'] == r).values].mean()), 3), int((v['round'] == r).sum())] for r in v['round'].unique()}
    cp = v.pk.map(A[A.unit == 'page'].set_index('gid').conf).values
    S['A_view_ne_page_mixed_pages'] = [round(float(d[cp < .7].mean()), 3), int((cp < .7).sum())]
    S['A_view_ne_page_single_topic_pages'] = [round(float(d[cp >= .7].mean()), 3), int((cp >= .7).sum())]
    S['A_view_ne_page_confident_views'] = round(float(d[(v.conf >= .7).values & vo].mean()), 3)
    # ---- Part D: D4 gold teaser labels vs judge(view)
    Dd = key[(key.part == 'D') & key.judge.notna()]
    if len(Dd):
        S['D_judge_vs_d4_gold'] = [round(float((Dd.judge == Dd.ref).mean()), 3), len(Dd)]
        S['D_judge_other_share'] = round(float((Dd.judge == 'Other').mean()), 3)
        S['D_judge_vs_d4_gold_conf07'] = round(float((Dd[Dd.conf >= .7].judge == Dd[Dd.conf >= .7].ref).mean()), 3)
        pr = Dd[Dd.judge != Dd.ref].groupby(['ref', 'judge']).size().sort_values(ascending=False).head(10)
        S['D_top_confusions'] = [f'{a} -> {b}: {n}' for (a, b), n in pr.items()]
    # ---- Part B
    B = key[(key.part == 'B') & key.judge.notna()]
    S['B_judge_acc_d3'] = [round(float((B.judge == B.ref).mean()), 3), len(B)]
    # ---- Part C (H1)
    C = key[(key.part == 'C') & key.judge.notna()].reset_index(drop=True)
    yc = C.ref.values; jc = C.judge.values
    preds = {'judge': jc}
    scE = load_scores(ROOT / 'data' / 'p6' / 'scores', 'E1', '|w1500')
    for s, (cls, M) in scE.items():
        preds[s] = np.array([cls[M[f'E1|{u}|w1500'].argmax()] if f'E1|{u}|w1500' in M else 'NA' for u in C.gid])
    s5e = load_s5([ROOT / 'data' / 'p6' / 'llm' / 's5_v3.jsonl'], 'E1')
    preds['s5'] = np.array([s5e.get(f'E1|{u}|w1500', 'NA') for u in C.gid])
    s6e = load_s5([ROOT / 'data' / 'p6' / 'llm' / 's6_v2.jsonl'], 'E1')
    if np.mean([f'E1|{u}|w1500' in s6e for u in C.gid]) > .95:
        preds['s6'] = np.array([s6e.get(f'E1|{u}|w1500', 'NA') for u in C.gid])
    gC = C.dom.values; tabC = []
    for s, p in preds.items():
        r = {'sys': s, 'n': len(C), 'coverage': round(float(np.mean(p != 'NA')), 3), 'acc': round(float(np.mean(p == yc)), 3),
             'macro_f1': round(macro_f1(yc, p), 3)}
        if s != 'judge':
            r['f1_gap_judge_minus_sys'] = round(macro_f1(yc, jc) - macro_f1(yc, p), 3)
            r['f1_gap_ci'] = boot_ci(gC, lambda i: macro_f1(yc[i], jc[i]) - macro_f1(yc[i], p[i]), B=1000)
            r['mcnemar_p'] = mcn(jc == yc, p == yc)[2]
        tabC.append(r)
    S['C_h1'] = tabC
    json.dump(S, open(OUT / f'summary{JSUF}.json', 'w'), indent=1, default=str)
    key.to_csv(OUT / f'e8_labels{JSUF}.csv', index=False)
    print(json.dumps(S, indent=1, default=str))


if __name__ == '__main__':
    {'build': build, 'build2': build2, 'eval': evaluate}[sys.argv[1]]()
