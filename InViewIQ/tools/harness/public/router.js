// E7: which classifier to run for the current view, decided on the device in < 1 ms, before any model is loaded.
// Uses capability detection, not user-agent sniffing (UA is only a hint: it can lie and says nothing about memory or threads).
// Accuracy/latency per tier are measured in E4/E5 (see data/e7/cascade.csv). Every tier mixes the server-side page prior (V3):
//   p = beta * p_page(server, computed once at crawl time) + (1 - beta) * p_view(device)
//
//   if   no JavaScript / bot / no IntersectionObserver           -> SERVER  (page category only = today's crawler label)
//   elif no WebAssembly                                         -> S2 in plain JS (TF-IDF + logistic regression, 0.1 ms)
//   elif saveData or deviceMemory < 8 GB or cores < 8 or mobile -> S2 (3.7 MB, ~0.1 ms laptop, ~1 ms at 4-6x CPU slowdown)
//   elif crossOriginIsolated                                    -> S4 int8, 4 WASM threads (~40 ms / viewport on a laptop)
//   else                                                        -> S4 int8, 1 WASM thread (~70 ms / viewport on a laptop)
//   runtime guard: if S4's first warm inference takes > 300 ms, switch to S2 for the rest of the page view.
// Why laptop-class only for S4: with Chrome CPU throttling as a proxy for phones, S4 needs 872 ms (4x) / 1,372 ms (6x)
// per viewport on one thread and 334 / 440 ms on four, above the 300 ms budget, while S2 stays at 0.8-1.2 ms (E5).
//   (S3 may replace S4 where the fine-tuned model can't be shipped; same cost, ~same accuracy)
//
// Gemini Nano (S5) and WebLLM (S6) are NOT chosen for classification: in E1/E4 they were less accurate than S2/S4 and
// 20-20,000x slower (seconds per view), and Nano needs desktop Chrome with > 4 GB VRAM or 16 GB RAM and 22 GB disk.
// They are listed only as an opt-in tier for sites that already load them for other features.

export async function chooseClassifier(opts = {}) {
  const nav = typeof navigator !== 'undefined' ? navigator : {};
  const has = (k, o = globalThis) => o && k in o;
  if (typeof window === 'undefined' || !has('IntersectionObserver') || nav.webdriver)
    return { tier: 'server', model: null, why: 'no JS runtime / bot: use the crawler page label' };
  if (!has('WebAssembly'))
    return { tier: 's2', model: 'tfidf-lr', why: 'no WebAssembly' };
  const mem = nav.deviceMemory ?? 4;                // Chromium only; others assume mid-range
  const cores = nav.hardwareConcurrency ?? 2;
  const saveData = nav.connection?.saveData === true || /(^|-)2g$/.test(nav.connection?.effectiveType || '');
  const mobile = nav.userAgentData?.mobile === true;  // hint only
  if (saveData || mem < 8 || cores < 8 || mobile)
    return { tier: 's2', model: 'tfidf-lr', why: `not laptop-class (memory ${mem} GB, ${cores} cores, mobile ${mobile}, saveData ${saveData})` };
  const threads = globalThis.crossOriginIsolated === true ? 4 : 1;
  if (opts.allowLLM && has('LanguageModel')) {        // opt-in only (see above)
    try { if ((await LanguageModel.availability()) === 'available') return { tier: 's5', model: 'gemini-nano', why: 'opt-in LLM' }; } catch {}
  }
  return { tier: threads === 4 ? 's4-mt' : 's4', model: 'bge-small-iab-int8', threads,
           why: threads === 4 ? 'laptop-class, cross-origin isolated' : 'laptop-class, no WASM threads (page not cross-origin isolated)',
           budgetMs: 300 };
}

// Runtime guard: wrap the S4 classifier; if a warm call exceeds the budget, use the S2 fallback from then on.
export function withLatencyGuard(s4, s2, budgetMs = 300) {
  let useS2 = false, calls = 0;
  return async (text) => {
    if (useS2) return s2(text);
    const t0 = performance.now(); const r = await s4(text); const ms = performance.now() - t0;
    if (++calls > 1 && ms > budgetMs) useS2 = true;   // first call includes warm-up
    return r;
  };
}
