// Main-content extraction on the LIVE page, with mapping back to live DOM text nodes.
//
// Readability works on a cloned Document and returns new HTML, so by itself it cannot say where its text is on
// screen. Mapping:
//   1. tag every element under <body> with data-ivn="<index>" (index into an array of live elements);
//   2. clone the document and remove the tags from the live page again (the page is left unchanged);
//   3. run Readability on the clone; Readability copies attributes when it renames elements (_setNodeTag),
//      so retained elements keep their data-ivn;
//   4. parse Readability's output; each retained text node is attributed to its nearest tagged ancestor id;
//   5. within each id, match retained text nodes to the live element's own text nodes by normalised text,
//      in order (exact match first, then containment, because Readability may trim whitespace).
// Returns {article, textNodes (live, document order), coverage}, where coverage = matched characters /
// Readability's text characters (the "mapping fidelity" reported in the paper).
(function (root) {
  const norm = (s) => s.replace(/\s+/g, ' ').trim();

  function extractMainLive(doc, ReadabilityCtor, opts) {
    const body = doc.body;
    if (!body) return null;
    const els = Array.from(body.querySelectorAll('*'));
    els.forEach((el, i) => el.setAttribute('data-ivn', String(i)));
    let clone;
    try { clone = doc.cloneNode(true); } finally { els.forEach((el) => el.removeAttribute('data-ivn')); }
    const article = new ReadabilityCtor(clone, Object.assign({ charThreshold: 200, keepClasses: false }, opts || {})).parse();
    if (!article || !article.content) return null;

    // live text nodes grouped by parent element index
    const idx = new Map(els.map((el, i) => [el, i]));
    const liveByParent = new Map();
    const w = doc.createTreeWalker(body, 4 /* SHOW_TEXT */);
    for (let t = w.nextNode(); t; t = w.nextNode()) {
      if (!norm(t.nodeValue)) continue;
      const pi = idx.get(t.parentElement);
      if (pi === undefined) continue;
      if (!liveByParent.has(pi)) liveByParent.set(pi, []);
      liveByParent.get(pi).push({ node: t, text: norm(t.nodeValue), used: false });
    }

    const out = new DOMParser().parseFromString(article.content, 'text/html');
    const ow = out.createTreeWalker(out.body, 4);
    const matched = new Set(), unmatched = [];
    let totalChars = 0, matchedChars = 0;
    // pass 1: by id of the nearest tagged ancestor
    for (let t = ow.nextNode(); t; t = ow.nextNode()) {
      const s = norm(t.nodeValue);
      if (!s) continue;
      totalChars += s.length;
      let a = t.parentElement;
      while (a && !a.hasAttribute('data-ivn')) a = a.parentElement;
      const cands = a ? liveByParent.get(Number(a.getAttribute('data-ivn'))) || [] : [];
      let c = cands.find((x) => !x.used && x.text === s) ||
              cands.find((x) => !x.used && (x.text.includes(s) || s.includes(x.text)));
      if (!c) { unmatched.push(s); continue; }
      c.used = true; matched.add(c.node); matchedChars += s.length;
    }
    // pass 2: Readability sometimes builds new elements and drops the tagged one (e.g. a text-only <div> is
    // wrapped in a new <p>, then the <div> is replaced by that <p>). Align the remaining text nodes by exact
    // normalised text, preferring the first unused live node after the previous match (document order).
    if (unmatched.length) {
      const live = [].concat(...liveByParent.values());
      const pos = new Map(); let k = 0;
      const w0 = doc.createTreeWalker(body, 4);
      for (let t = w0.nextNode(); t; t = w0.nextNode()) pos.set(t, k++);
      live.sort((x, y) => pos.get(x.node) - pos.get(y.node));
      const byText = new Map();
      live.forEach((x, i) => { if (!x.used) { if (!byText.has(x.text)) byText.set(x.text, []); byText.get(x.text).push(i); } });
      let last = -1;
      for (const s of unmatched) {
        const idxs = (byText.get(s) || []).filter((i) => !live[i].used);
        if (!idxs.length) continue;
        const i = idxs.find((j) => j > last) ?? idxs[0];
        live[i].used = true; matched.add(live[i].node); matchedChars += s.length; last = i;
      }
    }
    // document order
    const textNodes = [];
    const w2 = doc.createTreeWalker(body, 4);
    for (let t = w2.nextNode(); t; t = w2.nextNode()) if (matched.has(t)) textNodes.push(t);
    return { article, textNodes, coverage: totalChars ? matchedChars / totalChars : 0 };
  }

  // All text nodes of a root, descending into open shadow roots and same-origin iframes (document order).
  // Used for the "raw" condition and when Readability finds no article.
  function allTextNodes(rootNode) {
    const out = [];
    const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE']);
    (function walk(n) {
      for (let c = n.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) { if (norm(c.nodeValue)) out.push(c); continue; }
        if (c.nodeType !== 1 || SKIP.has(c.tagName)) continue;
        if (c.shadowRoot) walk(c.shadowRoot);
        if (c.tagName === 'IFRAME') {
          let d = null; try { d = c.contentDocument; } catch (e) { d = null; }
          if (d && d.body) walk(d.body);
          continue;
        }
        walk(c);
      }
    })(rootNode);
    return out;
  }

  const api = { extractMainLive, allTextNodes };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.InViewContent = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
