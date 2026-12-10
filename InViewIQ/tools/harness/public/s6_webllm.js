// S6: open ~1B instruction model in the browser with WebLLM (WebGPU). JSON-schema constrained output with the same
// category enum as S5. Inputs are cut to MAX_WORDS words (the MLC build has a 4K-token context window).
export const MODEL_ID = 'Qwen2.5-1.5B-Instruct-q4f16_1-MLC';   // Llama-3.2-1B v2: 26% on the val smoke set
// v1 (with an 'Other' escape) collapsed to 'Other' on 47/50 val pages; v2 = forced choice of the closest category.
export const PROMPT_VERSION = 'v2';
const MAX_WORDS = 1500;
let engine = null, CATS = [], WEBLLM = null, LOG = () => {};
export let reloads = 0;
export const ready = () => engine !== null;
// 2026-12-08: after a few items WebLLM can throw 'The current Object has already been disposed' (from resetChat or the
// next completion); the engine is then unusable. We unload it and create a new one from the browser cache, and retry once.
async function makeEngine() {
  if (engine) { try { await engine.unload(); } catch (e) { /* already broken */ } }
  engine = null;
  engine = await WEBLLM.CreateMLCEngine(MODEL_ID, { initProgressCallback: (p) => LOG('webllm ' + p.text) });
}

const sys = (cats) => 'You classify the text of a web page into exactly one IAB Content Taxonomy Tier-1 category, '
  + 'based on its main topic. Ignore navigation, ads and boilerplate. Always choose the closest category. Categories: ' + cats.join('; ') + '.';
const schema = (cats) => JSON.stringify({ type: 'object', properties: { category: { type: 'string', enum: cats } }, required: ['category'] });

export async function create(categories, log = () => {}) {
  CATS = categories.slice();
  WEBLLM = await import('https://esm.run/@mlc-ai/web-llm'); LOG = log;
  const t0 = performance.now();
  await makeEngine();
  let gpu = null;
  try { const a = await navigator.gpu.requestAdapter(); gpu = a && (a.info ? { vendor: a.info.vendor, arch: a.info.architecture, desc: a.info.description } : 'adapter'); } catch (e) { gpu = String(e); }
  return { create_ms: performance.now() - t0, model: MODEL_ID, gpu };
}

async function once(cut) {
  const r = await engine.chat.completions.create({
    messages: [{ role: 'system', content: sys(CATS) }, { role: 'user', content: `Text:
"""
${cut}
"""
Answer with the category.` }],
    temperature: 0, max_tokens: 40, response_format: { type: 'json_object', schema: schema(CATS) },
  });
  await engine.resetChat();
  return r;
}

export async function classify(text) {
  const words = text.split(/\s+/); const cut = words.slice(0, MAX_WORDS).join(' ');
  const t0 = performance.now();
  let raw = null, label = null, err = null, usage = null, reloaded = 0;
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      const r = await once(cut);
      raw = r.choices[0].message.content; usage = r.usage; err = null;
      try { label = JSON.parse(raw).category; } catch (e) { err = 'parse: ' + String(e).slice(0, 150); }
      break;
    } catch (e) {
      err = String(e).slice(0, 200);
      if (!/disposed|destroyed|device|lost/i.test(err) || attempt === 1) break;
      reloads++; reloaded = 1; await makeEngine();
    }
  }
  return { label, raw, err, reloaded, input_tokens: usage ? usage.prompt_tokens : null, words: Math.min(words.length, MAX_WORDS),
           cuts: words.length > MAX_WORDS ? 1 : 0, prompt_ms: performance.now() - t0, total_ms: performance.now() - t0,
           prefill_tps: usage && usage.extra ? usage.extra.prefill_tokens_per_s : null };
}
