// Text-density heuristic for main-content extraction (the "heuristic" condition of experiment E2).
// A simplified jusText/boilerpipe-style rule that needs no layout: a block element is kept when it has
// enough words and little link text. Runs on any DOM Document (browser or jsdom).
//   keep block  <=>  words >= MIN_WORDS  and  linkWords / words <= MAX_LINK_DENSITY
// Headings directly before a kept block are kept too.
(function (root) {
  const BLOCK = new Set(['P', 'DIV', 'TD', 'LI', 'ARTICLE', 'SECTION', 'PRE', 'BLOCKQUOTE', 'DD', 'MAIN',
    'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'FIGCAPTION']);
  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'SVG', 'IFRAME', 'NAV', 'FOOTER', 'HEADER', 'ASIDE', 'FORM', 'BUTTON', 'SELECT']);
  const MIN_WORDS = 10, MAX_LINK_DENSITY = 0.33;
  const words = (s) => (s.match(/\S+/g) || []).length;

  // Collect the text owned directly by each block (text not inside a nested block).
  function blocks(doc) {
    const out = [];
    function walk(el, cur) {
      for (const ch of el.childNodes) {
        if (ch.nodeType === 3) { cur.text += ch.nodeValue + ' '; if (cur.inLink) cur.link += ch.nodeValue + ' '; continue; }
        if (ch.nodeType !== 1 || SKIP.has(ch.tagName)) continue;
        if (BLOCK.has(ch.tagName)) {
          const b = { tag: ch.tagName, text: '', link: '', inLink: false };
          out.push(b); walk(ch, b);
        } else {
          const prev = cur.inLink; if (ch.tagName === 'A') cur.inLink = true;
          walk(ch, cur); cur.inLink = prev;
        }
      }
    }
    const body = doc.body || doc.documentElement;
    const top = { tag: 'BODY', text: '', link: '', inLink: false }; out.push(top);
    walk(body, top);
    return out;
  }

  function densityExtract(doc) {
    const bs = blocks(doc).map((b) => ({ ...b, text: b.text.replace(/\s+/g, ' ').trim() })).filter((b) => b.text);
    const keep = bs.map((b) => {
      const w = words(b.text);
      return w >= MIN_WORDS && words(b.link) / w <= MAX_LINK_DENSITY;
    });
    for (let i = 0; i < bs.length - 1; i++) if (/^H[1-6]$/.test(bs[i].tag) && keep[i + 1]) keep[i] = true;
    return bs.filter((_, i) => keep[i]).map((b) => b.text).join('\n');
  }

  // Raw condition: all visible-by-markup text of the body (scripts/styles removed), like innerText without layout.
  function rawText(doc) {
    const body = (doc.body || doc.documentElement).cloneNode(true);
    body.querySelectorAll('script,style,noscript,template').forEach((e) => e.remove());
    return (body.textContent || '').replace(/\s+/g, ' ').trim();
  }

  // Node-level version for the live page: the text nodes owned by kept blocks (document order).
  function densityNodes(doc) {
    const bs = [];
    function walk(el, cur) {
      for (const ch of el.childNodes) {
        if (ch.nodeType === 3) { if (ch.nodeValue.trim()) { cur.nodes.push(ch); cur.text += ch.nodeValue + ' '; if (cur.inLink) cur.link += ch.nodeValue + ' '; } continue; }
        if (ch.nodeType !== 1 || SKIP.has(ch.tagName)) continue;
        if (BLOCK.has(ch.tagName)) { const b = { tag: ch.tagName, text: '', link: '', inLink: false, nodes: [] }; bs.push(b); walk(ch, b); }
        else { const prev = cur.inLink; if (ch.tagName === 'A') cur.inLink = true; walk(ch, cur); cur.inLink = prev; }
      }
    }
    const top = { tag: 'BODY', text: '', link: '', inLink: false, nodes: [] }; bs.push(top);
    walk(doc.body || doc.documentElement, top);
    const live = bs.filter((b) => b.text.trim());
    const keep = live.map((b) => { const w = words(b.text); return w >= MIN_WORDS && words(b.link) / w <= MAX_LINK_DENSITY; });
    for (let i = 0; i < live.length - 1; i++) if (/^H[1-6]$/.test(live[i].tag) && keep[i + 1]) keep[i] = true;
    const set = new Set(); live.forEach((b, i) => { if (keep[i]) b.nodes.forEach((n) => set.add(n)); });
    const out = []; const w = doc.createTreeWalker(doc.body || doc.documentElement, 4);
    for (let t = w.nextNode(); t; t = w.nextNode()) if (set.has(t)) out.push(t);
    return out;
  }

  const api = { densityExtract, densityNodes, rawText };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.InViewDensity = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
