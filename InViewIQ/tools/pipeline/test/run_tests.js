// Browser tests for the current-view pipeline (Playwright + Chromium). Run: node test/run_tests.js
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');
const { aggregateV2 } = require('../viewport.js');

const ROOT = path.resolve(__dirname, '..');
const FIX = (f) => pathToFileURL(path.join(__dirname, 'fixtures', f)).href;
const SCRIPTS = [require.resolve('@mozilla/readability/Readability.js'), 'content.js', 'viewport.js', 'tracker.js']
  .map((p) => (path.isAbsolute(p) ? p : path.join(ROOT, p)));

let pass = 0, fail = 0;
function check(name, cond, info) {
  if (cond) { pass++; console.log('  ok   ' + name); } else { fail++; console.log('  FAIL ' + name + (info ? '  ' + JSON.stringify(info).slice(0, 300) : '')); }
}
const has = (s, w) => new RegExp('\\b' + w + '\\b').test(s);

async function open(browser, file, viewport) {
  const page = await browser.newPage({ viewport: viewport || { width: 1366, height: 768 } });
  await page.goto(FIX(file));
  for (const s of SCRIPTS) await page.addScriptTag({ path: s });
  return page;
}

(async () => {
  const browser = await chromium.launch();

  console.log('article.html: Readability + mapping + V0/V1');
  let page = await open(browser, 'article.html');
  let r = await page.evaluate(() => {
    const m = InViewContent.extractMainLive(document, Readability);
    window.__nodes = m.textNodes;
    const all = m.textNodes.map((n) => n.nodeValue).join(' ');
    const v0 = InViewViewport.V0(m.textNodes, window).text;
    const v1 = InViewViewport.V1(m.textNodes, window, 0.5).text;
    const attrsLeft = document.querySelectorAll('[data-ivn]').length;
    return { coverage: m.coverage, all, v0, v1, attrsLeft };
  });
  check('mapping coverage >= 0.95', r.coverage >= 0.95, r.coverage);
  check('live DOM left unchanged (no data-ivn left)', r.attrsLeft === 0, r.attrsLeft);
  check('main content excludes nav/footer/related/cookie', !/navsports|footertext|relatedlink|cookiebanner/.test(r.all));
  check('main content includes first and last paragraph', has(r.all, 'para01') && has(r.all, 'para30'));
  check('V0 at top contains para01', has(r.v0, 'para01'), r.v0.slice(0, 80));
  check('V0 at top excludes para30', !has(r.v0, 'para30'));
  check('V1 (delta 0.5) is longer than V0', r.v1.length > r.v0.length);
  // scroll to the last paragraph
  r = await page.evaluate(async () => {
    const last = window.__nodes.find((n) => /para30 begins/.test(n.nodeValue));
    last.parentElement.scrollIntoView({ block: 'start' });
    await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res)));
    const v = InViewViewport.V0(window.__nodes, window);
    return { v0: v.text, phis: v.items.map((x) => x.phi) };
  });
  check('V0 after scroll contains para30', has(r.v0, 'para30'));
  check('V0 after scroll excludes para01', !has(r.v0, 'para01'));
  // partial node: a viewport whose bottom cuts a paragraph
  r = await page.evaluate(async () => {
    window.scrollTo(0, 0); await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res)));
    const p2 = window.__nodes.find((n) => /para02 begins/.test(n.nodeValue)).parentElement.getBoundingClientRect();
    const cut = { left: 0, top: 0, right: window.innerWidth, bottom: p2.top + p2.height / 2 };
    const v = InViewViewport.viewText(window.__nodes, cut, { win: window });
    const it = v.items.find((x) => /para02/.test(x.text));
    return { phi: it && it.phi, text: it && it.text };
  });
  check('partly visible node has 0 < phi < 1', r.phi > 0 && r.phi < 1, r);
  check('partly visible node is cut (starts with para02, not its end)', r.text && /para02 begins/.test(r.text) && !/para02 ends/.test(r.text), r.text && r.text.slice(-60));
  await page.close();

  console.log('hidden.html: hidden-element rules (all-text mode)');
  page = await open(browser, 'hidden.html');
  r = await page.evaluate(() => InViewViewport.V0(InViewContent.allTextNodes(document.body), window).text);
  check('visible text found', has(r, 'visibleone') && has(r, 'visibletwo'), r);
  for (const w of ['hiddendisplay', 'hiddenvisibility', 'hiddenopacity', 'hiddenaria', 'hiddensronly', 'hiddenoffscreen', 'hiddenclipped', 'hiddenbelow'])
    check(`excluded: ${w}`, !has(r, w), r);
  await page.close();

  console.log('shadow_iframe.html: open shadow root and same-origin iframe');
  page = await open(browser, 'shadow_iframe.html');
  await page.waitForTimeout(200);
  r = await page.evaluate(() => InViewViewport.V0(InViewContent.allTextNodes(document.body), window).text);
  check('light DOM text', has(r, 'visiblelight'), r);
  check('shadow DOM text', has(r, 'visibleshadow'), r);
  check('iframe text', has(r, 'visibleframe'), r);
  check('iframe text below the frame viewport excluded', !has(r, 'hiddenframebelow'), r);
  await page.close();

  console.log('lazy.html: tracker, MutationObserver re-extraction');
  page = await open(browser, 'lazy.html', { width: 1366, height: 600 });
  r = await page.evaluate(async () => {
    const views = [];
    const tr = new InViewTracker(window, { onView: (v) => views.push(v), debounce: 50, remapDelay: 300 }).start();
    await new Promise((res) => setTimeout(res, 1200));            // appended paragraphs arrive at 600 ms
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise((res) => setTimeout(res, 500));
    tr.stop();
    return { n: views.length, first: views[0] && views[0].v0.slice(0, 60), last: views[views.length - 1].v0, mode: views[0].mode,
             ms: views.map((v) => v.ms) };
  });
  check('tracker emitted an initial view in readability mode', r.n >= 1 && r.mode === 'readability', r);
  check('after scroll, view shows appended content', has(r.last, 'appended10'), r.last.slice(0, 200));
  check('update cost < 50 ms', Math.max(...r.ms) < 50, r.ms);
  await page.close();
  await browser.close();

  console.log('aggregateV2 (node)');
  const s = aggregateV2([{ scores: { A: 1 }, dwell: 10 }, { scores: { B: 1 }, dwell: 1 }], 1);
  check('V2: long dwell dominates', s.A > s.B, s);
  const s2 = aggregateV2([{ scores: { A: 1 }, dwell: 10 }, { scores: { B: 1 }, dwell: 1 }], 0.05);
  check('V2: strong decay favours recent view', s2.B > s2.A, s2);

  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
