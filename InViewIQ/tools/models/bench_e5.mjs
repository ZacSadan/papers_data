// E5 (CPU part): per-item latency of S1-S4 with the same JS inference code as the browser build, in Node on this laptop.
// One item at a time (batch 1), warm (after 10 warm-up items); cold = load time + first item. Inputs: 200 D4 viewports (all visible
// text, V0) and 200 D1-test pages (first 1,500 words). NB: Node runs ONNX through onnxruntime-node (native), the browser through
// onnxruntime-web (WASM/WebGPU); browser numbers for S3/S4 will be higher. Usage: node bench_e5.mjs <s1|s2|s3|s4> [threads=1]
import fs from 'fs';
import readline from 'readline';
import path from 'path';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import { AutoTokenizer, AutoModelForSequenceClassification, Tensor, pipeline, env } from '@huggingface/transformers';
const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const [SYS, THREADS = '1'] = process.argv.slice(2);
const sess = { session_options: { intraOpNumThreads: Number(THREADS), interOpNumThreads: 1 } };
const softmax = (z) => { const m = Math.max(...z), e = z.map((v) => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0); return e.map((v) => v / s); };
// items_all.jsonl is too large for one string: stream it
const sets = { viewport: [], page: [] };
const rl = readline.createInterface({ input: fs.createReadStream(path.join(ROOT, 'data', 'p6', 'items_all.jsonl')), crlfDelay: Infinity });
for await (const l of rl) {
  if (!l) continue; const x = JSON.parse(l);
  if (x.exp === 'D4' && x.cond === 'v0_all' && sets.viewport.length < 210) sets.viewport.push(x.input || ' ');
  if (x.exp === 'E1' && x.cond === 'w1500' && sets.page.length < 210) sets.page.push(x.input || ' ');
  if (sets.viewport.length >= 210 && sets.page.length >= 210) { rl.close(); break; }
}
const tLoad0 = performance.now();
let score;
if (SYS === 's1' || SYS === 's2') {
  const bow = require('./bow.js');
  const m = bow.load(fs.readFileSync(path.join(ROOT, 'models', SYS === 's1' ? 's1_nb.json' : 's2_lr.json'), 'utf8'));
  score = async (t) => bow.classify(m, t);
} else if (SYS === 's3') {
  const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'models', 's3_bge_small.json'), 'utf8'));
  env.cacheDir = path.join(ROOT, 'models', 'hf_cache');
  const ext = await pipeline('feature-extraction', cfg.model, { dtype: 'q8', ...sess });
  score = async (t) => { const e = (await ext([cfg.prefix + t], { pooling: cfg.pooling, normalize: true, truncation: true, max_length: 512 })).tolist()[0];
    return softmax(cfg.centroids.map((c) => c.reduce((s, v, d) => s + v * e[d], 0) / 0.05)); };
} else {
  env.localModelPath = path.join(ROOT, 'models'); env.allowRemoteModels = false;
  const tok = await AutoTokenizer.from_pretrained('s4_bge_small');
  const model = await AutoModelForSequenceClassification.from_pretrained('s4_bge_small', { dtype: 'q8', ...sess });
  const SEP = tok.sep_token_id;
  score = async (t) => { let a = Array.from(tok(t, { add_special_tokens: true }).input_ids.data).map(Number); if (a.length > 512) a = a.slice(0, 511).concat([SEP]);
    const mk = (f) => new Tensor('int64', BigInt64Array.from(a.map((v, i) => BigInt(f(v, i)))), [1, a.length]);
    const { logits } = await model({ input_ids: mk((v) => v), attention_mask: mk(() => 1), token_type_ids: mk(() => 0) });
    return softmax(Array.from(logits.data)); };
}
const loadMs = performance.now() - tLoad0;
const q = (a, p) => { const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
const res = { sys: SYS, threads: Number(THREADS), load_ms: Math.round(loadMs), rss_mb: 0 };
for (const [name, texts] of Object.entries(sets)) {
  const t1 = performance.now(); await score(texts[0]); const first = performance.now() - t1;
  for (const t of texts.slice(1, 10)) await score(t);
  const ms = [];
  for (const t of texts.slice(10)) { const a = performance.now(); await score(t); ms.push(performance.now() - a); }
  Object.assign(res, { [`${name}_first_ms`]: Math.round(first), [`${name}_median_ms`]: +q(ms, 0.5).toFixed(1), [`${name}_p95_ms`]: +q(ms, 0.95).toFixed(1) });
}
res.rss_mb = Math.round(process.memoryUsage().rss / 2 ** 20);
console.log(JSON.stringify(res));
fs.appendFileSync(path.join(ROOT, 'data', 'p6', 'e5_node.jsonl'), JSON.stringify({ ...res, at: new Date().toISOString() }) + '\n');
