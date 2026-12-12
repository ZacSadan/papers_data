// Long-task test (post hoc): runs public/lt.html for S1-S4 x {main thread, Web Worker} x WASM threads x CPU throttling
// in Playwright's Chromium (CPU only), a fresh browser per configuration (cold load).
// Usage: node run_lt.js [systems] [throttles] -> appends to data/p9/lt_browser.jsonl. N = timed items per input type (50).
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..', '..'), PORT = 8768;
(async () => {
  const server = spawn(process.execPath, [path.join(__dirname, 'server.js'), String(PORT)], { stdio: 'ignore' });
  await new Promise((r) => setTimeout(r, 1500));
  const out = path.join(ROOT, 'data', 'p9', 'lt_browser.jsonl');
  const systems = (process.argv[2] || 's1,s2,s3,s4').split(','), throttles = (process.argv[3] || '1,4,6').split(',').map(Number);
  for (const th of throttles) for (const sys of systems) for (const threads of (sys === 's1' || sys === 's2') ? [1] : [1, 4]) for (const mode of ['main', 'worker']) {
    const browser = await chromium.launch({ headless: true, args: ['--disable-gpu'] });
    const page = await browser.newPage();
    if (th > 1) {
      const cdp = await page.context().newCDPSession(page);
      await cdp.send('Emulation.setCPUThrottlingRate', { rate: th });
    }
    const t0 = Date.now();
    await page.goto(`http://localhost:${PORT}/lt.html?sys=${sys}&mode=${mode}&threads=${threads}&n=${process.env.N || 50}`);
    await page.waitForFunction(() => window.__lt, null, { timeout: 3600000 });
    const r = { ...(await page.evaluate(() => window.__lt)), throttle: th, run_s: Math.round((Date.now() - t0) / 1000), at: new Date().toISOString() };
    console.log(JSON.stringify(r));
    fs.appendFileSync(out, JSON.stringify(r) + '\n');
    await browser.close();
  }
  console.log('FINISHED');
  server.kill();
})();
