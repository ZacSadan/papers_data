"""Shared helpers: fetch WARC records from Common Crawl by byte range and parse editorial signals."""
import gzip, io, json, re, time, threading
from urllib.parse import urlsplit, unquote
import requests
from lxml import html as lxml_html
from warcio.archiveiterator import ArchiveIterator

UA = {'User-Agent': 'InViewNLP-research/0.1 (academic research script)'}
BASE = 'https://data.commoncrawl.org/'
_local = threading.local()


def session():
    if not hasattr(_local, 's'):
        s = requests.Session(); s.headers.update(UA)
        a = requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=4)
        s.mount('https://', a); _local.s = s
    return _local.s


_block = {'until': 0.0}
_block_lock = threading.Lock()
STATS = {'ok': 0, 'blocked_403': 0, 'missing_404': 0, 'failed': 0}


def fetch_record(filename, offset, length, tries=6, max_blocks=24):
    """Return the raw gzipped WARC record bytes (a valid gzip member).
    HTTP 403 from data.commoncrawl.org means rate limiting (not a missing file): every thread pauses
    for BLOCK_WAIT seconds and the request is retried, so no page is silently dropped during a block."""
    offset, length = int(offset), int(length)
    hdr = {'Range': f'bytes={offset}-{offset + length - 1}'}
    i = blocks = 0
    while i < tries:
        wait = _block['until'] - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            r = session().get(BASE + filename, headers=hdr, timeout=60)
            if r.status_code == 206 and len(r.content) == length:
                STATS['ok'] += 1
                return r.content
            if r.status_code == 404:
                STATS['missing_404'] += 1
                return None
            if r.status_code == 403:
                STATS['blocked_403'] += 1
                blocks += 1
                if blocks > max_blocks:
                    break
                with _block_lock:
                    if _block['until'] < time.time():
                        _block['until'] = time.time() + 300
                        print(f'  [403] Common Crawl rate limit: pausing all threads 300s ({time.strftime("%H:%M")})', flush=True)
                continue
        except requests.RequestException:
            pass
        i += 1
        time.sleep(min(60, 2 ** i))
    STATS['failed'] += 1
    return None


def record_html(raw):
    """Parse one gzipped WARC record -> (target_uri, html_bytes) or (None, None)."""
    for rec in ArchiveIterator(io.BytesIO(raw)):
        if rec.rec_type == 'response':
            return rec.rec_headers.get_header('WARC-Target-URI'), rec.content_stream().read()
    return None, None


# ---------- editorial signals ----------
ARTICLE_TYPES = {'newsarticle', 'article', 'reportagenewsarticle', 'analysisnewsarticle', 'opinionnewsarticle',
                 'blogposting', 'reviewnewsarticle', 'backgroundnewsarticle', 'techarticle', 'report', 'liveblogposting'}


def _walk_jsonld(obj, out):
    if isinstance(obj, list):
        for x in obj: _walk_jsonld(x, out)
    elif isinstance(obj, dict):
        t = obj.get('@type')
        types = [t] if isinstance(t, str) else (t or [])
        types = {str(x).lower() for x in types}
        if types & ARTICLE_TYPES:
            out['is_article'] = True
            sec = obj.get('articleSection')
            if sec:
                secs = sec if isinstance(sec, list) else [sec]
                out['article_section'] += [str(s) for s in secs if isinstance(s, (str, int))]
        if 'breadcrumblist' in types:
            items = obj.get('itemListElement') or []
            names = []
            for it in items if isinstance(items, list) else [items]:
                if isinstance(it, dict):
                    nm = it.get('name')
                    if not nm and isinstance(it.get('item'), dict):
                        nm = it['item'].get('name')
                    pos = it.get('position', 0)
                    if nm: names.append((int(pos) if str(pos).isdigit() else 0, str(nm)))
            out['breadcrumbs'].append([n for _, n in sorted(names)])
        for k in ('@graph', 'mainEntity', 'mainEntityOfPage', 'hasPart'):
            if k in obj: _walk_jsonld(obj[k], out)


def url_section(url):
    path = unquote(urlsplit(url).path)
    segs = [s for s in path.split('/') if s]
    # first segment that is not a language/edition code or a date part
    for s in segs[:-1] if len(segs) > 1 else []:
        sl = s.lower()
        if re.fullmatch(r'\d+', sl) or re.fullmatch(r'[a-z]{2}(-[a-z]{2})?', sl) or sl in {'news', 'article', 'articles', 'story', 'stories', 'amp', 'www'}:
            continue
        return sl
    return None


def extract_signals(url, html_bytes):
    out = {'is_article': False, 'article_section': [], 'breadcrumbs': [], 'og_section': [], 'og_type': None,
           'title': None, 'lang_attr': None, 'parsely_section': None, 'url_section': url_section(url)}
    try:
        doc = lxml_html.fromstring(html_bytes)
    except Exception:
        return out
    out['lang_attr'] = (doc.get('lang') or '').lower()[:10] or None
    t = doc.find('.//title')
    out['title'] = (t.text_content().strip()[:300] if t is not None else None)
    for m in doc.iter('meta'):
        p = (m.get('property') or m.get('name') or '').lower()
        c = (m.get('content') or '').strip()
        if not c: continue
        if p == 'article:section': out['og_section'].append(c)
        elif p == 'og:type': out['og_type'] = c.lower()
        elif p == 'parsely-section': out['parsely_section'] = c
    for el in doc.xpath('//*[@itemprop="articleSection"]'):
        v = (el.get('content') or el.text_content() or '').strip()
        if v: out['article_section'].append(v)
    for s in doc.xpath('//script[@type="application/ld+json"]'):
        txt = (s.text or '').strip()
        if not txt: continue
        try:
            _walk_jsonld(json.loads(txt), out)
        except Exception:
            continue
    if out['og_type'] == 'article':
        out['is_article'] = True
    out['article_section'] = list(dict.fromkeys(x.strip() for x in out['article_section'] if x.strip()))[:5]
    out['og_section'] = list(dict.fromkeys(out['og_section']))[:5]
    return out


ARTICLE_URL_EXCLUDE = re.compile(r'/(tag|tags|topic|topics|author|authors|search|page|category|categories|video|videos|gallery|galleries|podcast|podcasts|live|newsletters?|subscribe|login|account|about|contact|privacy|terms)(/|$)', re.I)


def is_article_like(url_path):
    """Cheap URL filter before fetching: a slug-like last segment, not a listing/utility page."""
    if not url_path or ARTICLE_URL_EXCLUDE.search(url_path):
        return False
    segs = [s for s in url_path.split('/') if s]
    if not segs: return False
    last = re.sub(r'\.(html?|php|aspx?)$', '', segs[-1].lower())
    words = [w for w in re.split(r'[-_]', last) if w and not w.isdigit()]
    return len(words) >= 4 or (len(segs) >= 3 and len(last) >= 20)


_META_CHARSET = re.compile(rb'<meta[^>]+charset=["\']?\s*([A-Za-z0-9_\-]+)', re.I)


def record_html_text(raw):
    """Like record_html, but returns (uri, str) decoded with the declared charset
    (HTTP Content-Type, then <meta charset>), falling back to UTF-8 and then cp1252."""
    for rec in ArchiveIterator(io.BytesIO(raw)):
        if rec.rec_type != 'response':
            continue
        uri = rec.rec_headers.get_header('WARC-Target-URI')
        body = rec.content_stream().read()
        cands = []
        ct = rec.http_headers.get_header('Content-Type') if rec.http_headers else None
        if ct and 'charset=' in ct.lower():
            cands.append(ct.lower().split('charset=')[-1].split(';')[0].strip(' "\''))
        m = _META_CHARSET.search(body[:4096])
        if m:
            cands.append(m.group(1).decode('ascii', 'ignore').lower())
        for enc in cands + ['utf-8']:
            try:
                return uri, body.decode(enc)
            except (LookupError, UnicodeDecodeError):
                continue
        return uri, body.decode('cp1252', errors='replace')
    return None, None
