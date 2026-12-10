"""H4 on article pages: raw page text (no main-content extraction) vs Readability text, D1-test, S1-S4.
Stage 'items': decode the stored WARC records of D1-test pages, raw text via tools/extract/rawtext_worker.js,
  write data/e2raw/items.jsonl (iid E1R|url|raw, first 1,500 words with the title, same as E1 w1500).
Stage 'eval': macro-F1/accuracy of raw vs Readability (E1 w1500) on the same pages, domain bootstrap of the difference."""
import glob, json, os, subprocess, sys
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from p1_05_extract_text import read_html
from p4_s12_train import page_input
OUT = os.path.join(ROOT, 'data', 'e2raw')

def items():
    d1 = pd.read_parquet(os.path.join(ROOT, 'data', 'p1', 'd1.parquet')); d1 = d1[d1.split == 'test']
    want = dict(zip(d1.url, d1.label)); recs = {}
    for f in glob.glob(os.path.join(ROOT, 'data', 'p1', 'pages_*.jsonl')):
        for l in open(f, encoding='utf-8'):
            p = json.loads(l)
            if p.get('url') in want and 'local_offset' in p: recs[p['url']] = p
    print('test pages', len(want), 'with WARC record', len(recs), flush=True)
    proc = subprocess.Popen(['node', os.path.join(ROOT, 'tools', 'extract', 'rawtext_worker.js')], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, text=True, encoding='utf-8')
    n = 0
    with open(os.path.join(OUT, 'items.jsonl'), 'w', encoding='utf-8') as f:
        for u, p in recs.items():
            try: html = read_html(p)
            except Exception: continue
            proc.stdin.write(json.dumps({'id': u, 'url': u, 'html': html}) + '\n'); proc.stdin.flush()
            r = json.loads(proc.stdout.readline())
            if not r.get('ok'): continue
            inp = ' '.join(page_input(r['title'], r['text']).split(' ')[:1500])
            f.write(json.dumps({'iid': f'E1R|{u}|raw', 'exp': 'E1R', 'gid': u, 'label': want[u], 'input': inp, 'raw_words': r['words']}) + '\n'); n += 1
    proc.stdin.close(); print('items', n)

def evaluate():
    from p6_eval import macro_f1
    it = pd.read_json(os.path.join(OUT, 'items.jsonl'), lines=True)
    lab = dict(zip(it.gid, it.label)); rows = []
    for s in ['s1', 's2', 's3', 's4']:
        cls = np.array(json.load(open(os.path.join(ROOT, 'data', 'p6', 'scores', f'{s}_classes.json'))))
        raw = {}
        for f in glob.glob(os.path.join(OUT, 'scores', f'{s}_[0-9]*.jsonl')):
            for l in open(f, encoding='utf-8'):
                r = json.loads(l); raw[r['iid'].split('|', 1)[1].rsplit('|', 1)[0]] = cls[int(np.argmax(r['s']))]
        rd = {}
        for f in glob.glob(os.path.join(ROOT, 'data', 'p6', 'scores', f'{s}_[0-9]*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"iid":"E1|') and '|w1500"' in l:
                    r = json.loads(l); u = r['iid'][3:-6]
                    if u in raw: rd[u] = cls[int(np.argmax(r['s']))]
        us = sorted(set(raw) & set(rd)); y = np.array([lab[u] for u in us])
        a, b = np.array([raw[u] for u in us]), np.array([rd[u] for u in us])
        dom = np.array([u.split('/')[2] for u in us]); ud = np.unique(dom); pos = {d: np.where(dom == d)[0] for d in ud}
        rs = np.random.default_rng(1); diffs = []
        for _ in range(1000):
            i = np.concatenate([pos[d] for d in rs.choice(ud, len(ud))]); diffs.append(macro_f1(y[i], b[i]) - macro_f1(y[i], a[i]))
        rows.append({'sys': s, 'n': len(us), 'f1_readability': round(macro_f1(y, b), 3), 'f1_raw': round(macro_f1(y, a), 3),
                     'gain': round(macro_f1(y, b) - macro_f1(y, a), 3), 'gain_ci': [round(np.percentile(diffs, 2.5), 3), round(np.percentile(diffs, 97.5), 3)],
                     'acc_readability': round(float(np.mean(b == y)), 3), 'acc_raw': round(float(np.mean(a == y)), 3)})
    pd.DataFrame(rows).to_csv(os.path.join(OUT, 'h4.csv'), index=False); print(pd.DataFrame(rows).to_string())

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); {'items': items, 'eval': evaluate}[sys.argv[1]]()
