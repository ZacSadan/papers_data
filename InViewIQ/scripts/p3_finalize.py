"""P3 final step: apply the viewport labelling rule to the rendered D3/D4 viewports and write statistics.

Rule (fixed before any classifier is run on D3/D4):
  valid viewport  <=>  label not in {None, 'UNK'}  and  share >= RHO (0.5)  and  main-content area >= 10% of viewport
Outputs: data/p3/{d3,d4}_viewports.parquet (all viewports, with 'valid'), data/p3/p3_stats.json / .md
LLM subset: a fixed random 5,000 valid D3-test viewports (seed 20261208) for the slow systems (S5-S7); D4 in full.
"""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
P3 = ROOT / 'data' / 'p3'
RHO, MIN_MAIN = 0.5, 0.10


def load(prefix):
    v = pd.read_json(P3 / f'{prefix}_viewports.jsonl', lines=True)
    pg = pd.read_json(P3 / f'{prefix}_pages.jsonl', lines=True)
    v['valid'] = v.label.notna() & (v.label != 'UNK') & (v.share >= RHO) & (v.main_px >= MIN_MAIN * v.vp_px)
    for c in ['v0_read', 'v0_all', 'v1_read_d50']:
        v['w_' + c] = v.texts.map(lambda t: len(t[c].split()))
    return v, pg


def main():
    stats, md = {}, ['# P3 statistics', '']
    for prefix in ('d3r', 'd4r', 'd4xr'):
        if not (P3 / f'{prefix}_viewports.jsonl').exists():
            continue
        v, pg = load(prefix)
        if prefix == 'd3r':
            meta = pd.read_json(P3 / 'd3_meta.jsonl', lines=True)[['id', 'template']]
            v = v.merge(meta, on='id', how='left')
            sub = v[(v.set == 'test') & v.valid].sample(n=min(5000, int(((v.set == 'test') & v.valid).sum())), random_state=20261208)
            v['llm_subset'] = v.index.isin(sub.index)
        v.to_parquet(P3 / f'{prefix}_viewports.parquet', index=False)
        s = {'pages': int(len(pg)), 'page_errors': int(pg['error'].notna().sum()) if 'error' in pg else 0,
             'viewports': int(len(v)), 'valid': int(v.valid.sum()),
             'excluded': {'no_main_or_unlabelled': int((v.label.isna() | (v.label == 'UNK')).sum()),
                          'share_below_rho': int((v.label.notna() & (v.label != 'UNK') & (v.share < RHO)).sum()),
                          'main_below_10pct': int((v.main_px < MIN_MAIN * v.vp_px).sum())},
             'by_set_size': {f'{a}_{b}': int(n) for (a, b), n in v[v.valid].groupby(['set', 'vw']).size().items()},
             'labels_valid': {k: int(n) for k, n in v[v.valid].label.value_counts().items()},
             'median_words_v0_read': float(v[v.valid].w_v0_read.median()), 'median_words_v0_all': float(v[v.valid].w_v0_all.median()),
             'share_v0_read_empty': round(float((v[v.valid].w_v0_read == 0).mean()), 4),
             'readability_ok_pages': round(float(pg.readability_ok.mean()), 4) if 'readability_ok' in pg else None}
        if prefix == 'd3r':
            s['by_template'] = {k: int(n) for k, n in v[v.valid].groupby('template').size().items()}
            s['llm_subset'] = int(v.llm_subset.sum())
        stats[prefix] = s
        md += [f'## {prefix}', ''] + [f'- {k}: {val}' for k, val in s.items()] + ['']
    (P3 / 'p3_stats.json').write_text(json.dumps(stats, indent=1), encoding='utf-8')
    (P3 / 'p3_stats.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
