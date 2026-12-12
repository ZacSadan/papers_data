// Shared scorer for the long-task test (lt.html): the same S1-S4 inference code as e5.html, usable on the main
// thread and inside a module Web Worker. Uses the self-contained Transformers.js bundle (ONNX Runtime included),
// because module workers do not see the page's import map.
const softmax = (z) => { const m = Math.max(...z), e = z.map((v) => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0); return e.map((v) => v / s); };

export async function makeScorer(SYS, THREADS) {
  if (SYS === 's1' || SYS === 's2') {
    if (!globalThis.InViewBow) await import('/models-js/bow.js');
    const txt = await (await fetch(`/models/${SYS === 's1' ? 's1_nb.json' : 's2_lr.json'}`)).text();
    const m = globalThis.InViewBow.load(txt);
    return async (t) => globalThis.InViewBow.classify(m, t);
  }
  const T = await import('/models-js/node_modules/@huggingface/transformers/dist/transformers.js');
  T.env.allowRemoteModels = false; T.env.allowLocalModels = true;
  T.env.backends.onnx.wasm.wasmPaths = '/models-js/node_modules/onnxruntime-web/dist/';
  T.env.backends.onnx.wasm.numThreads = THREADS;
  if (SYS === 's3') {
    const cfg = await (await fetch('/models/s3_bge_small.json')).json();
    T.env.localModelPath = '/models/hf_cache/';
    const ext = await T.pipeline('feature-extraction', cfg.model, { dtype: 'q8', device: 'wasm' });
    return async (t) => { const e = (await ext([cfg.prefix + t], { pooling: cfg.pooling, normalize: true, truncation: true, max_length: 512 })).tolist()[0];
      return softmax(cfg.centroids.map((c) => c.reduce((s, v, d) => s + v * e[d], 0) / 0.05)); };
  }
  T.env.localModelPath = '/models/';
  const tok = await T.AutoTokenizer.from_pretrained('s4_bge_small');
  const model = await T.AutoModelForSequenceClassification.from_pretrained('s4_bge_small', { dtype: 'q8', device: 'wasm' });
  const SEP = tok.sep_token_id;
  return async (t) => { let a = Array.from(tok(t, { add_special_tokens: true }).input_ids.data).map(Number); if (a.length > 512) a = a.slice(0, 511).concat([SEP]);
    const mk = (f) => new T.Tensor('int64', BigInt64Array.from(a.map((v, i) => BigInt(f(v, i)))), [1, a.length]);
    const { logits } = await model({ input_ids: mk((v) => v), attention_mask: mk(() => 1), token_type_ids: mk(() => 0) });
    return softmax(Array.from(logits.data)); };
}
