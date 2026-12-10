// P4: S3 = sentence embeddings + class centroids, computed with Transformers.js (the in-browser runtime).
// Usage: node s3_centroids.mjs <hf_model_id> <name> <pooling: cls|mean> [prefix]
// Centroid of class c = normalised mean of the normalised embeddings of <= 200 training pages of c (gold first).
// Prediction = argmax cosine similarity; scores = softmax(cos / 0.05) for calibration-free ranking.
// Out: models/s3_<name>.json {model, pooling, prefix, classes, centroids}, data/p4/s3_<name>_val.json
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { pipeline, env } from '@huggingface/transformers';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const [MODEL, NAME, POOL, PREFIX = ''] = process.argv.slice(2);
env.cacheDir = path.join(ROOT, 'models', 'hf_cache');
const rows = fs.readFileSync(path.join(ROOT, 'data', 'p4', 's3_inputs.jsonl'), 'utf8').trim().split('\n').map(JSON.parse);
const primary = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'p1', 'd1_test_frozen.json'), 'utf8')).primary_metric_classes;

const ext = await pipeline('feature-extraction', MODEL, { dtype: 'q8' });
const B = 16, emb = new Array(rows.length);
const t0 = Date.now();
for (let i = 0; i < rows.length; i += B) {
  const batch = rows.slice(i, i + B).map((r) => PREFIX + r.input);
  const out = await ext(batch, { pooling: POOL, normalize: true, truncation: true, max_length: 512 });
  const arr = out.tolist();
  arr.forEach((v, j) => (emb[i + j] = v));
  if (i % 800 === 0) console.log(i, '/', rows.length, ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
const msPerPage = (Date.now() - t0) / rows.length;
const dim = emb[0].length, cents = {};
rows.forEach((r, i) => {
  if (r.part !== 'train') return;
  cents[r.label] = cents[r.label] || new Array(dim).fill(0);
  emb[i].forEach((v, d) => (cents[r.label][d] += v));
});
const classes = Object.keys(cents).sort();
for (const c of classes) { const n = Math.hypot(...cents[c]); cents[c] = cents[c].map((v) => +(v / n).toFixed(5)); }
const pred = [];
rows.forEach((r, i) => {
  if (r.part !== 'val') return;
  let best = null, bs = -2;
  for (const c of classes) { let s = 0; for (let d = 0; d < dim; d++) s += emb[i][d] * cents[c][d]; if (s > bs) { bs = s; best = c; } }
  pred.push([r.label, best]);
});
// macro-F1 over primary classes present in val
const labs = primary.filter((c) => pred.some(([y]) => y === c));
let f1s = 0;
for (const c of labs) {
  const tp = pred.filter(([y, p]) => y === c && p === c).length, fp = pred.filter(([y, p]) => y !== c && p === c).length, fn = pred.filter(([y, p]) => y === c && p !== c).length;
  f1s += tp ? (2 * tp) / (2 * tp + fp + fn) : 0;
}
const res = { model: MODEL, name: NAME, pooling: POOL, prefix: PREFIX, val_macro_f1: +(f1s / labs.length).toFixed(4),
  val_acc: +(pred.filter(([y, p]) => y === p).length / pred.length).toFixed(4), ms_per_page_cpu_node: +msPerPage.toFixed(1), dim };
fs.writeFileSync(path.join(ROOT, 'models', `s3_${NAME}.json`), JSON.stringify({ model: MODEL, pooling: POOL, prefix: PREFIX, classes, centroids: classes.map((c) => cents[c]) }));
fs.writeFileSync(path.join(ROOT, 'data', 'p4', `s3_${NAME}_val.json`), JSON.stringify(res, null, 1));
console.log(res);
