"""Referee-driven re-analysis from existing outputs (README 25.19). No new model or judge calls.

1. D4/D4x (tab:crawler): V3 vs crawler with DOMAIN-level inference: cluster bootstrap over domains and a paired sign-flip
   permutation test over domains (exact when <= 16 domains); leave-one-domain-out gains on D4x.
2. Slot look-ahead (claude1 M9): lazy-loaded slots are auctioned about one screen before they enter view. Label computed
   at view k vs the gold label of view k+2 (one screen ahead; views are sampled every half screen) and k+4 (two screens).
3. E8: screen != page rate for each judge, without Other, confident only, on the two judges' consensus labels and across
   judges (noise floor); real-time gains with domain sign-flip p values (one rendering per domain), Holm over all
   system x judge comparisons; gains against the consensus reference.
4. E7 router with the crawler label of the matching model in each branch; X1 denominators; H1 matched-subset table.
Usage: python scripts/p9_referee_stats.py -> prints, writes data/p9/referee_stats.json
"""
import glob, json, sys, hashlib, itertools
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from p6_eval import macro_f1
ROOT = Path(__file__).resolve().parents[1]; P6 = ROOT / 'data' / 'p6'; OUT = ROOT / 'data' / 'p9'; OUT.mkdir(exist_ok=True)
E8 = ROOT / 'data' / 'e8'
RES = {}
rng0 = np.random.default_rng(0)


def cluster_boot(diff, cl, B=2000, seed=0):
    rs = np.random.default_rng(seed); u = np.unique(cl); idx = {g: np.where(cl == g)[0] for g in u}
    bs = [diff[np.concatenate([idx[g] for g in rs.choice(u, len(u))])].mean() for _ in range(B)]
    return [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]


def signflip_p(diff, cl, B=20000, seed=0):
    """paired permutation test over clusters: H0 = the sign of each cluster's summed difference is exchangeable."""
    u = np.unique(cl); D = np.array([diff[cl == g].sum() for g in u]); T = abs(D.sum())
    if len(u) <= 16:
        sims = np.array([abs((np.array(s) * D).sum()) for s in itertools.product([-1, 1], repeat=len(u))])
    else:
        rs = np.random.default_rng(seed); sims = np.abs((rs.choice([-1, 1], size=(B, len(u))) * D).sum(1))
    return float(np.mean(sims >= T - 1e-12))


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); k = len(ps); adj = np.empty(k); run = 0
    for r, i in enumerate(o): run = max(run, min(1, (k - r) * ps[i])); adj[i] = run
    return adj


# ------------------------------------------------------------------ 1/2. D4, D4x
meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)[['iid', 'exp', 'cond', 'gid', 'label']]
meta = meta[meta.exp.isin(['D4', 'D4P', 'D4X', 'D4XP'])]
jobs = {}
for t in ['d4', 'd4x']:
    for l in open(ROOT / 'data' / 'p3' / f'{t}_jobs.jsonl', encoding='utf-8'):
        j = json.loads(l); u = next(iter(j['labels']), '') if j.get('labels') else ''
        jobs[j['id']] = u.split('/')[2].replace('www.', '') if u.count('/') >= 2 else j['id']
LAMS = np.round(np.arange(0, 1.01, 0.05), 2)
d4rows, lodo, ahead = [], [], []
for s in ['s1', 's2', 's3', 's4']:
    cls = np.array(json.load(open(P6 / 'scores' / f'{s}_classes.json')))
    sc = {}
    for f in glob.glob(str(P6 / 'scores' / f'{s}_[0-9]*.jsonl')):
        for l in open(f, encoding='utf-8'):
            if l.startswith('{"iid":"D4'):
                r = json.loads(l); sc[r['iid']] = np.array(r['s'])
    m = meta[meta.iid.isin(sc)]
    data = {}
    for exp in ['D4', 'D4X']:
        v = m[(m.exp == exp) & (m.cond == 'v0_all')].copy(); v['pk'] = v.gid.str.split('#').str[0]
        pg = {r.gid: sc[r.iid] for r in m[(m.exp == exp + 'P') & (m.cond == 'full_all')].itertuples()}
        v = v[v.pk.isin(pg)]
        V = np.stack([sc[i] for i in v.iid]); Pg = np.stack([pg[k] for k in v.pk])
        maj = v.groupby('pk').label.agg(lambda x: x.value_counts().index[0])
        v['shift'] = v.label.values != maj.loc[v.pk].values
        v['dom'] = v.pk.str.split('@').str[0].map(jobs); v['k'] = v.gid.str.split('#').str[1].astype(int)
        data[exp] = (v.reset_index(drop=True), V, Pg)
    pred = lambda V, Pg, lam: cls[np.argmax(lam * Pg + (1 - lam) * V, 1)]
    v, V, Pg = data['D4']
    fold = v.dom.map(lambda d: int(hashlib.md5(d.encode()).hexdigest(), 16) % 2).values
    preds = np.empty(len(v), dtype=object)
    for f in [0, 1]:
        tr, te = fold != f, fold == f
        best = max(LAMS, key=lambda l: macro_f1(v.label.values[tr], pred(V[tr], Pg[tr], l)))
        preds[te] = pred(V[te], Pg[te], best)
    lam_all = max(LAMS, key=lambda l: macro_f1(v.label.values, pred(V, Pg, l)))
    for exp in data:
        vv, VV, PP = data[exp]
        mix = preds if exp == 'D4' else pred(VV, PP, lam_all)
        y = vv.label.values; crawl = pred(VV, PP, 1.0); view = pred(VV, PP, 0.0); dom = vv.dom.values
        for name, p in [('v3', mix), ('v0', view)]:
            diff = (p == y).astype(float) - (crawl == y)
            d4rows.append(dict(sys=s, exp=exp, input=name, n=len(vv), n_domains=int(len(np.unique(dom))), n_pages=int(vv.pk.nunique()),
                               acc=round(float((p == y).mean()), 3), acc_crawler=round(float((crawl == y).mean()), 3),
                               gain=round(float(diff.mean()), 3), ci_domain=cluster_boot(diff, dom), p_domain=signflip_p(diff, dom)))
        if exp == 'D4X':
            diff = (mix == y).astype(float) - (crawl == y)
            for d in np.unique(dom):
                k = dom != d
                lodo.append(dict(sys=s, left_out=d, n_left_out=int((~k).sum()), gain=round(float(diff[k].mean()), 3)))
        # slot look-ahead: label at view k used for the slot that will be in view at k+L
        lab = {(p, k): (yy, c, mm) for p, k, yy, c, mm in zip(vv.pk, vv.k, y, crawl, mix)}
        for L in [2, 4]:
            a_c = a_now = a_ideal = n = 0
            for (p, k), (yy, c, mm) in lab.items():
                if (p, k + L) in lab:
                    yt, ct, mt = lab[(p, k + L)]; n += 1
                    a_c += ct == yt; a_now += mm == yt; a_ideal += mt == yt
            ahead.append(dict(sys=s, exp=exp, lead_screens=L / 2, n=n, crawler=round(a_c / n, 3), v3_at_bid_time=round(a_now / n, 3),
                              v3_when_in_view=round(a_ideal / n, 3)))
D4T = pd.DataFrame(d4rows); D4T['p_holm'] = np.nan
for e in ['D4', 'D4X']:
    mm = (D4T.exp == e) & (D4T.input == 'v3'); D4T.loc[mm, 'p_holm'] = holm(D4T.loc[mm, 'p_domain'])
print(D4T.to_string(index=False)); RES['d4_domain_inference'] = D4T.to_dict('records')
L = pd.DataFrame(lodo); print(L.groupby('sys').gain.agg(['min', 'max', 'mean']).round(3).to_string())
RES['d4x_lodo'] = L.groupby('sys').gain.agg(['min', 'max']).round(3).reset_index().to_dict('records')
A = pd.DataFrame(ahead); print(A.to_string(index=False)); RES['slot_lookahead'] = A.to_dict('records')

# ------------------------------------------------------------------ 3. E8
from p8_e8_cc import load_scores, load_s5, CATS
keys, lab = [], {}
for ri, D in enumerate([E8 / 'cc', E8 / 'cc2']):
    k = pd.read_json(D / 'key.jsonl', lines=True); k['bid'] = f'r{ri + 1}-' + k.bid.astype(str); keys.append(k)
    for j, col in [('out', 'j1'), ('out_codex_full', 'j2')]:
        for f in glob.glob(str(D / j / 'batch_*.json')):
            for r in json.load(open(f, encoding='utf-8')):
                c = r['category'] if r['category'] in CATS else 'Other'
                lab.setdefault(f'r{ri + 1}-' + r['bid'], {}).update({col: c, col + 'c': float(r.get('confidence', np.nan))})
key = pd.concat(keys, ignore_index=True)
for c in ['j1', 'j1c', 'j2', 'j2c']: key[c] = key.bid.map(lambda b: lab.get(b, {}).get(c))
Aall = key[key.part == 'A']; pg = Aall[Aall.unit == 'page'].set_index('gid')
v = Aall[Aall.unit == 'view'].copy(); v['pk'] = v.gid.str.split('#').str[0]
for c in ['j1', 'j1c', 'j2', 'j2c']: v['p' + c] = v.pk.map(pg[c])
v = v.dropna(subset=['j1', 'j2', 'pj1', 'pj2']).reset_index(drop=True)
cl = v.dom.values
rate = lambda m: [round(float(m.mean()), 3), cluster_boot(m.astype(float), cl[:len(m)] if len(m) == len(v) else None)] if len(m) == len(v) else round(float(m.mean()), 3)
E = {'n_views': len(v), 'n_renderings': int(v.pk.nunique()), 'n_domains': int(v.dom.nunique())}
for j in ['j1', 'j2']:
    d = (v[j] != v['p' + j]).values
    no = ((v[j] != 'Other') & (v['p' + j] != 'Other')).values
    conf = ((v[j + 'c'] >= .7) & (v['p' + j + 'c'] >= .7)).values
    E[j] = {'view_ne_page': [round(float(d.mean()), 3), cluster_boot(d.astype(float), cl)],
            'other_view_share': round(float((v[j] == 'Other').mean()), 3),
            'excl_other': [round(float(d[no].mean()), 3), int(no.sum())],
            'both_confident': [round(float(d[conf].mean()), 3), int(conf.sum())],
            'both_confident_excl_other': [round(float(d[conf & no].mean()), 3), int((conf & no).sum())]}
# consensus: both judges agree on the view label and on the page label
cons = ((v.j1 == v.j2) & (v.pj1 == v.pj2)).values
dc = (v.j1 != v.pj1).values
E['consensus'] = {'n': int(cons.sum()), 'share_of_views': round(float(cons.mean()), 3),
                  'view_ne_page': [round(float(dc[cons].mean()), 3), cluster_boot(dc[cons].astype(float), cl[cons])],
                  'view_ne_page_excl_other': round(float(dc[cons & (v.j1 != 'Other').values & (v.pj1 != 'Other').values].mean()), 3)}
# noise floor: how often do two judges disagree on the SAME text?
E['inter_judge_disagree_view'] = round(float((v.j1 != v.j2).mean()), 3)
E['inter_judge_disagree_page'] = round(float((pg.j1 != pg.j2).dropna().mean()), 3)
E['cross_j1view_j2page'] = round(float((v.j1 != v.pj2).mean()), 3)
E['cross_j2view_j1page'] = round(float((v.j2 != v.pj1).mean()), 3)
# rate among views whose page both judges label confidently (>=0.7) and identically = clearly single-topic page
sp = ((v.pj1 == v.pj2) & (v.pj1c >= .7) & (v.pj2c >= .7)).values
E['single_topic_pages_both_judges'] = [round(float(dc[sp].mean()), 3), int(sp.sum())]
print(json.dumps(E, indent=1))
# systems
sc = load_scores(E8 / 'cc' / 'scores', 'E8')
s2_ = load_scores(E8 / 'cc2' / 'scores', 'E8')
for s in sc: sc[s][1].update(s2_[s][1])
lam = {r.sys: float(r.lam) for r in pd.read_csv(P6 / 'mix_v0_all.csv').itertuples() if r.exp == 'D4X'}
sysp = {}
for s, (cls, M) in sc.items():
    Vv = np.stack([M[f'E8|{x}|v0_all'] for x in v.gid]); Pp = np.stack([M[f'E8P|{p}|full_all'] for p in v.pk])
    sysp[s] = (cls[Pp.argmax(1)], cls[(lam[s] * Pp + (1 - lam[s]) * Vv).argmax(1)], 'V3')
s5 = load_s5([E8 / 'cc' / 's5_v3.jsonl', E8 / 'cc2' / 's5_v3.jsonl'], 'E8')
sysp['s5'] = (np.array([s5[f'E8P|{p}|full_all'] for p in v.pk]), np.array([s5[f'E8|{x}|v0_all'] for x in v.gid]), 'V0')
rows = []
for refname, y, m in [('judge1', v.j1.values, np.ones(len(v), bool)), ('judge2', v.j2.values, np.ones(len(v), bool)),
                      ('consensus', v.j1.values, (v.j1 == v.j2).values)]:
    for s, (crawl, rt, kind) in sysp.items():
        diff = ((rt == y).astype(float) - (crawl == y))[m]
        rows.append(dict(ref=refname, sys=s, input=kind, n=int(m.sum()), agree_rt=round(float((rt == y)[m].mean()), 3),
                         agree_crawler=round(float((crawl == y)[m].mean()), 3), gain=round(float(diff.mean()), 3),
                         ci_domain=cluster_boot(diff, cl[m]), p_domain=signflip_p(diff, cl[m])))
T = pd.DataFrame(rows)
mj = T.ref.isin(['judge1', 'judge2']); T.loc[mj, 'p_holm_10'] = holm(T.loc[mj, 'p_domain'])
print(T.to_string(index=False))
E['systems'] = T.to_dict('records'); RES['e8'] = E

# ------------------------------------------------------------------ 4. E7 with matching crawler, X1 denominators, H1 subset
mix = {(r.sys, r.exp): r for r in pd.read_csv(P6 / 'mix_v0_all.csv').itertuples()}
e8s = {r['sys']: r for r in T[T.ref == 'judge1'].to_dict('records')}
e8s2 = {r['sys']: r for r in T[T.ref == 'judge2'].to_dict('records')}
scen = {'few': .85, 'mid': .70, 'many': .55}  # share of page views on the S2 branch (server branch 1-3% ignored here)
RES['e7'] = []
for nm, w in scen.items():
    RES['e7'].append(dict(scenario=nm, s2_share=w,
                          router_d4=round(w * mix[('s2', 'D4')].acc_mix + (1 - w) * mix[('s4', 'D4')].acc_mix, 3),
                          crawler_d4_matched=round(w * mix[('s2', 'D4')].acc_crawler + (1 - w) * mix[('s4', 'D4')].acc_crawler, 3),
                          router_e8_j1=round(w * e8s['s2']['agree_rt'] + (1 - w) * e8s['s4']['agree_rt'], 3),
                          crawler_e8_j1=round(w * e8s['s2']['agree_crawler'] + (1 - w) * e8s['s4']['agree_crawler'], 3),
                          router_e8_j2=round(w * e8s2['s2']['agree_rt'] + (1 - w) * e8s2['s4']['agree_rt'], 3),
                          crawler_e8_j2=round(w * e8s2['s2']['agree_crawler'] + (1 - w) * e8s2['s4']['agree_crawler'], 3)))
print(pd.DataFrame(RES['e7']).to_string(index=False))
x1 = pd.read_csv(ROOT / 'data' / 'x1' / 'x1.csv'); RES['x1_denominators'] = x1.groupby('sys').n.agg(['min', 'max']).reset_index().to_dict('records')
print(x1[['sys', 'attack', 'n', 'asr', 'acc_clean', 'acc_attacked']].to_string(index=False))
RES['h1_subset'] = json.load(open(E8 / 'cc' / 'summary.json'))['C_h1']
print(pd.DataFrame(RES['h1_subset'])[['sys', 'acc', 'macro_f1']].to_string(index=False))
json.dump(RES, open(OUT / 'referee_stats.json', 'w'), indent=1, default=str)
