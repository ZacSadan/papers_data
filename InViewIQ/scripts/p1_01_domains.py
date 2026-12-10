"""P1 step 1: candidate publisher domains (rules fixed before looking at any labels).

Rule:
  1. Wikidata items that are a newspaper / news website / online newspaper / magazine /
     news magazine / news agency (direct P31), with an official website (P856), and either
     language of work = English (P407) or country of origin (P495) in an English-speaking country.
  2. Registered domain of the official website must be in the Tranco top-1M list; keep rank <= MAX_RANK.
  3. Deduplicate by registered domain; drop known non-publisher platforms (PLATFORM_BLOCKLIST).
Output: data/p1/domains_candidates.csv  (domain, tranco_rank, wikidata_ids, labels)
"""
import csv, io, json, os, sys, time, zipfile
import requests, tldextract

OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'p1')
UA = {'User-Agent': 'InViewNLP-research/0.1 (academic research script)'}
MAX_RANK = 200_000
TYPES = {
    'Q11032': 'newspaper', 'Q1153191': 'online newspaper', 'Q1110794': 'daily newspaper',
    'Q41298': 'magazine', 'Q1684600': 'news magazine', 'Q192283': 'news agency',
    'Q17232649': 'news website', 'Q35127': 'website',  # 'website' only combined with news genre below
}
COUNTRIES = ['Q30', 'Q145', 'Q16', 'Q408', 'Q27', 'Q664', 'Q21', 'Q22', 'Q25', 'Q26']  # US UK CA AU IE NZ ENG SCO WAL NI
PLATFORM_BLOCKLIST = {'google.com', 'youtube.com', 'facebook.com', 'twitter.com', 'x.com', 'wikipedia.org',
                      'medium.com', 'substack.com', 'blogspot.com', 'wordpress.com', 'archive.org', 'yahoo.com',
                      'msn.com', 'apple.com', 'amazon.com', 'issuu.com', 'tumblr.com', 'instagram.com'}

QUERY = """
SELECT ?item ?itemLabel ?type ?site WHERE {
  VALUES ?type { %TYPES% }
  ?item wdt:P31 ?type ; wdt:P856 ?site .
  { ?item wdt:P407 wd:Q1860 } UNION { VALUES ?c { %COUNTRIES% } ?item wdt:P495 ?c }
  FILTER NOT EXISTS { ?item wdt:P576 ?dissolved }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}"""


def wikidata():
    types = [t for t in TYPES if t != 'Q35127']
    q = QUERY.replace('%TYPES%', ' '.join('wd:' + t for t in types)).replace(
        '%COUNTRIES%', ' '.join('wd:' + c for c in COUNTRIES))
    r = requests.get('https://query.wikidata.org/sparql', params={'query': q, 'format': 'json'},
                     headers=UA, timeout=300)
    r.raise_for_status()
    return r.json()['results']['bindings']


def tranco():
    meta = requests.get('https://tranco-list.eu/api/lists/date/latest', headers=UA, timeout=60).json()
    lid = meta['list_id']
    z = requests.get(f'https://tranco-list.eu/download_daily/{lid}', headers=UA, timeout=300)
    if z.status_code != 200 or not z.content.startswith(b'PK'):
        z = requests.get('https://tranco-list.eu/top-1m.csv.zip', headers=UA, timeout=300)
    zf = zipfile.ZipFile(io.BytesIO(z.content))
    rows = zf.read(zf.namelist()[0]).decode().splitlines()
    ranks = {}
    for line in rows:
        rk, dom = line.split(',')
        ranks.setdefault(dom.strip().lower(), int(rk))
    return lid, meta, ranks


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    wd = wikidata()
    print('wikidata rows', len(wd))
    lid, meta, ranks = tranco()
    print('tranco list', lid, len(ranks))
    ext = tldextract.TLDExtract(suffix_list_urls=())  # use bundled public-suffix snapshot (reproducible)
    by_dom = {}
    for b in wd:
        e = ext(b['site']['value'])
        if not e.domain or not e.suffix:
            continue
        dom = f'{e.domain}.{e.suffix}'.lower()
        if dom in PLATFORM_BLOCKLIST or e.subdomain not in ('', 'www'):
            continue  # subdomain sites (e.g. x.blogspot.com, edition.cnn.com) skipped for clean domain splits
        rk = ranks.get(dom)
        if rk is None or rk > MAX_RANK:
            continue
        d = by_dom.setdefault(dom, {'domain': dom, 'tranco_rank': rk, 'wikidata_ids': set(), 'labels': set(), 'types': set()})
        d['wikidata_ids'].add(b['item']['value'].rsplit('/', 1)[1])
        d['labels'].add(b.get('itemLabel', {}).get('value', ''))
        d['types'].add(TYPES.get(b['type']['value'].rsplit('/', 1)[1], ''))
    rows = sorted(by_dom.values(), key=lambda d: d['tranco_rank'])
    path = os.path.join(OUT_DIR, 'domains_candidates.csv')
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['domain', 'tranco_rank', 'wikidata_ids', 'labels', 'types'])
        for d in rows:
            w.writerow([d['domain'], d['tranco_rank'], ';'.join(sorted(d['wikidata_ids'])),
                        ';'.join(sorted(d['labels']))[:200], ';'.join(sorted(d['types']))])
    with open(os.path.join(OUT_DIR, 'domains_provenance.json'), 'w') as f:
        json.dump({'tranco_list_id': lid, 'tranco_meta': meta, 'wikidata_rows': len(wd),
                   'max_rank': MAX_RANK, 'run_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   'n_domains': len(rows)}, f, indent=1, default=str)
    print('domains', len(rows), '->', path)


if __name__ == '__main__':
    main()
