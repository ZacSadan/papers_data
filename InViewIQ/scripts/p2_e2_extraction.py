"""P2 / experiment E2 (extraction part): main-content extraction quality on the WCEB combined benchmark.

Benchmark: Bevendorff et al. web content extraction benchmark (Apache-2.0), 'combined' set = 3,985 pages from
8 source datasets (cetd, cleaneval, cleanportaleval, dragnet, google-trends-2017, l3s-gn1, readability,
scrapinghub = the Zyte article benchmark), each with a plain-text ground truth of the main content.
Extractors: raw (all body text), density (tools/pipeline/density.js), readability (Mozilla Readability 0.6.0,
the extractor of our pipeline), trafilatura (Python, server-side reference).
Metric: token-level precision / recall / F1 per page (multiset overlap of lower-cased \\w+ tokens), averaged over
pages; reported per source dataset, as the mean over datasets, and over all pages with a 95% bootstrap CI.
Paired bootstrap for readability vs. each other extractor (difference of mean F1 over all pages).
Outputs: data/e2/extract_outputs.jsonl, data/e2/e2_results.json, data/e2/e2_results.md
"""
import json, os, re, subprocess, sys, threading, queue, collections, random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / 'data' / 'bench' / 'wceb_combined' / 'combined'
OUT = ROOT / 'data' / 'e2'
WORKER = ROOT / 'tools' / 'extract' / 'e2_worker.js'
N_WORKERS = 6
EXTRACTORS = ['raw', 'density', 'readability', 'trafilatura']
TOK = re.compile(r'\w+', re.U)


def read_html(ds, pid):
    b = (BENCH / 'html' / ds / f'{pid}.html').read_bytes()
    for enc in ('utf-8', 'cp1252'):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode('utf-8', 'replace')


def prf(pred, gold):
    p, g = collections.Counter(TOK.findall(pred.lower())), collections.Counter(TOK.findall(gold.lower()))
    ov = sum((p & g).values()); np_, ng = sum(p.values()), sum(g.values())
    if np_ == 0 and ng == 0:
        return 1.0, 1.0, 1.0
    pr = ov / np_ if np_ else 0.0; rc = ov / ng if ng else 0.0
    return pr, rc, (2 * pr * rc / (pr + rc) if pr + rc else 0.0)


def traf(args):
    import trafilatura
    pid, html = args
    try:
        return pid, trafilatura.extract(html, include_comments=False, include_tables=True, favor_precision=False) or ''
    except Exception:
        return pid, ''


def run_node(items):
    inq, res = queue.Queue(maxsize=64), {}
    lock = threading.Lock()

    def loop():
        proc = subprocess.Popen(['node', str(WORKER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                text=True, encoding='utf-8', bufsize=1)
        while True:
            it = inq.get()
            if it is None:
                proc.stdin.close(); proc.wait(); return
            proc.stdin.write(json.dumps({'id': it[0], 'html': it[1]}) + '\n'); proc.stdin.flush()
            r = json.loads(proc.stdout.readline())
            with lock:
                res[r['id']] = r
    ths = [threading.Thread(target=loop, daemon=True) for _ in range(N_WORKERS)]
    for t in ths: t.start()
    for it in items: inq.put(it)
    for _ in ths: inq.put(None)
    for t in ths: t.join()
    return res


def boot_ci(xs, n=1000, seed=0):
    r = random.Random(seed); k = len(xs)
    ms = sorted(sum(xs[r.randrange(k)] for _ in range(k)) / k for _ in range(n))
    return [round(ms[int(.025 * n)], 4), round(ms[int(.975 * n)], 4)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for f in sorted((BENCH / 'ground-truth').glob('*.jsonl')):
        for l in open(f, encoding='utf-8'):
            g = json.loads(l); pages.append((f.stem, g['page_id'], g.get('plaintext') or ''))
    print(f'{len(pages)} pages', flush=True)
    outp = OUT / 'extract_outputs.jsonl'
    if not outp.exists():
        htmls = {pid: read_html(ds, pid) for ds, pid, _ in pages}
        node = run_node(list(htmls.items()))
        print('node done', flush=True)
        with ProcessPoolExecutor(6) as ex:
            tr = dict(ex.map(traf, htmls.items(), chunksize=16))
        print('trafilatura done', flush=True)
        with open(outp, 'w', encoding='utf-8') as fo:
            for ds, pid, _ in pages:
                n = node.get(pid, {})
                fo.write(json.dumps({'ds': ds, 'id': pid, 'raw': n.get('raw', ''), 'density': n.get('density', ''),
                                     'readability': n.get('readability', ''), 'trafilatura': tr.get(pid, '')},
                                    ensure_ascii=False) + '\n')
    outs = {json.loads(l)['id']: json.loads(l) for l in open(outp, encoding='utf-8')}
    scores = {e: [] for e in EXTRACTORS}; by_ds = collections.defaultdict(lambda: {e: [] for e in EXTRACTORS})
    for ds, pid, gold in pages:
        for e in EXTRACTORS:
            s = prf(outs[pid][e], gold); scores[e].append(s); by_ds[ds][e].append(s)
    mean = lambda v, i: round(sum(x[i] for x in v) / len(v), 4)
    res = {'n_pages': len(pages), 'overall': {}, 'per_dataset': {}, 'paired_vs_readability': {}}
    for e in EXTRACTORS:
        f1 = [x[2] for x in scores[e]]
        res['overall'][e] = dict(P=mean(scores[e], 0), R=mean(scores[e], 1), F1=mean(scores[e], 2), F1_ci=boot_ci(f1),
                                 F1_mean_over_datasets=round(sum(mean(by_ds[d][e], 2) for d in by_ds) / len(by_ds), 4))
    for d in sorted(by_ds):
        res['per_dataset'][d] = {'n': len(by_ds[d]['raw']), **{e: mean(by_ds[d][e], 2) for e in EXTRACTORS}}
    rd = [x[2] for x in scores['readability']]
    for e in EXTRACTORS:
        if e != 'readability':
            diff = [a - b[2] for a, b in zip(rd, scores[e])]
            res['paired_vs_readability'][e] = dict(mean_diff=round(sum(diff) / len(diff), 4), ci=boot_ci(diff))
    (OUT / 'e2_results.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    md = ['# E2 extraction (WCEB combined)', '', '| extractor | P | R | F1 | 95% CI | F1 mean over datasets |', '|---|---|---|---|---|---|']
    md += [f"| {e} | {v['P']} | {v['R']} | {v['F1']} | {v['F1_ci']} | {v['F1_mean_over_datasets']} |" for e, v in res['overall'].items()]
    md += ['', '| dataset | n | ' + ' | '.join(EXTRACTORS) + ' |', '|---|---|' + '---|' * len(EXTRACTORS)]
    md += [f"| {d} | {v['n']} | " + ' | '.join(str(v[e]) for e in EXTRACTORS) + ' |' for d, v in res['per_dataset'].items()]
    md += ['', 'readability minus other (mean F1 difference, 95% CI):'] + [f'- {e}: {v}' for e, v in res['paired_vs_readability'].items()]
    (OUT / 'e2_results.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
