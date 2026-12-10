// Current-view text extraction (paper, Section "Current-view classification").
//
// For each main-content text node n: R(n) = Range.getClientRects() (client coordinates; nodes inside same-origin
// iframes are shifted by the iframe's position and clipped to it), clipped by every ancestor whose overflow is
// not 'visible' (carousels, scroll boxes). phi(n) = area(R(n) ∩ V) / area(R(n)); hidden nodes get phi = 0.
// A node is included when phi > tau; a partly visible node (0 < phi < 1) is cut down to the words whose box
// centre lies inside the visible rectangle.
//   V0: viewport V = [0, innerWidth] x [0, innerHeight]
//   V1: V extended by delta * h above and below
//   V2: dwell-weighted, decayed combination of classifier scores over past viewports (aggregateV2)
(function (root) {
  const area = (r) => Math.max(0, r.right - r.left) * Math.max(0, r.bottom - r.top);
  const inter = (a, b) => ({ left: Math.max(a.left, b.left), top: Math.max(a.top, b.top),
                             right: Math.min(a.right, b.right), bottom: Math.min(a.bottom, b.bottom) });
  const MIN_AREA = 4; // px^2: 1x1 "screen-reader only" boxes and empty rects are treated as not rendered

  // Hidden if: not rendered / display:none / visibility:hidden / opacity 0 (checkVisibility, Chrome 121+),
  // aria-hidden="true" on an ancestor, or clipped away (clip: rect(0,0,0,0), clip-path: inset(50%)).
  function makeHiddenTest() {
    const cache = new Map();
    function hidden(el) {
      if (!el) return false;
      if (cache.has(el)) return cache.get(el);
      let h = false;
      if (typeof el.checkVisibility === 'function') {
        h = !el.checkVisibility({ opacityProperty: true, visibilityProperty: true, contentVisibilityAuto: false });
      } else {
        const cs = el.ownerDocument.defaultView.getComputedStyle(el);
        h = cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse' || Number(cs.opacity) === 0;
      }
      if (!h && el.getAttribute && el.getAttribute('aria-hidden') === 'true') h = true;
      if (!h) {
        const cs = el.ownerDocument.defaultView.getComputedStyle(el);
        if (cs.position === 'absolute' || cs.position === 'fixed') {
          if (/rect\(\s*0(px)?[ ,]+0(px)?[ ,]+0(px)?[ ,]+0(px)?\s*\)/.test(cs.clip)) h = true;
          if (/inset\(\s*50%/.test(cs.clipPath)) h = true;
        }
      }
      if (!h) {
        const p = el.parentElement || (el.getRootNode && el.getRootNode().host) || null;
        h = hidden(p);
      }
      cache.set(el, h);
      return h;
    }
    return hidden;
  }

  // Clip rectangle of an element in top-level client coordinates: ancestors with overflow != visible,
  // and the chain of same-origin iframes. Returns {clip, dx, dy} where (dx, dy) shifts the element's own
  // client rects into top-level coordinates.
  function makeClipper(topWin) {
    const cache = new Map();
    function frameOffset(doc) {
      let dx = 0, dy = 0, clip = { left: -Infinity, top: -Infinity, right: Infinity, bottom: Infinity };
      let win = doc.defaultView;
      while (win && win !== topWin && win.frameElement) {
        const fe = win.frameElement, r = fe.getBoundingClientRect();
        const fcs = win.parent.getComputedStyle(fe);
        const bx = r.left + parseFloat(fcs.borderLeftWidth) + parseFloat(fcs.paddingLeft);
        const by = r.top + parseFloat(fcs.borderTopWidth) + parseFloat(fcs.paddingTop);
        clip = inter({ left: clip.left + bx, top: clip.top + by, right: clip.right + bx, bottom: clip.bottom + by },
                     { left: r.left, top: r.top, right: r.right, bottom: r.bottom });
        dx += bx; dy += by;
        win = win.parent;
      }
      return { clip, dx, dy };
    }
    function clipOf(el) {
      if (cache.has(el)) return cache.get(el);
      const parent = el.parentElement || (el.getRootNode && el.getRootNode().host) || null;
      let res;
      if (!parent) {
        res = frameOffset(el.ownerDocument);
      } else {
        const pr = clipOf(parent);
        res = { clip: pr.clip, dx: pr.dx, dy: pr.dy };
        const cs = el.ownerDocument.defaultView.getComputedStyle(el);
        if (cs.overflowX !== 'visible' || cs.overflowY !== 'visible') {
          const r = el.getBoundingClientRect();
          res.clip = inter(res.clip, { left: r.left + res.dx, top: r.top + res.dy, right: r.right + res.dx, bottom: r.bottom + res.dy });
        }
      }
      cache.set(el, res);
      return res;
    }
    return clipOf;
  }

  function rectsOf(range, sh) {
    return Array.from(range.getClientRects()).map((r) => ({ left: r.left + sh.dx, top: r.top + sh.dy, right: r.right + sh.dx, bottom: r.bottom + sh.dy }))
      .filter((r) => area(r) >= MIN_AREA);
  }

  // Visible words of a partly visible text node: words whose box centre is inside `vis`.
  function visibleWords(node, sh, vis) {
    const doc = node.ownerDocument, s = node.nodeValue, re = /\S+/g, out = [];
    const rg = doc.createRange();
    for (let m; (m = re.exec(s));) {
      rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
      const r = rg.getBoundingClientRect();
      const cx = (r.left + r.right) / 2 + sh.dx, cy = (r.top + r.bottom) / 2 + sh.dy;
      if (r.width > 0 && cx >= vis.left && cx <= vis.right && cy >= vis.top && cy <= vis.bottom) out.push(m[0]);
    }
    return out.join(' ');
  }

  // textNodes: live text nodes in document order. view: {left, top, right, bottom} in top-level client coords.
  // Returns {text, items: [{node, phi, text}], visibleArea}.
  function viewText(textNodes, view, opts) {
    const tau = (opts && opts.tau) != null ? opts.tau : 0;
    const topWin = (opts && opts.win) || (textNodes[0] && textNodes[0].ownerDocument.defaultView.top) || root;
    const hidden = makeHiddenTest(), clipOf = makeClipper(topWin);
    const items = []; let visibleArea = 0;
    const ranges = new Map(); // one Range per document (iframes have their own)
    for (const n of textNodes) {
      const el = n.parentElement;
      if (!el || hidden(el)) continue;
      const sh = clipOf(el);
      let range = ranges.get(n.ownerDocument);
      if (!range) { range = n.ownerDocument.createRange(); ranges.set(n.ownerDocument, range); }
      range.selectNodeContents(n);
      const rs = rectsOf(range, sh);
      const total = rs.reduce((a, r) => a + area(r), 0);
      if (!total) continue;
      const vis = inter(view, sh.clip);
      const seen = rs.reduce((a, r) => a + area(inter(r, vis)), 0);
      const phi = seen / total;
      if (phi <= tau || phi === 0) continue;
      visibleArea += seen;
      const text = phi >= 0.999 ? n.nodeValue.replace(/\s+/g, ' ').trim() : visibleWords(n, sh, vis);
      if (text) items.push({ node: n, phi, text });
    }
    return { text: items.map((x) => x.text).join(' '), items, visibleArea };
  }

  function viewportRect(win, delta) {
    const h = win.innerHeight, w = win.innerWidth, d = (delta || 0) * h;
    return { left: 0, top: -d, right: w, bottom: h + d };
  }
  const V0 = (nodes, win, opts) => viewText(nodes, viewportRect(win, 0), Object.assign({ win }, opts));
  const V1 = (nodes, win, delta, opts) => viewText(nodes, viewportRect(win, delta), Object.assign({ win }, opts));

  // V2: s_t(c) = sum_k lambda^(t-k) d_k p(c | T(V_k)); history = [{scores: {label: p}, dwell: seconds}], oldest first.
  function aggregateV2(history, lambda) {
    const s = {}, T = history.length - 1;
    history.forEach((h, k) => {
      const w = Math.pow(lambda, T - k) * h.dwell;
      for (const [c, p] of Object.entries(h.scores)) s[c] = (s[c] || 0) + w * p;
    });
    const z = Object.values(s).reduce((a, b) => a + b, 0) || 1;
    for (const c in s) s[c] /= z;
    return s;
  }

  const api = { viewText, viewportRect, V0, V1, aggregateV2 };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.InViewViewport = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
