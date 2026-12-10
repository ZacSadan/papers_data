// P5 driver for S6 (WebLLM), derived from run_s5.js: installed Chrome (channel 'chrome', headed) with a DEDICATED profile
// (data/p5/chrome-profile, never the user's own), the local harness page, and a list of items.
// Usage: node run_s5.js <items.jsonl> <out_prefix> [--info-only]
// Writes <out_prefix>.jsonl (one row per item) and <out_prefix>_summary.json.
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..');
const PROFILE = path.join(ROOT, 'data', 'p5', 'chrome-profile-s6');
const [itemsFile, outPrefix, flag] = process.argv.slice(2);
const PORT = 8766;

(async () => {
  const server = spawn(process.execPath, [path.join(__dirname, 'server.js'), String(PORT)], { stdio: 'inherit' });
  await new Promise((r) => setTimeout(r, 800));
  // Chrome is started with its normal configuration and attached over CDP. Under Playwright's own launch flags
  // (automation flags, component/field-trial switches) the device performance class never resolves and
  // LanguageModel.availability() stays 'unavailable' (found 2026-12-08). Dedicated profile only.
  const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',
    [`--user-data-dir=${PROFILE}`, '--remote-debugging-port=9334', '--no-first-run', '--no-default-browser-check',
     '--window-size=1366,900', 'about:blank'], { stdio: 'ignore' });
  await new Promise((r) => setTimeout(r, 4000));
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9334');
  const ctx = browser.contexts()[0];
  ctx.close = async () => { await browser.close(); chrome.kill(); };
  const page = await ctx.newPage();
  page.on('console', (m) => { if (/webllm|s6/.test(m.text())) console.log('[page]', m.text()); });
  await page.goto(`http://localhost:${PORT}/`);
  await page.waitForFunction(() => window.__ready === true);
  const env = await page.evaluate(async () => ({ ua: navigator.userAgent, webgpu: !!navigator.gpu,
    hw: { cores: navigator.hardwareConcurrency, mem: navigator.deviceMemory } }));
  console.log('env', JSON.stringify(env));
  if (flag === '--info-only') { await ctx.close(); server.kill(); return; }

  await page.click('#go6');                                   // user activation (needed to start a model download)
  const t0 = Date.now();
  await page.waitForFunction(() => window.__s6 || window.__s6Err, null, { timeout: 3 * 3600 * 1000, polling: 2000 });
  const created = await page.evaluate(() => window.__s6 || { error: window.__s6Err });
  console.log('created', JSON.stringify(created), 'after', ((Date.now() - t0) / 1000).toFixed(0), 's');
  if (created.error) { await ctx.close(); server.kill(); process.exit(1); }

  const items = fs.readFileSync(itemsFile, 'utf8').trim().split('\n').map(JSON.parse);
  const out = fs.createWriteStream(outPrefix + '.jsonl');
  const rows = [];
  for (const [i, it] of items.entries()) {
    const r = await page.evaluate((text) => window.S6.classify(text), it.input);
    const row = { i, id: it.id, gold: it.label, ...r };
    rows.push(row); out.write(JSON.stringify(row) + '\n');
    console.log(i, it.label, '->', r.label, Math.round(r.total_ms) + 'ms', r.input_tokens + 'tok', r.err || '');
  }
  out.end();
  const ms = rows.map((r) => r.total_ms).sort((a, b) => a - b), toks = rows.map((r) => r.input_tokens);
  const sum = { env, created, n: rows.length, acc: rows.filter((r) => r.label === r.gold).length / rows.length,
    errors: rows.filter((r) => r.err).length, other: rows.filter((r) => r.label === 'Other').length,
    first_ms: rows[0].total_ms, median_ms: ms[ms.length >> 1], p95_ms: ms[Math.floor(ms.length * 0.95)],
    mean_input_tokens: toks.reduce((a, b) => a + b, 0) / toks.length, truncated: rows.filter((r) => r.cuts > 0).length,
    ms_per_input_token: rows.reduce((a, r) => a + r.prompt_ms / r.input_tokens, 0) / rows.length };
  fs.writeFileSync(outPrefix + '_summary.json', JSON.stringify(sum, null, 1));
  console.log(JSON.stringify(sum, null, 1));
  await ctx.close(); server.kill();
})();
