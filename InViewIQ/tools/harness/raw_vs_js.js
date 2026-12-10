// Claim test: does a crawler that does not run JavaScript see the same text as the reader's browser?
// For each D4/D4x page in the evaluation, load the live URL twice at the same moment in the same headless Chromium:
// once with JavaScript disabled (what a plain HTML crawler gets) and once with JavaScript enabled (what the browser shows).
// Text = document.body.innerText in both cases (same extractor; only JS differs). Desktop viewport 1366x768.
// Usage: node raw_vs_js.js <ids.txt> <out.jsonl>   (ids: d4_003, d4x_0012, ...; resumable)
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..', '..');
const [idsFile, outFile] = process.argv.slice(2);
const snap = {};
for (const [set, f] of [['d4', 'd4_snap.jsonl'], ['d4x', 'd4x_snap.jsonl']]) {
  for (const l of fs.readFileSync(path.join(ROOT, 'data', 'p3', f), 'utf8').trim().split('\n')) {
    const r = JSON.parse(l); snap[`${set}_${r.pid}`] = r.final_url || r.url;
  }
}
const url = (id) => { const [set, n] = id.split('_'); return snap[`${set}_${Number(n)}`]; };
(async () => {
  const ids = fs.readFileSync(idsFile, 'utf8').trim().split(/\s+/);
  const done = new Set(fs.existsSync(outFile) ? fs.readFileSync(outFile, 'utf8').trim().split('\n').filter(Boolean).map((l) => JSON.parse(l).id) : []);
  const browser = await chromium.launch({ headless: true });
  const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
  const ctxNo = await browser.newContext({ javaScriptEnabled: false, userAgent: UA, viewport: { width: 1366, height: 768 } });
  const ctxJs = await browser.newContext({ javaScriptEnabled: true, userAgent: UA, viewport: { width: 1366, height: 768 } });
  const out = fs.createWriteStream(outFile, { flags: 'a' });
  const grab = async (ctx, u, js) => {
    const p = await ctx.newPage();
    try {
      const resp = await p.goto(u, { waitUntil: 'load', timeout: 45000 });
      if (js) { await p.waitForTimeout(4000); await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await p.waitForTimeout(2000); }
      const text = await p.evaluate(() => (document.body ? document.body.innerText : ''));
      return { status: resp ? resp.status() : null, text };
    } catch (e) { return { err: String(e).slice(0, 150), text: '' }; } finally { await p.close(); }
  };
  for (const id of ids) {
    if (done.has(id)) continue;
    const u = url(id);
    const [no, js] = await Promise.all([grab(ctxNo, u, false), grab(ctxJs, u, true)]);
    out.write(JSON.stringify({ id, url: u, nojs: no, js }) + '\n');
    console.log(id, no.text.split(/\s+/).filter(Boolean).length, js.text.split(/\s+/).filter(Boolean).length, no.err || js.err || '');
  }
  out.end(); await browser.close();
})();
