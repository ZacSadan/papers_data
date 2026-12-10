"""Headline analysis: how often is the current view classified differently from the full page (crawler view),
and when they differ, which one matches the in-view ground truth?
In-view = v0_all (all visible text; v0_read also reported), crawler = full_all (whole page, same classifier).
Out: data/p6/disagree.csv"""
import glob, json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P6 = ROOT / 'data' / 'p6'
meta = pd.read_json(P6 / 'items_all.jsonl', lines=True)[['iid', 'exp', 'cond', 'gid', 'set', 'label']]
meta = meta[meta.exp.isin(['D3', 'D3P', 'D4', 'D4P', 'D4X', 'D4XP']) & meta.set.isin(['test', 'd4', 'd4x'])]
res = []
srcs = {s: glob.glob(str(P6 / 'scores' / f'{s}_[0-9]*.jsonl')) for s in ['s1', 's2', 's3', 's4']}
srcs.update({Path(f).stem: [f] for f in glob.glob(str(P6 / 'llm' / '*.jsonl'))})
for s, fs in srcs.items():
    rows = [json.loads(l) for f in fs for l in open(f, encoding='utf-8') if l.strip()]
    if not rows:
        continue
    p = pd.DataFrame(rows)
    if 'err' in p:
        p = p[~p.err.fillna('').astype(str).str.startswith('driver:')]
    p = p.drop_duplicates('iid', keep='last')[['iid', 'label']].rename(columns={'label': 'pred'})
    m = meta.merge(p, on='iid')
    for exp in ['D3', 'D4', 'D4X']:
        page_cond = 'full_read_w1500' if s.startswith('s5') or s.startswith('s6') else 'full_all'
        pg = m[(m.exp == exp + 'P') & (m.cond == page_cond)][['gid', 'pred']].rename(columns={'gid': 'pk', 'pred': 'crawler'})
        for vc in ['v0_all', 'v0_read']:
            v = m[(m.exp == exp) & (m.cond == vc)].copy()
            if v.empty:
                continue
            v['pk'] = v.gid.str.split('#').str[0]
            x = v.merge(pg, on='pk')
            if x.empty:
                continue
            d = x[x.pred != x.crawler]
            pages = x.groupby('pk').apply(lambda g: (g.pred != g.crawler).any())
            res.append(dict(sys=s, exp=exp, inview=vc, crawler=page_cond, viewports=len(x), pages=x.pk.nunique(),
                            differ_pct=round(100 * len(d) / len(x), 1), pages_with_differing_view_pct=round(100 * pages.mean(), 1),
                            when_differ_inview_right_pct=round(100 * (d.pred == d.label).mean(), 1) if len(d) else None,
                            when_differ_crawler_right_pct=round(100 * (d.crawler == d.label).mean(), 1) if len(d) else None,
                            acc_inview=round((x.pred == x.label).mean(), 3), acc_crawler=round((x.crawler == x.label).mean(), 3)))
r = pd.DataFrame(res).sort_values(['exp', 'inview', 'sys'])
r.to_csv(P6 / 'disagree.csv', index=False)
print(r.to_string(index=False))
