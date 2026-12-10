// H4 control: the raw page text a client gets without main-content extraction.
// Reads JSON lines {id, url, html}; writes {id, ok, title, text, words}. Text = body textContent after removing
// script/style/noscript/template/svg (what innerText would give on an unstyled page: navigation, footer, ads text included).
const readline = require('readline');
const { JSDOM, VirtualConsole } = require('jsdom');
const vc = new VirtualConsole();
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity, terminal: false });
const BLOCK = 'p,div,li,h1,h2,h3,h4,h5,h6,section,article,header,footer,nav,aside,tr,br,td,th,dd,dt,figcaption,blockquote,pre';
rl.on('line', (line) => {
  let msg; try { msg = JSON.parse(line); } catch { return; }
  const out = { id: msg.id, ok: false };
  try {
    const dom = new JSDOM(msg.html, { url: msg.url, virtualConsole: vc });
    const d = dom.window.document;
    d.querySelectorAll('script,style,noscript,template,svg,iframe').forEach((n) => n.remove());
    d.querySelectorAll(BLOCK).forEach((n) => n.append(d.createTextNode('\n')));
    const text = (d.body ? d.body.textContent : '').replace(/[ \t\u00a0]+/g, ' ').replace(/\s*\n\s*/g, '\n').trim();
    Object.assign(out, { ok: !!text, title: d.title || null, text, words: text.split(/\s+/).filter(Boolean).length });
    dom.window.close();
  } catch (e) { out.error = String(e).slice(0, 200); }
  process.stdout.write(JSON.stringify(out) + '\n');
});
