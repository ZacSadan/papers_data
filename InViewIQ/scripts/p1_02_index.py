"""P1 step 2: look up candidate domains in the Common Crawl columnar URL index.

The CDX server (index.commoncrawl.org) was returning 504 timeouts on 2026-12-07, so we use the
columnar index (Parquet on data.commoncrawl.org) via DuckDB. The files are sorted by url_surtkey,
so for each domain we find the row groups whose [min,max] surtkey range covers it and query only those.

Per domain we keep: counts of HTML 200 captures and of captures whose primary detected language
(CLD2, content_languages) is English, plus a deterministic pseudo-random sample (by hash of URL)
of up to SAMPLE_PER_DOMAIN English HTML captures with their WARC pointers.

Outputs: data/p1/index_counts.csv, data/p1/index_sample.parquet, data/p1/index_provenance.json
"""
import bisect, csv, gzip, json, os, sys, time, concurrent.futures as cf
import duckdb, requests, pandas as pd

CRAWL = sys.argv[1] if len(sys.argv) > 1 else 'CC-MAIN-2026-47'
ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'data', 'p1')
UA = {'User-Agent': 'InViewNLP-research/0.1 (academic research script)'}
BASE = 'https://data.commoncrawl.org/'
SAMPLE_PER_DOMAIN = 3000
THREADS = 2  # Common Crawl returned HTTP 403 (rate limiting) with 8 threads on 2026-12-07
CACHE = os.path.join(OUT, 'index_cache')


def surt_prefix(domain):
    return ','.join(reversed(domain.split('.'))) + ')'


def row_group_ranges(paths):
    def md(p):
        c = duckdb.connect(); c.execute('LOAD httpfs;')
        for attempt in range(5):
            try:
                return [(p, rg, lo, hi) for rg, lo, hi in c.execute(
                    f"SELECT row_group_id, stats_min_value, stats_max_value FROM parquet_metadata('{BASE}{p}') "
                    "WHERE path_in_schema='url_surtkey'").fetchall()]
            except Exception as e:
                time.sleep(5 * (attempt + 1)); err = e
        raise err
    with cf.ThreadPoolExecutor(4) as ex:
        return sorted((r for lst in ex.map(md, paths) for r in lst), key=lambda r: r[2])


def query_row_group(task):
    (path, rg, lo, hi), domains = task
    key = os.path.join(CACHE, path.rsplit('/', 1)[1].split('-')[1] + f'_rg{rg}')
    if os.path.exists(key + '_s.parquet'):
        return pd.read_parquet(key + '_c.parquet'), pd.read_parquet(key + '_s.parquet')
    c = duckdb.connect(); c.execute('LOAD httpfs;')
    dl = ','.join("'" + d.replace("'", "") + "'" for d in domains)
    base = (f"FROM read_parquet('{BASE}{path}') WHERE url_surtkey BETWEEN '{lo}' AND '{hi}' "
            f"AND url_host_registered_domain IN ({dl}) AND fetch_status=200 AND content_mime_detected='text/html'")
    q_counts = (f"SELECT url_host_registered_domain AS domain, count(*) AS n_html, "
                f"sum(CASE WHEN content_languages LIKE 'eng%' THEN 1 ELSE 0 END) AS n_eng {base} GROUP BY 1")
    q_sample = (f"SELECT url_host_registered_domain AS domain, url, url_path, warc_filename, warc_record_offset, "
                f"warc_record_length, content_languages, fetch_time {base} AND content_languages LIKE 'eng%' "
                f"QUALIFY row_number() OVER (PARTITION BY url_host_registered_domain ORDER BY hash(url)) <= {SAMPLE_PER_DOMAIN}")
    for attempt in range(8):
        try:
            cnt, smp = c.execute(q_counts).df(), c.execute(q_sample).df()
            cnt.to_parquet(key + '_c.parquet', index=False); smp.to_parquet(key + '_s.parquet', index=False)
            return cnt, smp
        except Exception as e:
            err = e
            wait = 300 if '403' in str(e) else 15 * (attempt + 1)
            print(f'  retry {attempt} in {wait}s: {str(e)[:80]}', flush=True)
            time.sleep(wait)
    print('FAILED', path, rg, err, flush=True)
    return pd.DataFrame(), pd.DataFrame()


def main():
    os.makedirs(CACHE, exist_ok=True)
    domains = [r['domain'] for r in csv.DictReader(open(os.path.join(OUT, 'domains_candidates.csv'), encoding='utf-8'))]
    paths = [p for p in gzip.decompress(requests.get(f'{BASE}crawl-data/{CRAWL}/cc-index-table.paths.gz', headers=UA,
                                                     timeout=120).content).decode().split() if '/subset=warc/' in p]
    rg_cache = os.path.join(CACHE, f'row_groups_{CRAWL}.json')
    if os.path.exists(rg_cache):
        rgs = [tuple(r) for r in json.load(open(rg_cache))]
    else:
        rgs = row_group_ranges(paths)
        json.dump(rgs, open(rg_cache, 'w'))
    mins = [r[2] for r in rgs]
    need = {}
    for d in domains:
        lo = surt_prefix(d); hi = lo + '~'
        i = bisect.bisect_right(mins, hi) - 1
        while i >= 0 and rgs[i][3] >= lo:
            need.setdefault(rgs[i], []).append(d); i -= 1
    print(f'{CRAWL}: {len(paths)} files, {len(rgs)} row groups, {len(need)} needed', flush=True)
    counts, samples = [], []
    t0 = time.time()
    with cf.ThreadPoolExecutor(THREADS) as ex:
        for i, (c, s) in enumerate(ex.map(query_row_group, need.items()), 1):
            counts.append(c); samples.append(s)
            if i % 50 == 0:
                print(f'  {i}/{len(need)} row groups, {time.time()-t0:.0f}s', flush=True)
    counts = pd.concat(counts).groupby('domain', as_index=False)[['n_html', 'n_eng']].sum()
    sample = pd.concat(samples)
    # a domain can span several row groups: re-sample deterministically to the cap
    sample['h'] = pd.util.hash_pandas_object(sample['url'], index=False)
    sample = sample.sort_values(['domain', 'h']).groupby('domain').head(SAMPLE_PER_DOMAIN).drop(columns='h')
    sample['crawl'] = CRAWL
    counts.sort_values('n_eng', ascending=False).to_csv(os.path.join(OUT, f'index_counts_{CRAWL}.csv'), index=False)
    sample.to_parquet(os.path.join(OUT, f'index_sample_{CRAWL}.parquet'), index=False)
    json.dump({'crawl': CRAWL, 'files': len(paths), 'row_groups': len(rgs), 'row_groups_queried': len(need),
               'domains_queried': len(domains), 'domains_found': int((counts.n_html > 0).sum()),
               'sample_rows': len(sample), 'sample_per_domain': SAMPLE_PER_DOMAIN,
               'seconds': round(time.time() - t0), 'run_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())},
              open(os.path.join(OUT, f'index_provenance_{CRAWL}.json'), 'w'), indent=1)
    print('done', len(counts), 'domains with captures;', len(sample), 'sampled rows', flush=True)


if __name__ == '__main__':
    main()
