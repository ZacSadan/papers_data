"""D2 step 2: fetch the matched HuffPost captures, extract main content exactly as for D1, and build D2 (test only).

Rules (fixed before any classifier is run on D2):
  label   : iab_map.map_name(dataset category), the frozen D1 mapper, unchanged; unmapped categories are dropped
  sample  : at most CAP pages per IAB class, chosen by md5(article id) order (deterministic)
  text    : Readability via tools/extract/readability_worker.js; same leakage guard (strip_head, copied verbatim
            from p1_06_build_d1.py), English (py3langid), >= 150 words, exact-duplicate removal
  short   : also keeps the dataset's own headline + short_description (CC BY 4.0) as a crawl-free text variant
Out: data/d2/d2.parquet, data/d2/d2_stats.json, data/d2/warc/huffpost.warc.gz
"""
import hashlib, json, os, re, subprocess, sys, threading, concurrent.futures as cf
import pandas as pd
import py3langid as langid

sys.path.insert(0, os.path.dirname(__file__))
from cc_fetch import fetch_record, record_html_text, STATS  # noqa: E402
from iab_map import map_name  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
D2 = os.path.join(ROOT, 'data', 'd2')
WORKER = os.path.join(ROOT, 'tools', 'extract', 'readability_worker.js')
CAP, MIN_WORDS, THREADS = 500, 150, 4

# ---- leakage guard, verbatim from p1_06_build_d1.py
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


def norm(t):
    return re.sub(r'\W+', ' ', (t or '').lower()).strip()


def main():
    m = pd.read_parquet(os.path.join(D2, 'matches.parquet'))
    funnel = {'matched_captures': len(m)}
    m['label'] = m.category.map(map_name)
    m = m[m.label.notna()].copy(); funnel['mapped'] = len(m)
    m['h'] = m.aid.map(lambda a: hashlib.md5(a.encode()).hexdigest())
    m = m.sort_values('h').groupby('label', group_keys=False).head(CAP).reset_index(drop=True); funnel['sampled'] = len(m)
    os.makedirs(os.path.join(D2, 'warc'), exist_ok=True)

    def get(r):
        raw = fetch_record(r.warc_filename, r.warc_record_offset, r.warc_record_length)
        if raw is None:
            return r.Index, None, None
        _, html = record_html_text(raw)
        return r.Index, raw, html
    htmls = {}
    with open(os.path.join(D2, 'warc', 'huffpost.warc.gz'), 'wb') as wf, cf.ThreadPoolExecutor(THREADS) as ex:
        for i, (idx, raw, html) in enumerate(ex.map(get, m.itertuples())):
            if raw is not None:
                wf.write(raw)
            htmls[idx] = html
            if i % 500 == 0:
                print('fetched', i, len(m), STATS, flush=True)
    funnel['fetched'] = sum(1 for h in htmls.values() if h)

    lock = threading.Lock(); res = {}

    def extract(chunk):
        p = subprocess.Popen(['node', WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8', bufsize=1)
        for idx in chunk:
            h = htmls.get(idx)
            if not h or len(h) > 3_000_000:
                continue
            p.stdin.write(json.dumps({'id': idx, 'url': m.at[idx, 'url'], 'html': h}) + '\n'); p.stdin.flush()
            r = json.loads(p.stdout.readline())
            with lock:
                res[idx] = r
        p.stdin.close(); p.wait()
    idxs = list(m.index)
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(extract, [idxs[k::6] for k in range(6)]))
    m['ok'] = m.index.map(lambda i: res.get(i, {}).get('ok', False))
    m['title'] = m.index.map(lambda i: res.get(i, {}).get('title'))
    m['text'] = m.index.map(lambda i: res.get(i, {}).get('text'))
    m = m[m.ok == True].copy(); funnel['readability_ok'] = len(m)
    st = m.text.map(strip_head)
    m['text'] = st.map(lambda x: x[0]); funnel['pages_with_head_lines_stripped'] = int((st.map(lambda x: x[1]) > 0).sum())
    m['lang'] = m.text.map(lambda t: langid.classify(t[:2000])[0])
    m = m[m.lang == 'en']; funnel['english'] = len(m)
    m['words'] = m.text.map(lambda t: len(t.split()))
    m = m[m.words >= MIN_WORDS]; funnel['ge_150_words'] = len(m)
    m['h_full'] = m.text.map(lambda t: hashlib.md5(norm(t).encode()).hexdigest())
    m = m.drop_duplicates('h_full'); funnel['dedup_exact'] = len(m)
    m['short'] = (m.headline.fillna('') + '\n\n' + m.short_description.fillna('')).str.strip()
    out = m[['url', 'link', 'aid', 'crawl', 'date', 'category', 'label', 'title', 'text', 'words', 'short']].reset_index(drop=True)
    out['domain'] = 'huffpost.com'; out['split'] = 'test'
    out.to_parquet(os.path.join(D2, 'd2.parquet'), index=False)
    stats = {'funnel': funnel, 'per_label': out.label.value_counts().to_dict(), 'median_words': int(out.words.median()),
             'categories_per_label': out.groupby('label').category.unique().map(list).to_dict(), 'fetch': dict(STATS)}
    json.dump(stats, open(os.path.join(D2, 'd2_stats.json'), 'w'), indent=1, default=str)
    print(json.dumps(stats, indent=1, default=str))


if __name__ == '__main__':
    main()
