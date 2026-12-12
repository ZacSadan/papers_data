"""Paper figures/tables: (1) confusion matrix of S4 on D1-test (w1500), (2) E3 macro-F1 vs input length, (3) per-class counts,
(4) appendix mapping table (section-name patterns per IAB Tier-1 category). Outputs in files_for_journal/figures/."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]; F = ROOT / 'files_for_journal' / 'figures'; P6 = ROOT / 'data' / 'p6'
sys.path.insert(0, str(ROOT / 'scripts')); from iab_map import RULES
plt.rcParams.update({'font.size': 8, 'font.family': 'serif'})
d1 = pd.read_parquet(ROOT / 'data/p1/d1.parquet', columns=['url', 'label', 'split', 'tier'])
# (1) confusion matrix S4
cls = np.array(json.load(open(P6 / 'scores/s4_classes.json'))); pr = {}
for f in glob.glob(str(P6 / 'scores/s4_[0-9]*.jsonl')):
    for l in open(f, encoding='utf-8'):
        if l.startswith('{"iid":"E1|') and '|w1500"' in l:
            r = json.loads(l); pr[r['iid'][3:-6]] = cls[int(np.argmax(r['s']))]
t = d1[d1.split == 'test']; t = t[t.url.isin(pr)]
labs = t.label.value_counts(); labs = labs[labs >= 20].index.tolist(); labs = sorted(labs)
y = t.label.values; p = np.array([pr[u] for u in t.url])
M = np.zeros((len(labs), len(labs)))
for a, b in zip(y, p):
    if a in labs and b in labs: M[labs.index(a), labs.index(b)] += 1
R = M / np.maximum(M.sum(1, keepdims=True), 1)
fig, ax = plt.subplots(figsize=(6.8, 6.2)); im = ax.imshow(R, cmap='Blues', vmin=0, vmax=1)
ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, rotation=90, fontsize=6); ax.set_yticks(range(len(labs))); ax.set_yticklabels(labs, fontsize=6)
ax.set_xlabel('Predicted (S4)'); ax.set_ylabel('Gold label'); fig.colorbar(im, fraction=0.04, label='Share of row')
fig.tight_layout(); fig.savefig(F / 'confusion_s4_d1.pdf'); plt.close(fig)
off = [(labs[i], labs[j], int(M[i, j]), R[i, j]) for i in range(len(labs)) for j in range(len(labs)) if i != j]
off.sort(key=lambda x: -x[2]); json.dump({'top_confusions': off[:12], 'per_class_recall': {labs[i]: round(R[i, i], 3) for i in range(len(labs))}},
                                        open(F / 'confusion_s4_d1.json', 'w'), indent=1)
# (2) E3 curves
res = pd.read_csv(P6 / 'results.csv'); e3 = res[res.exp == 'E3']
fig, ax = plt.subplots(figsize=(3.4, 2.4))
for s, c in zip(['s1', 's2', 's3', 's4'], ['C0', 'C1', 'C2', 'C3']):
    for kind, ls in [('first', '-'), ('rand', '--')]:
        q = e3[(e3.sys == s) & e3.cond.str.startswith(kind)].copy(); q['n'] = q.cond.str.extract(r'(\d+)').astype(int); q = q.sort_values('n')
        ax.plot(q.n, q.macro_f1, ls, color=c, marker='o', ms=2, lw=1, label=f'{s.upper()} {kind}-N' if kind == 'first' else None)
ax.set_xscale('log', base=2); ax.set_xlabel('Input length N (words)'); ax.set_ylabel('Macro-F1'); ax.legend(fontsize=6, frameon=False)
ax.set_title('solid: first N words; dashed: random window', fontsize=6); fig.tight_layout(); fig.savefig(F / 'e3_budget.pdf'); plt.close(fig)
# (3) per-class counts
cnt = d1.groupby(['label', 'split']).size().unstack(fill_value=0)[['train', 'val', 'test']]
B = chr(92); NL = B + B  # backslash and LaTeX row end, built without escape sequences (Git Bash mangles them)
amp = lambda s: s.replace('&', B + '&')
with open(F / 'tab_classes.tex', 'w', encoding='utf-8') as f:
    f.write(f'{B}begin{{table}}[t]\n{B}centering\n{B}caption{{D1: pages per category and split (domain-disjoint).}}{B}label{{tab:classes}}\n'
            f'{{{B}scriptsize{B}begin{{tabular}}{{lrrr}}\n{B}toprule\nCategory & Train & Val & Test {NL}\n{B}midrule\n')
    for c, r in cnt.iterrows(): f.write(f"{amp(c)} & {r.train:,} & {r.val:,} & {r.test:,} {NL}\n")
    f.write(f"{B}midrule\nTotal & {cnt.train.sum():,} & {cnt.val.sum():,} & {cnt.test.sum():,} {NL}\n{B}bottomrule\n{B}end{{tabular}}}}\n{B}end{{table}}\n")
# (4) mapping appendix
def esc(s):
    for a, b in [(B, ''), ('&', B + '&'), ('|', ', '), ('_', B + '_'), ('#', B + '#'), ('$', ''), ('^', ''), ('?', ''), ('(', ''), (')', '')]:
        s = s.replace(a, b)
    return s
with open(F / 'tab_mapping.tex', 'w', encoding='utf-8') as f:
    f.write(f'{{{B}scriptsize{B}begin{{longtable}}{{p{{0.27{B}linewidth}}p{{0.66{B}linewidth}}}}\n'
            f'{B}caption{{Mapping from editorial section names (case-insensitive regular expressions, shown simplified) to IAB Tier-1 categories.}}{B}label{{tab:mapping}}{NL}\n'
            f'{B}toprule\nCategory & Section-name patterns {NL}\n{B}midrule{B}endhead\n')
    # readable forms of regex shorthands (referee: parsing artefacts such as "university, ies")
    FIX = [('university, ies', 'university, universities'), ('art and, ' + B + '& design', 'art and design, art ' + B + '& design'),
           ('theater, re', 'theater, theatre'), ('gallery, ies', 'gallery, galleries'), ('anniversary, ies', 'anniversary, anniversaries'),
           ('campaign d{4}', 'campaign + year'), ('celebrity, ies', 'celebrity, celebrities'), ('formula 1, one', 'formula 1, formula one')]
    def show(p):
        p = esc(p)
        for a, b in FIX: p = p.replace(a, b)
        return p
    for c, pat in RULES.items(): f.write(f"{amp(c)} & {show(pat)} {NL}\n")
    f.write(f'{B}bottomrule\n{B}end{{longtable}}}}\n')
print(cnt.sum().to_dict(), off[:6])
