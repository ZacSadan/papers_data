"""Referee check (README 25.19, codex1 major 5): cross-domain syndication and near-duplicates between D1-train and D1-test/val, and D2.

For each evaluation page: share of its word 8-gram shingles that also occur in some D1-train page. A page is a near-duplicate
if >= 50% of its shingles occur in training. Also: exact title matches across splits, and HuffPost/AOL-group domains in D1.
Usage: python scripts/p9_leakage.py  -> prints, writes data/p9/leakage.json
"""
import json, re, hashlib
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data' / 'p9'; OUT.mkdir(parents=True, exist_ok=True)
K = 8


def shingles(t):
    w = re.findall(r'\w+', str(t).lower())
    if len(w) < K: return np.zeros(0, dtype=np.uint64)
    return np.unique(np.array([int.from_bytes(hashlib.blake2b(' '.join(w[i:i + K]).encode(), digest_size=8).digest(), 'little')
                               for i in range(len(w) - K + 1)], dtype=np.uint64))


d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet', columns=['url', 'domain', 'title', 'text', 'split', 'label'])
d2 = pd.read_parquet(ROOT / 'data' / 'd2' / 'd2.parquet')
tcol = 'text' if 'text' in d2 else [c for c in d2.columns if 'text' in c][0]
tr = d1[d1.split == 'train']
train_sh = np.unique(np.concatenate([shingles(t) for t in tr.text]))
print('train shingles', len(train_sh))
S = {}
for name, df, col in [('d1_test', d1[d1.split == 'test'], 'text'), ('d1_val', d1[d1.split == 'val'], 'text'), ('d2', d2, tcol)]:
    frac = []
    for t in df[col]:
        s = shingles(t)
        if not len(s): frac.append(0.0); continue
        j = np.minimum(np.searchsorted(train_sh, s), len(train_sh) - 1)  # train_sh is sorted (np.unique)
        frac.append(float((train_sh[j] == s).mean()))
    frac = np.array(frac)
    S[name] = {'n': len(df), 'near_dup_ge50': int((frac >= .5).sum()), 'near_dup_ge50_pct': round(100 * float((frac >= .5).mean()), 2),
               'overlap_ge20_pct': round(100 * float((frac >= .2).mean()), 2), 'mean_overlap': round(float(frac.mean()), 4)}
    if 'title' in df:
        tt = set(tr.title.str.strip().str.lower()); S[name]['title_in_train'] = int(df.title.str.strip().str.lower().isin(tt).sum())
    print(name, S[name])
pat = re.compile(r'huffpost|huffingtonpost|aol\.com|yahoo\.com')
S['d1_huffpost_group_domains'] = sorted(set(d for d in d1.domain if pat.search(str(d))))
S['d1_domains_by_split'] = {k: int(v) for k, v in d1.groupby('split').domain.nunique().items()}
json.dump(S, open(OUT / 'leakage.json', 'w'), indent=1)
print(json.dumps(S, indent=1))
