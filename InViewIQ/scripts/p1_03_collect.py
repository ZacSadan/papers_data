"""P1 step 3: fetch pages from Common Crawl and extract editorial signals.

Usage:
  python p1_03_collect.py probe   [crawl]   # PROBE_N article-like pages per eligible domain
  python p1_03_collect.py collect [crawl]   # COLLECT_N more pages per domain that passed the probe

Domain rules (fixed before any labels are built):
  eligible : >= MIN_ENG English HTML captures in the crawl and >= PROBE_N article-like URLs in the sample
  kept     : of the probe pages fetched (>= 20), >= 50% look like articles (schema.org Article type or og:type=article)
             and >= 30% carry an explicit section signal (articleSection, article:section, or a breadcrumb list)
Raw WARC records (gzip members) are appended to data/p1/warc/<domain>.warc.gz; signals go to data/p1/pages_<stage>.jsonl.
"""
import json, os, sys, time, threading, concurrent.futures as cf
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from cc_fetch import fetch_record, record_html, extract_signals, is_article_like, STATS

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'data', 'p1')
WARC_DIR = os.path.join(OUT, 'warc')
MIN_ENG, PROBE_N, COLLECT_N = 500, 40, 150  # 150 (not 400): ~30K labeled pages suffice; breadth of domains > depth
PER_DOMAIN_CAT = 40
THREADS = 4  # be polite: Common Crawl rate-limits (HTTP 403) aggressive clients
lock = threading.Lock()


def process_domain(domain, rows, stage, out_f):
    path = os.path.join(WARC_DIR, f'{domain}.warc.gz')
    results = []
    with open(path, 'ab') as wf:
        for r in rows.itertuples():
            raw = fetch_record(r.warc_filename, r.warc_record_offset, r.warc_record_length)
            if raw is None:
                continue
            uri, body = record_html(raw)
            if body is None:
                continue
            pos = wf.tell(); wf.write(raw)
            sig = extract_signals(r.url, body)
            rec = {'domain': domain, 'url': r.url, 'crawl': r.crawl, 'fetch_time': str(r.fetch_time),
                   'warc_filename': r.warc_filename, 'warc_offset': int(r.warc_record_offset),
                   'warc_length': int(r.warc_record_length), 'local_offset': pos, 'html_bytes': len(body),
                   'cld2': r.content_languages, 'stage': stage, **sig}
            results.append(rec)
    with lock:
        for rec in results:
            out_f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        out_f.flush()
    return domain, len(results)


def main():
    stage = sys.argv[1]
    crawl = sys.argv[2] if len(sys.argv) > 2 else 'CC-MAIN-2026-47'
    os.makedirs(WARC_DIR, exist_ok=True)
    counts = pd.read_csv(os.path.join(OUT, f'index_counts_{crawl}.csv'))
    sample = pd.read_parquet(os.path.join(OUT, f'index_sample_{crawl}.parquet'))
    sample = sample[sample.url_path.map(is_article_like)]
    if stage == 'probe':
        elig = set(counts[counts.n_eng >= MIN_ENG].domain)
        per = sample[sample.domain.isin(elig)].groupby('domain')
        jobs = {d: g.head(PROBE_N) for d, g in per if len(g) >= PROBE_N}
    elif stage == 'topup':
        # Top-up for small classes (decided 2026-12-08 after D1 stats, approved by the author): any indexed domain,
        # URLs whose path names one of the small classes, at most PER_DOMAIN_CAT per (domain, class).
        # Labels are still computed per page by label_page; new domains get a frozen hash split in p1_06.
        from iab_map import url_categories
        SMALL = {'Pets', 'Personal Celebrations & Life Events', 'Disasters', 'Holidays', 'Home & Garden', 'Automotive',
                 'Attractions', 'Personal Finance', 'Law', 'Careers', 'Healthy Living'}
        done = set()
        for st in ('probe', 'collect'):
            done |= set(pd.read_json(os.path.join(OUT, f'pages_{st}.jsonl'), lines=True).url)
        s = sample[~sample.url.isin(done)].copy(); s['ucat'] = s.url_path.map(url_categories)
        s = s[s.ucat.isin(SMALL)].groupby(['domain', 'ucat'], group_keys=False).head(PER_DOMAIN_CAT)
        jobs = {d: g for d, g in s.groupby('domain', sort=False)}
    else:
        kept = pd.read_csv(os.path.join(OUT, 'domains_kept.csv')).domain
        done = pd.read_json(os.path.join(OUT, 'pages_probe.jsonl'), lines=True).url
        s = sample[sample.domain.isin(set(kept)) & ~sample.url.isin(set(done))]
        # Collection rule (fixed 2026-12-08, before labels were built for the full corpus): within each domain,
        # prefer URLs whose path names a mappable section (yield of labels was only ~27% for random article URLs),
        # at most PER_DOMAIN_CAT per (domain, URL category) so one section cannot dominate; fill up with the rest
        # (deterministic order = the index sample's hash order).
        from iab_map import url_categories
        s = s.copy(); s['ucat'] = s.url_path.map(url_categories)
        jobs = {}
        for d, g in s.groupby('domain', sort=False):
            pri = g[g.ucat.notna()].groupby('ucat', group_keys=False).head(PER_DOMAIN_CAT)
            rest = g[~g.index.isin(pri.index)]
            jobs[d] = pd.concat([pri, rest]).head(COLLECT_N)
    print(f'{stage}: {len(jobs)} domains, {sum(len(g) for g in jobs.values())} URLs', flush=True)
    t0, n = time.time(), 0
    with open(os.path.join(OUT, f'pages_{stage}.jsonl'), 'a', encoding='utf-8') as out_f, \
            cf.ThreadPoolExecutor(THREADS) as ex:
        futs = [ex.submit(process_domain, d, g, stage, out_f) for d, g in jobs.items()]
        for i, f in enumerate(cf.as_completed(futs), 1):
            d, k = f.result(); n += k
            if i % 20 == 0:
                print(f'  {i}/{len(jobs)} domains, {n} pages, {n/(time.time()-t0):.1f} pages/s, {STATS}', flush=True)
    print(f'done {stage}: {n} pages in {time.time()-t0:.0f}s', flush=True)
    if stage == 'probe':
        decide_kept()


def decide_kept():
    df = pd.read_json(os.path.join(OUT, 'pages_probe.jsonl'), lines=True)
    df['has_section'] = (df.article_section.str.len() > 0) | (df.og_section.str.len() > 0) | (df.breadcrumbs.str.len() > 0)
    g = df.groupby('domain').agg(n=('url', 'size'), article=('is_article', 'mean'), section=('has_section', 'mean'))
    g['kept'] = (g.n >= 20) & (g.article >= 0.5) & (g.section >= 0.3)
    g.to_csv(os.path.join(OUT, 'domains_probe_stats.csv'))
    g[g.kept].reset_index()[['domain']].to_csv(os.path.join(OUT, 'domains_kept.csv'), index=False)
    print(f'probe: {len(g)} domains probed, {int(g.kept.sum())} kept', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'decide':
        decide_kept()
    else:
        main()
