// P3: render pages and record, for every scroll position (every half viewport height), the viewport label by the
// area rule and the text of each input condition. Used for D3 (composite pages) and D4 (real-page snapshots).
// Usage: node p3/render_viewports.js <jobs.jsonl> <out_prefix>
//   job: {id, set, file (abs path .html/.mhtml), viewport:[w,h], mobile, kind:'d3'|'d4',
//         labels: d3 -> {blockIndex: label} ; d4 -> {articleUrl: label|null} }
// Out: <out_prefix>_viewports.jsonl  {id, set, vw, vh, k, y, areas:{label:px}, main_px, label, share, texts:{...}}
//      <out_prefix>_pages.jsonl      {id, set, vw, vh, height, n_blocks, readability_ok, coverage, title, full:{read, all, dens}}
// Area rule (paper, Sec. "Viewport ground truth"): label = argmax_c visible area of blocks labelled c; share = that
// area / visible area of all main-content blocks (unlabelled D4 teasers count as 'UNK'). The renderer stores all
// areas; the rho threshold is applied at analysis time.
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const LIB = [require.resolve('@mozilla/readability/Readability.js'), ...['content.js', 'viewport.js', 'density.js'].map((f) => path.join(__dirname, '..', f))]
  .map((f) => fs.readFileSync(f, 'utf8')).join('\n;\n');
const MAX_POS = 40, CONC = 4;

function inPage(cfg) {
  const norm = (s) => s.replace(/\s+/g, ' ').trim();
  const join = (nodes) => norm(nodes.map((n) => n.nodeValue).join(' '));
  const m = InViewContent.extractMainLive(document, Readability);
  const readNodes = m ? m.textNodes : [];
  const allNodes = InViewContent.allTextNodes(document.body);
  const densNodes = InViewDensity.densityNodes(document);

  let blocks = [];
  if (cfg.kind === 'd3') {
    blocks = [...document.querySelectorAll('article[data-block]')].map((el) => ({ el, label: cfg.labels[el.dataset.block] }));
  } else {
    const key = (h) => h.split('#')[0];
    const anchors = [...document.querySelectorAll('a[href]')].filter((a) => key(a.href) in cfg.labels);
    const urlsIn = (el) => new Set([...el.querySelectorAll('a[href]')].map((a) => key(a.href)).filter((u) => u in cfg.labels));
    const cards = new Map();
    for (const a of anchors) {
      const u = key(a.href); let el = a;
      while (el.parentElement && el.parentElement !== document.body) {
        const p = el.parentElement, us = urlsIn(p);
        if (us.size > 1 || (us.size === 1 && !us.has(u))) break;     // parent holds another article's link
        if (p.getBoundingClientRect().height > 700) break;            // not a teaser card any more
        el = p;
      }
      const r = el.getBoundingClientRect();
      if (r.width * r.height < 2000) continue;                         // invisible / tiny link
      if (!cards.has(el)) cards.set(el, { el, label: cfg.labels[u] || 'UNK' });
    }
    blocks = [...cards.values()].filter((b) => ![...cards.keys()].some((o) => o !== b.el && b.el.contains(o)));
  }
  const H = Math.max(document.documentElement.scrollHeight, document.body.scrollHeight);
  return { blocksN: blocks.length, H, readability_ok: !!m, coverage: m ? m.coverage : 0, title: document.title,
           full: { read: join(readNodes), all: join(allNodes), dens: join(densNodes) },
           _state: (window.__iv = { readNodes, allNodes, densNodes, blocks }) && 1 };
}

function atScroll(y) {
  // synchronous on purpose: in sandboxed MHTML documents rAF/timer callbacks never fire; layout queries
  // (getBoundingClientRect / getClientRects) force a synchronous layout after scrollTo anyway.
  window.scrollTo(0, y);
  const { readNodes, allNodes, densNodes, blocks } = window.__iv;
  const W = innerWidth, Hh = innerHeight, vp = { left: 0, top: 0, right: W, bottom: Hh };
  const areas = {}; let main = 0;
  for (const b of blocks) {
    const r = b.el.getBoundingClientRect();
    const a = Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, Hh) - Math.max(r.top, 0));
    if (a > 0) { areas[b.label] = (areas[b.label] || 0) + a; main += a; }
  }
  let label = null, best = 0;
  for (const [c, a] of Object.entries(areas)) if (a > best) { best = a; label = c; }
  const V = InViewViewport, t = (x) => x.text;
  return {
    y: scrollY, areas, main_px: main, vp_px: W * Hh, label, share: main ? best / main : 0,
    texts: {
      v0_read: t(V.V0(readNodes, window)), v0_read_t50: t(V.V0(readNodes, window, { tau: 0.5 })),
      v1_read_d50: t(V.V1(readNodes, window, 0.5)), v1_read_d100: t(V.V1(readNodes, window, 1.0)),
      v0_all: t(V.V0(allNodes, window)), v1_all_d50: t(V.V1(allNodes, window, 0.5)),
      v0_dens: t(V.V0(densNodes, window)),
    },
  };
}

(async () => {
  const [jobsFile, prefix] = process.argv.slice(2);
  const jobs = fs.readFileSync(jobsFile, 'utf8').trim().split('\n').map(JSON.parse);
  const vpOut = prefix + '_viewports.jsonl', pgOut = prefix + '_pages.jsonl';
  const done = new Set(fs.existsSync(pgOut) ? fs.readFileSync(pgOut, 'utf8').trim().split('\n').filter(Boolean)
    .map((l) => { const r = JSON.parse(l); return `${r.id}|${r.vw}`; }) : []);
  const todo = jobs.filter((j) => !done.has(`${j.id}|${j.viewport[0]}`));
  const fv = fs.createWriteStream(vpOut, { flags: 'a' }), fp = fs.createWriteStream(pgOut, { flags: 'a' });
  const browser = await chromium.launch();
  let k = 0, n = 0;
  async function worker() {
    while (k < todo.length) {
      const j = todo[k++];
      const ctx = await browser.newContext({ viewport: { width: j.viewport[0], height: j.viewport[1] }, isMobile: !!j.mobile, hasTouch: !!j.mobile, javaScriptEnabled: true });
      // offline: only the local file itself may load
      await ctx.route('**/*', (r) => (r.request().url().startsWith('file:') ? r.continue() : r.abort()));
      const page = await ctx.newPage();
      const base = { id: j.id, set: j.set, vw: j.viewport[0], vh: j.viewport[1] };
      try {
        await page.goto(pathToFileURL(j.file).href, { waitUntil: 'load', timeout: 60000 });
        await page.waitForTimeout(300);
        await page.evaluate(LIB + '\n;0');   // not addScriptTag: MHTML documents are sandboxed (scripts blocked)
        const info = await page.evaluate(inPage, { kind: j.kind, labels: j.labels });
        delete info._state;
        fp.write(JSON.stringify({ ...base, height: info.H, n_blocks: info.blocksN, readability_ok: info.readability_ok, coverage: info.coverage, title: info.title, full: info.full }) + '\n');
        const step = j.viewport[1] / 2, last = Math.max(0, info.H - j.viewport[1]);
        for (let p = 0, y = 0; p < MAX_POS && y <= last + 1; p++, y += step) {
          const v = await page.evaluate(atScroll, Math.round(y));
          fv.write(JSON.stringify({ ...base, k: p, ...v }) + '\n');
        }
      } catch (e) { fp.write(JSON.stringify({ ...base, error: String(e).slice(0, 200) }) + '\n'); }
      await ctx.close();
      if (++n % 50 === 0) console.log(n, '/', todo.length);
    }
  }
  await Promise.all(Array.from({ length: CONC }, worker));
  fv.end(); fp.end(); await browser.close(); console.log('done', n);
})();
