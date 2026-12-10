"""P6: build the evaluation item tables (frozen inputs for every system).

Writes data/p6/items_all.jsonl   (every condition; run by S1-S4)
       data/p6/items_llm.jsonl   (tiered subset for S5/S6, in run order)
Row: {iid, exp, cond, gid, set, label, input, tier?}
  exp E1  : D1-test pages; cond full (native) | w1500 (first 1500 words, matched to the LLM context)
  exp E3  : 1000 D1-test pages; cond first{N} | rand{N} (random contiguous window), text only, no title
  exp D3/D4/D4X viewports: cond = stored view texts (v0_read, v0_read_t50, v1_read_d50, v1_read_d100,
            v0_all, v1_all_d50, v0_dens) + v0_title (page title + v0_read); gid = id@WxH#k
  exp D3P/D4P/D4XP pages: cond full_read | full_all | full_dens | full_read_w1500 ; gid = id@WxH
"""
import json, random, sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from p4_s12_train import page_input  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data' / 'p6'
OUT.mkdir(parents=True, exist_ok=True)
BUDGETS = [16, 32, 64, 128, 256, 512]
VIEW_CONDS = ['v0_read', 'v0_read_t50', 'v1_read_d50', 'v1_read_d100', 'v0_all', 'v1_all_d50', 'v0_dens']


def words(s, n):
    return ' '.join(str(s or '').split()[:n])


def main():
    rows, llm = [], []

    def add(r, tier=None):
        rows.append(r)
        if tier is not None:
            llm.append({**r, 'tier': tier})

    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet')
    te = d1[d1.split == 'test']
    for r in te.itertuples():
        base = dict(exp='E1', gid=r.url, set='test', label=r.label)
        add({**base, 'iid': f'E1|{r.url}|full', 'cond': 'full', 'input': page_input(r.title, r.text)})
        add({**base, 'iid': f'E1|{r.url}|w1500', 'cond': 'w1500', 'input': words(page_input(r.title, r.text), 1500)}, tier=1)
    rng = random.Random(20261208)
    e3 = te.sample(n=1000, random_state=20261208)
    for r in e3.itertuples():
        w = str(r.text or '').split()
        for n in BUDGETS:
            base = dict(exp='E3', gid=r.url, set='test', label=r.label)
            add({**base, 'iid': f'E3|{r.url}|first{n}', 'cond': f'first{n}', 'input': ' '.join(w[:n])}, tier=3 if n in (32, 128) else None)
            s = rng.randint(0, max(0, len(w) - n))
            add({**base, 'iid': f'E3|{r.url}|rand{n}', 'cond': f'rand{n}', 'input': ' '.join(w[s:s + n])}, tier=3 if n in (32, 128) else None)

    for pref, exp in [('d3r', 'D3'), ('d4r', 'D4'), ('d4xr', 'D4X')]:
        pages = {}
        for line in open(ROOT / 'data' / 'p3' / f'{pref}_pages.jsonl', encoding='utf-8'):
            p = json.loads(line)
            pages[f"{p['id']}@{p['vw']}x{p['vh']}"] = p
        v = pd.read_parquet(ROOT / 'data' / 'p3' / f'{pref}_viewports.parquet')
        v = v[v.valid]
        sub = v.llm_subset if 'llm_subset' in v else pd.Series(True, index=v.index)
        used = {}
        for r, in_sub in zip(v.itertuples(), sub):
            pk = f'{r.id}@{r.vw}x{r.vh}'
            gid = f'{pk}#{r.k}'
            title = pages.get(pk, {}).get('title', '')
            base = dict(exp=exp, gid=gid, set=r.set, label=r.label)
            for c in VIEW_CONDS + ['v0_title']:
                txt = page_input(title, r.texts.get('v0_read')) if c == 'v0_title' else (r.texts.get(c) or '')
                tier = None
                if in_sub and r.set in ('test', 'd4', 'd4x'):
                    tier = {'v0_read': 1, 'v1_read_d50': 2, 'v0_all': 2, 'v0_title': 3, 'v0_dens': 3}.get(c)
                add({**base, 'iid': f'{exp}|{gid}|{c}', 'cond': c, 'input': txt}, tier=tier)
            used[(pk, r.set)] = used.get((pk, r.set), False) or bool(in_sub and r.set in ('test', 'd4', 'd4x'))
        for (pk, st), in_sub in sorted(used.items()):
            p = pages.get(pk)
            if not p:
                continue
            base = dict(exp=exp + 'P', gid=pk, set=st, label=None)
            for c in ['read', 'all', 'dens']:
                add({**base, 'iid': f'{exp}P|{pk}|full_{c}', 'cond': f'full_{c}', 'input': page_input(p['title'], p['full'].get(c))})
            add({**base, 'iid': f'{exp}P|{pk}|full_read_w1500', 'cond': 'full_read_w1500',
                 'input': words(page_input(p['title'], p['full'].get('read')), 1500)}, tier=1 if in_sub else None)

    seen = set()
    with open(OUT / 'items_all.jsonl', 'w', encoding='utf-8') as f:
        for r in rows:
            assert r['iid'] not in seen, r['iid']
            seen.add(r['iid'])
            f.write(json.dumps(r) + '\n')  # ASCII-escaped: Node readline splits on U+2028/U+2029
    llm.sort(key=lambda r: r['tier'])  # stable: tier 1 first
    seen_l = set()
    with open(OUT / 'items_llm.jsonl', 'w', encoding='utf-8') as f:
        for r in llm:
            if r['iid'] not in seen_l:
                seen_l.add(r['iid'])
                f.write(json.dumps(r) + '\n')
    a = pd.DataFrame([{k: r[k] for k in ('exp', 'cond', 'set')} for r in rows])
    print(a.groupby(['exp', 'set']).size().to_string())
    l = pd.DataFrame([{k: r[k] for k in ('exp', 'cond', 'tier')} for r in llm])
    print('LLM items', len(seen_l)); print(l.groupby(['tier', 'exp', 'cond']).size().to_string())


if __name__ == '__main__':
    main()
