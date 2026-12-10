// Mapping fidelity and per-page cost on real pages (data/p2/sample.jsonl), in headless Chromium.
// Each page is served at its original URL through request interception; every other request (CSS, images,
// external scripts, ads) is aborted, so pages render offline (unstyled where the CSS is external).
// Output: data/p2/fidelity.jsonl {i, ok, coverage, live_text, extract_ms, v0_ms, v0_words, n_nodes}
const fs = require('fs'), path = require('path'), readline = require('readline');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const P2 = path.join(ROOT, 'data', 'p2');
const LIB = [require.resolve('@mozilla/readability/Readability.js'), path.join(__dirname, '..', 'content.js'), path.join(__dirname, '..', 'viewport.js')]
  .map((f) => fs.readFileSync(f, 'utf8')).join('\n;\n');

(async () => {
  const rows = fs.readFileSync(path.join(P2, 'sample.jsonl'), 'utf8').trim().split('\n').map(JSON.parse);
  const out = fs.createWriteStream(path.join(P2, 'fidelity.jsonl'));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 } });
  for (const r of rows) {
    const page = await ctx.newPage();
    const html = fs.readFileSync(path.join(P2, 'html', r.file), 'utf8');
    await page.route('**/*', (rt) => (rt.request().url() === r.url ? rt.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }) : rt.abort()));
    const rec = { i: r.i, ok: false };
    try {
      await page.goto(r.url, { waitUntil: 'load', timeout: 20000 });
      await page.waitForTimeout(300);
      await page.addScriptTag({ content: LIB });
      Object.assign(rec, await page.evaluate(() => {
        const t0 = performance.now();
        const m = InViewContent.extractMainLive(document, Readability);
        const t1 = performance.now();
        if (!m) return { ok: false, extract_ms: t1 - t0 };
        const v = InViewViewport.V0(m.textNodes, window);
        const t2 = performance.now();
        return { ok: true, coverage: m.coverage, live_text: m.textNodes.map((n) => n.nodeValue).join(' ').replace(/\s+/g, ' ').trim(),
                 extract_ms: t1 - t0, v0_ms: t2 - t1, v0_words: v.text.split(/\s+/).filter(Boolean).length, n_nodes: m.textNodes.length };
      }));
    } catch (e) { rec.error = String(e).slice(0, 200); }
    out.write(JSON.stringify(rec) + '\n');
    await page.close();
    if (r.i % 50 === 0) console.log(r.i, rec.ok, rec.coverage);
  }
  out.end(); await browser.close();
})();
