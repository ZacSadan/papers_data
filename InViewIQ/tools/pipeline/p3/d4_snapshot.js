// P3 / D4 step 2: load each real page LIVE (full CSS, scripts), trigger lazy loading by scrolling, and save an
// MHTML snapshot (Chrome DevTools Page.captureSnapshot) so later viewport rendering is reproducible offline.
// Also records the page's same-site article-like links and a first-screen screenshot.
// In: data/p3/d4_pages.jsonl   Out: data/p3/d4/<pid>.mhtml, <pid>.jpg, data/p3/d4_snap.jsonl
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..', '..');
// Usage: node d4_snapshot.js [tag]   tag 'd4' (default) or 'd4x' -> data/p3/<tag>_pages.jsonl, <tag>/, <tag>_snap.jsonl
const TAG = process.argv[2] || 'd4';
const P3 = path.join(ROOT, 'data', 'p3'), DIR = path.join(P3, TAG);
fs.mkdirSync(DIR, { recursive: true });
const CONC = 4;

// Same rule as scripts/cc_fetch.py is_article_like (kept in sync by hand).
const EXCL = /\/(tag|tags|topic|topics|author|authors|search|page|category|categories|video|videos|gallery|galleries|podcast|podcasts|live|newsletters?|subscribe|login|account|about|contact|privacy|terms)(\/|$)/i;
function isArticleLike(p) {
  if (!p || EXCL.test(p)) return false;
  const segs = p.split('/').filter(Boolean); if (!segs.length) return false;
  const last = segs[segs.length - 1].toLowerCase().replace(/\.(html?|php|aspx?)$/, '');
  const words = last.split(/[-_]/).filter((w) => w && !/^\d+$/.test(w));
  return words.length >= 4 || (segs.length >= 3 && last.length >= 20);
}

async function snap(browser, p) {
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 }, locale: 'en-US' });
  const page = await ctx.newPage();
  const rec = { pid: p.pid, url: p.url, ok: false };
  try {
    const resp = await page.goto(p.url, { waitUntil: 'load', timeout: 45000 });
    rec.status = resp ? resp.status() : null; rec.final_url = page.url();
    await page.waitForTimeout(2000);
    for (let i = 0; i < 25; i++) {                    // scroll down to trigger lazy loading (max 25 screens)
      const done = await page.evaluate(() => { window.scrollBy(0, innerHeight * 0.8); return innerHeight + scrollY >= document.body.scrollHeight - 5; });
      await page.waitForTimeout(350);
      if (done) break;
    }
    await page.evaluate(() => window.scrollTo(0, 0)); await page.waitForTimeout(1000);
    await page.screenshot({ path: path.join(DIR, `${p.pid}.jpg`), type: 'jpeg', quality: 60 });
    const host = new URL(page.url()).hostname.replace(/^www\./, '');
    rec.links = await page.evaluate(() => [...document.querySelectorAll('a[href]')].map((a) => a.href));
    rec.links = [...new Set(rec.links.map((h) => h.split('#')[0]))].filter((h) => {
      try { const u = new URL(h); return u.hostname.replace(/^www\./, '') === host && isArticleLike(u.pathname); } catch { return false; }
    });
    rec.height = await page.evaluate(() => document.documentElement.scrollHeight);
    const cdp = await ctx.newCDPSession(page);
    const { data } = await cdp.send('Page.captureSnapshot', { format: 'mhtml' });
    fs.writeFileSync(path.join(DIR, `${p.pid}.mhtml`), data);
    rec.mhtml_bytes = data.length; rec.ok = rec.status >= 200 && rec.status < 400;
  } catch (e) { rec.error = String(e).slice(0, 200); }
  await ctx.close();
  return rec;
}

(async () => {
  const pages = fs.readFileSync(path.join(P3, `${TAG}_pages.jsonl`), 'utf8').trim().split('\n').map(JSON.parse);
  const outPath = path.join(P3, `${TAG}_snap.jsonl`);
  const done = new Set(fs.existsSync(outPath) ? fs.readFileSync(outPath, 'utf8').trim().split('\n').filter(Boolean).map((l) => JSON.parse(l).pid) : []);
  const todo = pages.filter((p) => !done.has(p.pid));
  const out = fs.createWriteStream(outPath, { flags: 'a' });
  const browser = await chromium.launch();
  let k = 0;
  async function worker() {
    while (k < todo.length) {
      const p = todo[k++];
      const r = await snap(browser, p);
      out.write(JSON.stringify(r) + '\n');
      console.log(p.pid, r.ok, r.status, (r.links || []).length, 'links', r.error || '');
    }
  }
  await Promise.all(Array.from({ length: CONC }, worker));
  out.end(); await browser.close();
})();
