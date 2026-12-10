// Incremental current-view tracker.
//   - main content: InViewContent.extractMainLive (Readability + mapping); if no article is found, all text nodes
//     (shadow roots and same-origin iframes included) are used instead;
//   - IntersectionObserver on the parents of main-content text nodes: marks which blocks may be visible, so a
//     view update only measures those nodes;
//   - scroll / resize: debounced (default 250 ms) re-evaluation of V0 and V1;
//   - MutationObserver: new text (lazy loading, infinite scroll) triggers a debounced re-extraction (1 s);
//   - dwell: time each view stayed current, for V2.
// Callback onView({t, v0, v1, dwell, coverage, nodes, ms}) fires when the visible text changes.
(function (root) {
  class InViewTracker {
    constructor(win, opts) {
      this.win = win; this.doc = win.document;
      this.o = Object.assign({ tau: 0, delta: 0.5, debounce: 250, remapDelay: 1000, minNewChars: 200, onView: () => {} }, opts || {});
      this.visibleEls = new Set(); this.lastText = null; this.lastT = performance.now(); this.timers = {};
    }

    extract() {
      const R = this.o.Readability || root.Readability;
      const m = R ? root.InViewContent.extractMainLive(this.doc, R) : null;
      this.mode = m && m.textNodes.length ? 'readability' : 'all';
      this.nodes = this.mode === 'readability' ? m.textNodes : root.InViewContent.allTextNodes(this.doc.body);
      this.coverage = m ? m.coverage : 0;
      this.title = m ? m.article.title : this.doc.title;
      if (this.io) this.io.disconnect();
      this.visibleEls.clear();
      this.io = new this.win.IntersectionObserver((es) => {
        for (const e of es) e.isIntersecting ? this.visibleEls.add(e.target) : this.visibleEls.delete(e.target);
        this.schedule('view', this.o.debounce);
      }, { rootMargin: `${Math.round(this.o.delta * 100)}% 0px` });
      new Set(this.nodes.map((n) => n.parentElement).filter(Boolean)).forEach((el) => {
        try { this.io.observe(el); } catch (e) { /* element in another document */ }
      });
    }

    start() {
      this.extract();
      const onMove = () => this.schedule('view', this.o.debounce);
      this.win.addEventListener('scroll', onMove, { passive: true, capture: true });
      this.win.addEventListener('resize', onMove, { passive: true });
      this.mo = new this.win.MutationObserver((recs) => {
        let added = 0;
        for (const r of recs) for (const n of r.addedNodes) added += (n.textContent || '').length;
        if (added >= this.o.minNewChars) this.schedule('remap', this.o.remapDelay);
      });
      this.mo.observe(this.doc.body, { childList: true, subtree: true });
      this.update();
      return this;
    }

    schedule(kind, ms) {
      clearTimeout(this.timers[kind]);
      this.timers[kind] = setTimeout(() => { if (kind === 'remap') this.extract(); this.update(); }, ms);
    }

    update() {
      const t0 = performance.now();
      const VP = root.InViewViewport;
      // only nodes whose parent is near the viewport (IntersectionObserver); all nodes before the first callback
      const cand = this.visibleEls.size ? this.nodes.filter((n) => this.visibleEls.has(n.parentElement)) : this.nodes;
      const v1 = VP.V1(cand, this.win, this.o.delta, { tau: this.o.tau });
      const v0 = VP.V0(v1.items.map((x) => x.node), this.win, { tau: this.o.tau });
      const now = performance.now();
      if (v0.text !== this.lastText) {
        const dwell = (now - this.lastT) / 1000; this.lastT = now; this.lastText = v0.text;
        this.o.onView({ t: now, v0: v0.text, v1: v1.text, dwellOfPrevious: dwell, coverage: this.coverage,
                        mode: this.mode, nodes: v0.items.length, ms: now - t0 });
      }
    }

    stop() {
      if (this.io) this.io.disconnect(); if (this.mo) this.mo.disconnect();
      Object.values(this.timers).forEach(clearTimeout);
    }
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { InViewTracker }; else root.InViewTracker = InViewTracker;
})(typeof globalThis !== 'undefined' ? globalThis : this);
