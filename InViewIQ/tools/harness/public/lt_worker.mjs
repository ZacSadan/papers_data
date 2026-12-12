// Module Web Worker for the long-task test: loads one scorer, then answers {id, text} with {id, ms}.
import { makeScorer } from '/lt_score.mjs';
let score;
self.onmessage = async ({ data }) => {
  try {
    if (data.init) { const t0 = performance.now(); score = await makeScorer(data.sys, data.threads); self.postMessage({ init: true, ms: performance.now() - t0 }); return; }
    const t0 = performance.now(); await score(data.text);
    self.postMessage({ id: data.id, ms: performance.now() - t0 });
  } catch (e) { self.postMessage({ id: data.id, error: String(e) }); }
};
