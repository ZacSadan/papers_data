"""P1 step 6: build dataset D1 (labels, filters, dedup, domain-disjoint splits) and write statistics.

Inputs : data/p1/pages_probe.jsonl, data/p1/pages_collect.jsonl, data/p1/text.jsonl
Outputs: data/p1/d1.parquet   (one row per page: url, domain, label, tier, fam_D/U/B, split, title, text, words)
         data/p1/d1_stats.json, data/p1/d1_stats.md
Rules (pre-registered, README section 13/14):
  - label = iab_map.label_page; gold = >=2 signal families agree, none conflicts; silver = exactly 1 family
  - keep: Readability ok, English (py3langid 'en'), >= 150 words
  - dedup: exact normalised-text hash (keep first), then drop pages whose first 300 normalised chars repeat
    >= 3 times within a domain (template pages)
  - split by domain 70/10/20 (train/val/test); seed chosen among 500 to best match the class distribution
  - val/test use gold only; train uses gold + silver
  - cap 40 pages per (domain, label) in every split
"""
import json, hashlib, re, sys, collections, random, math
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from iab_map import label_page, map_name

D = Path(__file__).resolve().parent.parent / 'data' / 'p1'
CAP, MIN_WORDS = 40, 150


def load_jsonl(p):
    with open(p, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


pages = [r for st in ('probe', 'collect', 'topup') if (D / f'pages_{st}.jsonl').exists()
         for r in load_jsonl(D / f'pages_{st}.jsonl')]
pg = {}
for p in pages:
    pg[p['url']] = p                       # collect records overwrite probe duplicates
kept_domains = set(pd.read_csv(D / 'domains_kept.csv').domain)
rows, funnel = [], collections.Counter()
for p in pg.values():
    if p['domain'] not in kept_domains and p.get('stage') != 'topup':
        continue
    funnel['pages_fetched'] += 1
    lab, tier, fam = label_page(p)
    funnel['tier_' + tier] += 1
    rows.append(dict(url=p['url'], domain=p['domain'], label=lab, tier=tier,
                     fam_D=fam['D'], fam_U=fam['U'], fam_B=fam['B'], is_article=p.get('is_article')))
df = pd.DataFrame(rows)

# family agreement on all pages where two families both mapped to one category
agree = {}
for a, b in [('D', 'U'), ('D', 'B'), ('U', 'B')]:
    m = df[(df['fam_' + a].notna()) & (df['fam_' + b].notna()) & (df['fam_' + a] != 'CONFLICT') & (df['fam_' + b] != 'CONFLICT')]
    agree[a + '-' + b] = dict(n=int(len(m)), agreement=round(float((m['fam_' + a] == m['fam_' + b]).mean()), 4) if len(m) else None)

txt = pd.DataFrame(load_jsonl(D / 'text.jsonl'))[['url', 'ok', 'title', 'words', 'text', 'lang', 'lang_conf']]
txt = txt.drop_duplicates('url', keep='last')
df = df[df.tier.isin(['gold', 'silver'])].merge(txt, on='url', how='left')
funnel['labelled'] = len(df)
df = df[df.ok == True];                funnel['readability_ok'] = len(df)

# leakage guard: drop section-name / breadcrumb lines left at the top of the extracted text
BREAD = re.compile(r'^(home\s*[/>»|]|.*\s[/>»|]\s.*\s[/>»|]\s)', re.I)


def strip_head(t):
    lines = (t or '').split('\n'); out, seen, dropped = [], 0, 0
    for l in lines:
        s = l.strip()
        if s and seen < 3:
            seen += 1
            if (len(s.split()) <= 6 and map_name(s)) or (len(s.split()) <= 20 and BREAD.match(s)):
                dropped += 1
                continue
        out.append(l)
    return '\n'.join(out), dropped


_st = df.text.map(strip_head)
df['text'] = _st.map(lambda x: x[0]); funnel['pages_with_head_lines_stripped'] = int((_st.map(lambda x: x[1]) > 0).sum())
df['words'] = df.text.map(lambda t: len(t.split()))
df = df[df.lang == 'en'];              funnel['english'] = len(df)
df = df[df.words >= MIN_WORDS];        funnel['ge_150_words'] = len(df)


def norm(t):
    return re.sub(r'\W+', ' ', (t or '').lower()).strip()


df['h_full'] = df.text.map(lambda t: hashlib.md5(norm(t).encode()).hexdigest())
df['tier_rank'] = df.tier.map({'gold': 0, 'silver': 1})
df = df.sort_values(['tier_rank', 'url']).drop_duplicates('h_full');  funnel['dedup_exact'] = len(df)
df['h_head'] = df.text.map(lambda t: hashlib.md5(norm(t)[:300].encode()).hexdigest())
rep = df.groupby(['domain', 'h_head']).url.transform('size')
df = df[rep < 3];                      funnel['dedup_template'] = len(df)

# ---- domain-disjoint split
# The first build (2026-12-08) chose seed 224 among 500 seeded shuffles to match the gold class mix, and the
# resulting domain->split map was frozen in d1_split_domains.csv. Domains added later (top-up) get a fixed
# md5-hash 70/10/20 assignment, so existing assignments never move.
FROZEN = D / 'd1_split_domains.csv'
gold = df[df.tier == 'gold']
overall = gold.label.value_counts(normalize=True)
doms = sorted(df.domain.unique())


def assign(seed):
    r = random.Random(seed); d = doms[:]; r.shuffle(d)
    n = len(d); a, b = int(.7 * n), int(.8 * n)
    return {x: ('train' if i < a else 'val' if i < b else 'test') for i, x in enumerate(d)}


def score(sp):
    s = 0.0
    for part, w in (('test', 1.0), ('val', 0.5)):
        g = gold[gold.domain.map(sp) == part]
        if len(g) == 0:
            return 1e9
        q = g.label.value_counts(normalize=True).reindex(overall.index, fill_value=0)
        s += w * float(((q - overall).abs()).sum())
        frac = len(g) / len(gold)
        s += w * abs(frac - (0.2 if part == 'test' else 0.1)) * 5
    return s


def hash_split(dom):
    h = int(hashlib.md5(dom.encode()).hexdigest(), 16) % 100
    return 'train' if h < 70 else 'val' if h < 80 else 'test'


if FROZEN.exists():
    best = 224
    split = dict(pd.read_csv(FROZEN).values)
    n_new = sum(d not in split for d in doms)
    split.update({d: hash_split(d) for d in doms if d not in split})
    funnel['domains_new_hash_split'] = n_new
else:
    best = min(range(500), key=lambda sd: score(assign(sd)))
    split = assign(best)
df['split'] = df.domain.map(split)
df = df[(df.split == 'train') | (df.tier == 'gold')]                 # val/test gold only
df = df.sort_values(['tier_rank', 'url']).groupby(['domain', 'label'], group_keys=False).head(CAP)
funnel['final'] = len(df)

out = df[['url', 'domain', 'label', 'tier', 'fam_D', 'fam_U', 'fam_B', 'split', 'title', 'words', 'text', 'lang_conf']]
out.to_parquet(D / 'd1.parquet', index=False)

# ---- statistics
tab = pd.crosstab(out.label, [out.split, out.tier]).sort_index()
per_split = {s: dict(pages=int((out.split == s).sum()), domains=int(out[out.split == s].domain.nunique()),
                     gold=int(((out.split == s) & (out.tier == 'gold')).sum())) for s in ('train', 'val', 'test')}
stats = dict(seed=best, funnel=dict(funnel), family_agreement=agree, per_split=per_split,
             n_labels=int(out.label.nunique()), words_median=int(out.words.median()),
             words_p10_p90=[int(out.words.quantile(.1)), int(out.words.quantile(.9))],
             top_domain_share_test=round(float(out[out.split == 'test'].domain.value_counts(normalize=True).iloc[0]), 4),
             per_label={l: {f'{s}_{t}': int(v) for (s, t), v in r.items()} for l, r in tab.iterrows()})
(D / 'd1_stats.json').write_text(json.dumps(stats, indent=1), encoding='utf-8')
md = ['# D1 statistics', '', f'split seed {best}', '', '## funnel', '']
md += [f'- {k}: {v}' for k, v in funnel.items()]
md += ['', '## family agreement', ''] + [f'- {k}: {v}' for k, v in agree.items()]
md += ['', '## splits', ''] + [f'- {k}: {v}' for k, v in per_split.items()]
md += ['', '## per label (split, tier)', '', tab.to_markdown()]
(D / 'd1_stats.md').write_text('\n'.join(md), encoding='utf-8')
print('\n'.join(md))
