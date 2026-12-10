// Reads JSON lines {id, url, html} on stdin, writes JSON lines {id, ok, title, text, words, excerpt, byline, siteName} on stdout.
// Uses Mozilla Readability 0.6.0 on jsdom: the same extractor the in-browser pipeline uses, so training text
// matches what the browser will classify.
const readline = require('readline');
const { JSDOM, VirtualConsole } = require('jsdom');
const { Readability } = require('@mozilla/readability');

const vc = new VirtualConsole(); // silence page console / CSS parse errors
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity, terminal: false });

rl.on('line', (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { return; }
  const out = { id: msg.id, ok: false };
  try {
    const dom = new JSDOM(msg.html, { url: msg.url, virtualConsole: vc, runScripts: undefined, resources: undefined });
    const art = new Readability(dom.window.document, { charThreshold: 200 }).parse();
    if (art && art.textContent) {
      const text = art.textContent.replace(/[ \t ]+/g, ' ').replace(/\s*\n\s*/g, '\n').trim();
      Object.assign(out, {
        ok: true, title: art.title || null, text, words: text.split(/\s+/).filter(Boolean).length,
        excerpt: art.excerpt || null, byline: art.byline || null, siteName: art.siteName || null,
      });
    }
    dom.window.close();
  } catch (e) {
    out.error = String(e).slice(0, 200);
  }
  process.stdout.write(JSON.stringify(out) + '\n');
});
