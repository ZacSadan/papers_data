"""P1 step 5: main-content text for every collected page (Mozilla Readability via Node, as in the browser).

Reads data/p1/pages_*.jsonl, decodes each stored WARC record (warcio), sends HTML to a pool of Node
readability workers, writes data/p1/text.jsonl: {url, domain, ok, title, text, words, lang, lang_conf}.
Resumable: URLs already in text.jsonl are skipped.
"""
import glob, json, os, subprocess, sys, threading, queue
import py3langid as langid
sys.path.insert(0, os.path.dirname(__file__))
from cc_fetch import record_html_text

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
P1 = os.path.join(ROOT, 'data', 'p1')
WORKER = os.path.join(ROOT, 'tools', 'extract', 'readability_worker.js')
N_WORKERS = 6
MAX_HTML = 3_000_000


def pages():
    for f in sorted(glob.glob(os.path.join(P1, 'pages_*.jsonl'))):
        with open(f, encoding='utf-8') as fh:
            for line in fh:
                yield json.loads(line)


def read_html(p):
    with open(os.path.join(P1, 'warc', f"{p['domain']}.warc.gz"), 'rb') as f:
        f.seek(p['local_offset']); raw = f.read(p['warc_length'])
    _, text = record_html_text(raw)
    return text


def worker_loop(inq, outq):
    proc = subprocess.Popen(['node', WORKER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            text=True, encoding='utf-8', bufsize=1)
    while True:
        item = inq.get()
        if item is None:
            proc.stdin.close(); proc.wait(); return
        p, html = item
        proc.stdin.write(json.dumps({'id': p['url'], 'url': p['url'], 'html': html}) + '\n'); proc.stdin.flush()
        res = json.loads(proc.stdout.readline())
        outq.put((p, res))


def main():
    out_path = os.path.join(P1, 'text.jsonl')
    done = set()
    if os.path.exists(out_path):
        with open(out_path, encoding='utf-8') as fh:
            done = {json.loads(l)['url'] for l in fh}
    todo = [p for p in pages() if p['url'] not in done]
    print(f'{len(todo)} pages to extract ({len(done)} done)', flush=True)
    inq, outq = queue.Queue(maxsize=64), queue.Queue()
    ths = [threading.Thread(target=worker_loop, args=(inq, outq), daemon=True) for _ in range(N_WORKERS)]
    for t in ths: t.start()

    def feed():
        for p in todo:
            html = read_html(p)
            if html is None or len(html) > MAX_HTML:
                outq.put((p, {'ok': False, 'error': 'no html or too large'})); continue
            inq.put((p, html))
        for _ in ths: inq.put(None)
    threading.Thread(target=feed, daemon=True).start()

    with open(out_path, 'a', encoding='utf-8') as out:
        for i in range(1, len(todo) + 1):
            p, r = outq.get()
            rec = {'url': p['url'], 'domain': p['domain'], 'ok': r.get('ok', False), 'title': r.get('title'),
                   'words': r.get('words', 0), 'text': r.get('text')}
            if rec['text']:
                lang, conf = langid.classify(rec['text'][:2000]); rec['lang'], rec['lang_conf'] = lang, float(conf)
            out.write(json.dumps(rec, ensure_ascii=False) + '\n')
            if i % 2000 == 0:
                print(f'  {i}/{len(todo)}', flush=True)
    print('done', flush=True)


if __name__ == '__main__':
    main()
