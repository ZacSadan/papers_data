"""P3 / D3: composite multi-topic pages with known per-block labels.

Each page stacks k ~ U{3..6} gold articles of k different categories, from ONE split (test -> D3-test,
val -> D3-val; the val set is used only to tune tau, delta, lambda). Test composites use only the primary
classes (>= 20 test pages). Each article is cut to a random length of 150-600 words (whole paragraphs).
Four layout templates add realistic clutter whose text is NOT about the page's own categories:
  T1 feed + sidebar ("Trending" links, 300x250 ad), T2 single column with "Related stories" cards and
  leaderboard ads between articles, T3 news with comment threads, sticky header and cookie banner,
  T4 "Up next" infinite-scroll article page with a share rail and a sitemap footer.
Related/trending titles come from other articles of the same split whose label is not on the page.
Each page is assigned one viewport (round robin): 1366x768, 1920x1080, 390x844 (mobile).
Output: data/p3/d3/<set>/<id>.html, data/p3/d3_meta.jsonl {id, set, template, viewport, blocks:[{i,label,url,words}]}
"""
import json, random, html, re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'p3'
N = {'test': 1000, 'val': 200}
SIZES = [(1366, 768, False), (1920, 1080, False), (390, 844, True)]
frozen = json.load(open(ROOT / 'data' / 'p1' / 'd1_test_frozen.json'))
PRIMARY = set(frozen['primary_metric_classes'])
R = random.Random(20261208)
e = html.escape

COMMENTS = ['Great piece, thanks for sharing.', 'I have been waiting for someone to write about this.', 'Not sure I agree with all of it, but well argued.',
            'Can you do a follow-up on this?', 'Shared this with my family.', 'This is exactly what I needed today.', 'First!',
            'The second point is the most important one in my view.', 'Wish there were more details here.', 'Bookmarked for later reading.']
ADS = ['Sponsored: Compare offers and save today', 'Advertisement', 'Sponsored content from our partners', 'Shop the deals of the week',
       'Download our app for breaking alerts', 'Subscribe now: first month free']
NAV = ['Home', 'Latest', 'Video', 'Newsletters', 'Podcasts', 'Events', 'Subscribe', 'Sign in']
FOOT = ['About us', 'Contact', 'Careers at the company', 'Advertise with us', 'Privacy policy', 'Terms of use', 'Cookie settings', 'Accessibility']

CSS = """
*{box-sizing:border-box} body{margin:0;font:17px/1.6 Georgia,serif;color:#222;background:#fff}
header.top{background:#111;color:#fff;padding:10px 20px} header.top a{color:#fff;margin-right:14px;font:14px Arial,sans-serif;text-decoration:none}
.wrap{max-width:1200px;margin:0 auto;padding:0 16px} .post h2{font:700 28px/1.25 Arial,sans-serif;margin:28px 0 6px}
.byline{font:13px Arial,sans-serif;color:#777;margin-bottom:10px} .share{font:13px Arial,sans-serif;color:#999;border-top:1px solid #eee;border-bottom:1px solid #eee;padding:6px 0;margin:14px 0}
.ad{background:#f3f3f3;color:#888;font:13px Arial,sans-serif;display:flex;align-items:center;justify-content:center;margin:20px auto}
.ad.mrec{width:300px;height:250px} .ad.leader{width:100%;max-width:728px;height:90px}
.layout{display:flex;gap:32px} .layout main{flex:1;min-width:0} .layout aside{width:300px;flex:none}
aside h4,.related h4{font:700 15px Arial,sans-serif;text-transform:uppercase;letter-spacing:.05em} aside li{font:15px/1.4 Arial,sans-serif;margin-bottom:10px}
.related{border-top:3px solid #111;margin:30px 0;padding-top:8px} .cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.card{font:14px/1.4 Arial,sans-serif} .card b{display:block;margin-bottom:4px}
.comments{background:#fafafa;padding:12px 16px;margin:16px 0;font:14px/1.5 Arial,sans-serif} .comment{margin:8px 0} .comment i{color:#777}
.sticky{position:sticky;top:0;z-index:5} .cookie{position:fixed;left:0;right:0;bottom:0;background:#fffbe6;border-top:1px solid #e0c000;padding:12px 20px;font:14px Arial,sans-serif;z-index:9}
.upnext{font:700 13px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#c00;border-top:2px solid #c00;margin-top:40px;padding-top:6px}
.rail{position:fixed;left:8px;top:200px;width:44px;font:12px Arial,sans-serif;color:#555} .rail div{margin-bottom:10px}
footer{background:#222;color:#bbb;padding:24px 20px;margin-top:40px;font:14px Arial,sans-serif} footer a{color:#bbb;margin-right:16px}
@media (max-width:800px){ .layout{display:block} .layout aside{width:auto} .cards{grid-template-columns:1fr 1fr} .rail{display:none} .post h2{font-size:22px} }
"""


def cut(text, target):
    paras = [p.strip() for p in text.split('\n') if p.strip()]
    out, n = [], 0
    for p in paras:
        out.append(p); n += len(p.split())
        if n >= target: break
    return out, n


def article_html(i, a):
    body = ''.join(f'<p>{e(p)}</p>' for p in a['paras'])
    return (f'<article class="post" data-block="{i}"><h2>{e(a["title"])}</h2>'
            f'<div class="byline">By Staff Writer &middot; {R.randint(1, 28)} November 2026</div>{body}</article>')


def page_html(tpl, arts, filler):
    t = lambda: e(R.choice(filler)['title'])
    excerpt = lambda: e(' '.join(R.choice(filler)['text'].split()[:18]) + '...')
    nav = ''.join(f'<a href="#">{x}</a>' for x in NAV)
    foot = '<footer>' + ''.join(f'<a href="#">{x}</a>' for x in FOOT) + '<p>&copy; 2026 The Daily Composite. All rights reserved.</p></footer>'
    if tpl == 'T1':
        main = ''.join(article_html(i, a) + '<div class="share">Share: Facebook &middot; X &middot; Email &middot; Copy link</div>' for i, a in enumerate(arts))
        side = '<h4>Trending</h4><ol>' + ''.join(f'<li><a href="#">{t()}</a></li>' for _ in range(6)) + '</ol>' + f'<div class="ad mrec">{R.choice(ADS)}</div>' + \
               '<h4>Most read</h4><ol>' + ''.join(f'<li><a href="#">{t()}</a></li>' for _ in range(5)) + '</ol>'
        body = f'<header class="top">{nav}</header><div class="wrap layout"><main>{main}</main><aside>{side}</aside></div>{foot}'
    elif tpl == 'T2':
        parts = []
        for i, a in enumerate(arts):
            parts.append(article_html(i, a))
            if i < len(arts) - 1:
                cards = ''.join(f'<div class="card"><b><a href="#">{t()}</a></b>{excerpt()}</div>' for _ in range(4))
                parts.append(f'<div class="related"><h4>Related stories</h4><div class="cards">{cards}</div></div><div class="ad leader">{R.choice(ADS)}</div>')
        body = f'<header class="top">{nav}</header><div class="wrap" style="max-width:820px">{"".join(parts)}</div>{foot}'
    elif tpl == 'T3':
        parts = []
        for i, a in enumerate(arts):
            cs = ''.join(f'<div class="comment"><i>reader{R.randint(10, 999)}</i>: {e(c)}</div>' for c in R.sample(COMMENTS, R.randint(3, 5)))
            parts.append(article_html(i, a) + f'<div class="comments"><b>{R.randint(4, 120)} comments</b>{cs}</div>')
        body = (f'<header class="top sticky">{nav}</header><div class="wrap" style="max-width:860px">{"".join(parts)}</div>{foot}'
                '<div class="cookie">We use cookies to personalise content and ads and to analyse our traffic. <a href="#">Accept all</a> <a href="#">Settings</a></div>')
    else:  # T4
        parts = [article_html(0, arts[0])]
        for i, a in enumerate(arts[1:], 1):
            parts.append(f'<div class="upnext">Up next</div><div class="ad leader">{R.choice(ADS)}</div>' + article_html(i, a))
        rail = '<div class="rail"><div>Share</div><div>FB</div><div>X</div><div>Mail</div></div>'
        body = f'<header class="top">{nav}</header>{rail}<div class="wrap" style="max-width:780px">{"".join(parts)}</div>{foot}'
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(arts[0]["title"])} | The Daily Composite</title><style>{CSS}</style></head><body>{body}</body></html>')


def main():
    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet', columns=['url', 'label', 'tier', 'split', 'title', 'text', 'words'])
    meta = open(OUT / 'd3_meta.jsonl', 'w', encoding='utf-8')
    for split, n in N.items():
        pool = d1[(d1.split == split) & (d1.tier == 'gold') & (d1.words >= 150)]
        if split == 'test':
            pool = pool[pool.label.isin(PRIMARY)]
        recs = pool.to_dict('records')
        by_label = {}
        for r in recs:
            r['title'] = re.split(r'\s+[|–—-]\s+', r['title'] or '')[0] or 'Untitled'
            by_label.setdefault(r['label'], []).append(r)
        labels = sorted(by_label)
        w = [len(by_label[l]) ** 0.5 for l in labels]       # sqrt weighting: diverse but not uniform
        used = {}
        (OUT / 'd3' / split).mkdir(parents=True, exist_ok=True)
        for pid in range(n):
            k = R.randint(3, min(6, len(labels)))
            chosen = []
            while len(chosen) < k:
                l = R.choices(labels, w)[0]
                if l not in chosen: chosen.append(l)
            arts = []
            for l in chosen:
                cands = [r for r in by_label[l] if used.get(r['url'], 0) < 2]
                a = R.choice(cands or by_label[l]); used[a['url']] = used.get(a['url'], 0) + 1
                paras, nw = cut(a['text'], R.randint(150, 600))
                arts.append({'title': a['title'], 'paras': paras, 'label': l, 'url': a['url'], 'words': nw})
            filler = [r for r in R.sample(recs, 60) if r['label'] not in chosen]
            tpl = ['T1', 'T2', 'T3', 'T4'][pid % 4]
            vw, vh, mob = SIZES[(pid // 4) % 3]
            pid_s = f'{split}_{pid:04d}'
            (OUT / 'd3' / split / f'{pid_s}.html').write_text(page_html(tpl, arts, filler), encoding='utf-8')
            meta.write(json.dumps({'id': pid_s, 'set': split, 'template': tpl, 'viewport': [vw, vh], 'mobile': mob,
                                   'blocks': [{'i': i, 'label': a['label'], 'url': a['url'], 'words': a['words']} for i, a in enumerate(arts)]}) + '\n')
        print(split, n, 'pages from', len(recs), 'articles,', len(used), 'used')


if __name__ == '__main__':
    main()
