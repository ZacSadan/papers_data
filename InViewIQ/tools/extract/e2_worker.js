// E2 worker: stdin JSON lines {id, html} -> stdout {id, raw, density, readability} (plain text of each extractor).
const readline = require('readline');
const { JSDOM, VirtualConsole } = require('jsdom');
const { Readability } = require('@mozilla/readability');
const { densityExtract, rawText } = require('../pipeline/density.js');

const vc = new VirtualConsole();
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity, terminal: false });
const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();

rl.on('line', (line) => {
  let msg; try { msg = JSON.parse(line); } catch { return; }
  const out = { id: msg.id, raw: '', density: '', readability: '' };
  try {
    const dom = new JSDOM(msg.html, { url: 'https://example.org/', virtualConsole: vc });
    const doc = dom.window.document;
    out.raw = rawText(doc);
    out.density = densityExtract(doc);
    const art = new Readability(doc.cloneNode(true), { charThreshold: 200 }).parse();
    out.readability = clean(art && art.textContent);
    dom.window.close();
  } catch (e) { out.error = String(e).slice(0, 200); }
  process.stdout.write(JSON.stringify(out) + '\n');
});
