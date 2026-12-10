"""D2 step 1: find HuffPost News Category (v3) articles in the Common Crawl columnar index.

Dataset: Misra (2022), News Category Dataset v3, CC BY 4.0; file from the Hugging Face mirror heegyu/news-category-dataset
(revision 304a05a55bc6abc0446d8fae0d0771716b6a271a, data.json, 209,527 rows, sha256 2cfc51fa...a065), identical row
count to the original release. Articles are matched by their HuffPost article id (24 hex digits, or the old numeric
_n_<digits> id), because old huffingtonpost.com links now live at huffpost.com/entry/<slug>_n_<id>.
Usage: python d2_01_index.py [crawl ...]   (default CC-MAIN-2026-47)
Out: data/d2/index_<crawl>.parquet (all English HTML 200 captures of huffpost.com/entry/*), data/d2/matches.parquet
"""
import gzip, os, sys, time, concurrent.futures as cf
import duckdb, requests, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from p1_02_index import row_group_ranges, BASE, UA  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'data', 'd2')
CRAWLS = sys.argv[1:] or ['CC-MAIN-2026-47']
ID_RX = r'_([0-9a-f]{24})(?:$|[/?#])'
NUM_RX = r'_n_(\d+)(?:\.html)?(?:$|[/?#])'


def art_id(url):
    s = pd.Series(url)
    a = s.str.extract(ID_RX)[0]
    b = s.str.extract(NUM_RX)[0]
    return a.fillna(b)


def query(task):
    (path, rg, lo, hi) = task
    c = duckdb.connect(); c.execute('LOAD httpfs;')
    q = (f"SELECT url, url_path, warc_filename, warc_record_offset, warc_record_length, content_languages, fetch_time "
         f"FROM read_parquet('{BASE}{path}') WHERE url_surtkey BETWEEN '{lo}' AND '{hi}' "
         f"AND url_host_registered_domain='huffpost.com' AND fetch_status=200 AND content_mime_detected='text/html' "
         f"AND url_path LIKE '/entry/%' AND content_languages LIKE 'eng%'")
    for attempt in range(8):
        try:
            return c.execute(q).df()
        except Exception as e:
            err = e; time.sleep(300 if '403' in str(e) else 15 * (attempt + 1))
    print('FAILED', path, rg, err, flush=True)
    return pd.DataFrame()


def main():
    os.makedirs(OUT, exist_ok=True)
    allc = []
    for crawl in CRAWLS:
        f = os.path.join(OUT, f'index_{crawl}.parquet')
        if not os.path.exists(f):
            paths = [p for p in gzip.decompress(requests.get(f'{BASE}crawl-data/{crawl}/cc-index-table.paths.gz', headers=UA,
                                                             timeout=120).content).decode().split() if '/subset=warc/' in p]
            rgs = row_group_ranges(paths)
            key = 'com,huffpost)'
            tasks = [r for r in rgs if r[2] <= key + '￿' and r[3] >= key]
            print(crawl, len(tasks), 'row groups', flush=True)
            with cf.ThreadPoolExecutor(2) as ex:
                df = pd.concat(list(ex.map(query, tasks)), ignore_index=True)
            df['crawl'] = crawl
            df.to_parquet(f, index=False)
        df = pd.read_parquet(f); print(crawl, len(df), 'captures', flush=True)
        allc.append(df)
    cap = pd.concat(allc, ignore_index=True)
    cap['aid'] = art_id(cap.url)
    cap = cap[cap.aid.notna()].sort_values('fetch_time').drop_duplicates('aid', keep='last')
    d = pd.read_json(os.path.join(OUT, 'news_category_v3.json'), lines=True)
    d['aid'] = art_id(d.link)
    d = d[d.aid.notna()].drop_duplicates('aid')
    m = d.merge(cap, on='aid')
    m.to_parquet(os.path.join(OUT, 'matches.parquet'), index=False)
    print('dataset ids', len(d), 'captures with id', len(cap), 'matched', len(m))
    print(m.category.value_counts().to_string())


if __name__ == '__main__':
    main()
