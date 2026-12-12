// P6 driver for the in-browser LLMs (S5 Gemini Nano, S6 WebLLM), resumable.
// Usage: node run_llm.js <s5|s6> <variant> <items.jsonl> <out.jsonl> [limit]
//   Clean stop: create <out.jsonl>.STOP; the driver finishes the current item, closes Chrome and exits.
//   items: {iid, input, ...}; output rows {iid, sys, variant, label, ...timings}; items already in out are skipped.
// Chrome is started normally with a dedicated profile and attached over CDP (see README section 19).
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..');
const [SYS, VARIANT, itemsFile, outFile, limitArg] = process.argv.slice(2);
const CFG = { s5: { profile: 'chrome-profile', port: 8765, cdp: 9333, mod: 'S5' }, s6: { profile: 'chrome-profile-s6', port: 8766, cdp: 9334, mod: 'S6' } }[SYS];

(async () => {
  const items = fs.readFileSync(itemsFile, 'utf8').trim().split('\n').map(JSON.parse);
  const done = new Set(fs.existsSync(outFile) ? fs.readFileSync(outFile, 'utf8').trim().split('\n').filter(Boolean).map((l) => JSON.parse(l)).filter((r) => !String(r.err || '').startsWith('driver:')).map((r) => r.iid) : []);
  let todo = items.filter((it) => !done.has(it.iid));
  if (limitArg) todo = todo.slice(0, Number(limitArg));
  console.log(`${SYS} ${VARIANT}: ${todo.length} to do (${done.size} done)`);
  if (!todo.length) return;
  if (fs.existsSync(outFile + '.STOP')) { console.log('stop file found, not starting'); return; }
  const server = spawn(process.execPath, [path.join(__dirname, 'server.js'), String(CFG.port)], { stdio: 'ignore' });
  const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',
    [`--user-data-dir=${path.join(ROOT, 'data', 'p5', CFG.profile)}`, `--remote-debugging-port=${CFG.cdp}`, '--no-first-run',
     '--no-default-browser-check', '--window-size=1366,900',
     // keep timers and rendering at full speed when the window is hidden or the session is locked (2026-12-10: ~100 s stalls per item)
     '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', 'about:blank'], { stdio: 'ignore' });
  await new Promise((r) => setTimeout(r, 4000));
  const browser = await chromium.connectOverCDP(`http://127.0.0.1:${CFG.cdp}`);
  const page = await browser.contexts()[0].newPage();
  await page.goto(`http://localhost:${CFG.port}/`);
  await page.waitForFunction(() => window.__ready === true);
  const create = async () => {
    await page.waitForFunction(() => window.__ready === true);
    return page.evaluate(async ([mod, v]) => {
      const cats = await (await fetch('/categories.json')).json();
      return window[mod].create(cats, () => {}, v);
    }, [CFG.mod, VARIANT]);
  };
  const created = await create();
  console.log('created', JSON.stringify(created));
  // a page reload (seen 2026-12-08) leaves the module with no session: check before every item, re-create, count it
  const alive = () => page.evaluate((mod) => (window[mod] && window[mod].ready ? window[mod].ready() : !!window[mod]), CFG.mod).catch(() => false);
  let recreated = 0;
  const out = fs.createWriteStream(outFile, { flags: 'a' });
  const t0 = Date.now();
  for (const [i, it] of todo.entries()) {
    if (fs.existsSync(outFile + '.STOP')) { console.log('stop file found, stopping at item', i); break; }
    let r;
    for (let attempt = 0; attempt < 2; attempt++) {
      if (!(await alive())) { recreated++; console.log('session lost before item', i, '- re-creating'); await create(); }
      try { r = await page.evaluate(([mod, text]) => window[mod].classify(text), [CFG.mod, it.input]); }
      catch (e) { r = { label: null, err: 'driver: ' + String(e).slice(0, 150) }; }
      if (!(r.err && String(r.err).startsWith('driver:'))) break;
    }
    out.write(JSON.stringify({ iid: it.iid, sys: SYS, variant: VARIANT, ...r, raw: undefined }) + '\n');
    if (i % 100 === 0) console.log(i, '/', todo.length, ((Date.now() - t0) / 1000 / (i + 1)).toFixed(2), 's/item', 'recreated', recreated);
  }
  out.end();
  console.log('recreated sessions:', recreated);
  try { const cdp = await browser.newBrowserCDPSession(); await cdp.send('Browser.close'); } catch (e) { /* already gone */ }
  await new Promise((r) => setTimeout(r, 3000));
  chrome.kill(); server.kill();
  console.log('done', ((Date.now() - t0) / 1000).toFixed(0), 's');
})();
