"""Build data/data.zip (+ data/data_scores.zip for data/p6/scores): every result file under data/ that contains no page text and no browser data.

Excluded (kept only locally; re-creatable from Common Crawl / live pages by the pipeline scripts):
  - Chrome profiles (browser data + the 4 GB Gemini Nano model): data/p5/chrome-profile*
  - raw captures, snapshots and page screenshots: WARC, MHTML, HTML, JPG/PNG, tar/jar/h5 archives, the third-party benchmark repo (data/bench)
  - any JSONL/JSON/Parquet/CSV whose records carry page text (fields such as input, text, html, content, body, or any *_text)
  - E8 judge batch files (batch_*.txt hold page text), *.STOP, logs of running jobs are kept (small)
The zip is deterministic in content (sorted paths, fixed timestamps), so git only sees a change when a file changed.
Usage: python scripts/make_data_zip.py [--dry-run | --if-stale]   (--if-stale: used by the git pre-commit hook)
"""
import json, os, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
OUT = os.path.join(DATA, 'data.zip')
OUT_SCORES = os.path.join(DATA, 'data_scores.zip')  # split off to keep each zip under GitHub's 100 MB file limit
SPLIT_PREFIX = 'p6/scores/'
LIMIT_MB = 95
TEXT_FIELDS = {'input', 'text', 'html', 'content', 'body', 'raw_text', 'page_text', 'view_text', 'headline_text', 'main_text', 'article_text',
               'texts', 'full', 'raw', 'readability', 'trafilatura', 'density'}
SKIP_DIRS = ('p5/chrome-profile', 'bench/', 'p1/warc/', 'p1/index_cache/', 'd2/warc/')
SKIP_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.warc', '.warc.gz', '.mhtml', '.html', '.htm', '.tar', '.tar.xz', '.gz', '.jar', '.h5', '.zip', '.stop', '.pyc')
SKIP_NAMES = ('news_category_v3.json',  # third-party raw dataset (re-downloadable)
              'index_sample_CC-MAIN-2026-47.parquet')  # Common Crawl URL-index sample (re-queryable intermediate)
MAX_FILE = 300 * 1024 * 1024

def has_text_fields(path):
    p = path.lower()
    try:
        if p.endswith('.jsonl'):
            with open(path, encoding='utf-8') as f:
                for _ in range(5):
                    line = f.readline()
                    if not line: break
                    try: r = json.loads(line)
                    except Exception: continue
                    if isinstance(r, dict) and (TEXT_FIELDS & set(r) or any(k.endswith('_text') for k in r)): return True  # e.g. v0_text (X1H)
            return False
        if p.endswith('.parquet'):
            import pyarrow.parquet as pq
            return bool(TEXT_FIELDS & set(pq.read_schema(path).names))
        if p.endswith('.csv'):
            with open(path, encoding='utf-8', errors='ignore') as f:
                return bool(TEXT_FIELDS & {c.strip().strip('"') for c in f.readline().split(',')})
        if p.endswith('.json') and os.path.getsize(path) > 2 * 1024 * 1024:
            with open(path, encoding='utf-8') as f: head = f.read(4096)
            return any(f'"{k}"' in head for k in TEXT_FIELDS)
    except Exception:
        return True  # unreadable -> keep it out, to be safe
    return False

def select():
    keep, skip = [], []
    for d, dirs, files in os.walk(DATA):
        rel_d = os.path.relpath(d, DATA).replace('\\', '/')
        rel_d = '' if rel_d == '.' else rel_d + '/'
        if any(rel_d.startswith(s) for s in SKIP_DIRS) or '/.git' in '/' + rel_d:
            dirs[:] = []; continue
        for fn in files:
            rel = rel_d + fn; path = os.path.join(d, fn); low = fn.lower()
            if rel in ('data.zip', 'data_scores.zip') or rel.endswith('.zip.tmp'): continue
            why = None
            if low.endswith(SKIP_EXT) or fn in SKIP_NAMES: why = 'raw capture/archive'
            elif low.startswith('batch_') and low.endswith('.txt'): why = 'judge batch (page text)'
            elif os.path.getsize(path) > MAX_FILE: why = 'too large'
            elif has_text_fields(path): why = 'contains page text'
            (skip if why else keep).append((rel, path, why))
    return sorted(keep), sorted(skip)

def main():
    keep, skip = select()
    if '--if-stale' in sys.argv and os.path.exists(OUT):
        # Rebuild only if a kept file is newer than the zip, or the set of kept files changed.
        with zipfile.ZipFile(OUT) as z: names = set(z.namelist())
        if os.path.exists(OUT_SCORES):
            with zipfile.ZipFile(OUT_SCORES) as z: names |= set(z.namelist())
        newest = max((os.path.getmtime(p) for _, p, _ in keep), default=0)
        if names == {'data/' + r for r, _, _ in keep} and newest <= os.path.getmtime(OUT):
            print('data.zip is up to date'); return
    size = sum(os.path.getsize(p) for _, p, _ in keep)
    print(f'keep {len(keep)} files, {size / 1e6:.1f} MB raw; skip {len(skip)} files')
    if '--dry-run' in sys.argv:
        big = sorted(((os.path.getsize(p), r) for r, p, _ in keep), reverse=True)[:15]
        for s, r in big: print(f'  keep {s / 1e6:7.1f}M {r}')
        from collections import Counter
        print('  skip reasons:', Counter(w for _, _, w in skip))
        return
    def write(out, files):
        tmp = out + '.tmp'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for rel, path, _ in files:
                zi = zipfile.ZipInfo('data/' + rel, date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(path, 'rb') as f: z.writestr(zi, f.read(), compresslevel=9)
        os.replace(tmp, out)
        return os.path.getsize(out) / 1e6
    # One data.zip; only if it would exceed GitHub's 100 MB file limit, split p6/scores off into data_scores.zip.
    mb = write(OUT, keep)
    if mb <= LIMIT_MB:
        if os.path.exists(OUT_SCORES): os.remove(OUT_SCORES)
        print(f'wrote {OUT}: {len(keep)} files, {mb:.1f} MB'); return
    parts = {OUT: [k for k in keep if not k[0].startswith(SPLIT_PREFIX)],
             OUT_SCORES: [k for k in keep if k[0].startswith(SPLIT_PREFIX)]}
    for out, files in parts.items():
        tmp = out + '.tmp'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for rel, path, _ in files:
                zi = zipfile.ZipInfo('data/' + rel, date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                with open(path, 'rb') as f: z.writestr(zi, f.read(), compresslevel=9)
        os.replace(tmp, out)
        mb = os.path.getsize(out) / 1e6
        print(f'wrote {out}: {len(files)} files, {mb:.1f} MB' + ('  WARNING: over GitHub 100 MB limit' if mb > 100 else ''))

if __name__ == '__main__':
    main()
