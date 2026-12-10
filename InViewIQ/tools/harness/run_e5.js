// E5 browser timings: runs public/e5.html for S1-S4 (1 and 4 WASM threads) in Playwright's Chromium, CPU only.
// Each configuration gets a fresh browser (cold load). Usage: [THROTTLE=4] node run_e5.js [systems] -> appends to data/p6/e5_browser.jsonl
// THROTTLE = Chrome DevTools CPU slowdown factor (proxy for slower devices: 4x ~ mid-range phone, 6x ~ low-end phone).
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..', '..'), PORT = 8767;
(async () => {
  const server = spawn(process.execPath, [path.join(__dirname, 'server.js'), String(PORT)], { stdio: 'ignore' });
  await new Promise((r) => setTimeout(r, 1500));
  const out = path.join(ROOT, 'data', 'p6', 'e5_browser.jsonl');
  for (const sys of (process.argv[2] || 's1,s2,s3,s4').split(',')) for (const th of (sys === 's1' || sys === 's2') ? [1] : [1, 4]) {
    const browser = await chromium.launch({ headless: true, args: ['--disable-gpu'] });
    const page = await browser.newPage();
    const RATE = Number(process.env.THROTTLE || 1);
    if (RATE > 1) { const cdp = await page.context().newCDPSession(page); await cdp.send('Emulation.setCPUThrottlingRate', { rate: RATE }); }
    await page.goto(`http://localhost:${PORT}/e5.html?sys=${sys}&threads=${th}&n=${process.env.N || ''}`);
    await page.waitForFunction(() => window.__e5, null, { timeout: 1800000 });
    const r = await page.evaluate(() => window.__e5);
    console.log(JSON.stringify(r));
    fs.appendFileSync(out, JSON.stringify({ ...r, throttle: Number(process.env.THROTTLE || 1), at: new Date().toISOString() }) + '\n');
    await browser.close();
  }
  server.kill();
})();
