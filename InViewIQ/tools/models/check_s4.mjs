// P4 check: S4 (int8 ONNX) in Transformers.js vs. onnxruntime-Python reference on 500 validation pages.
// Usage: node check_s4.mjs <model_dir_name>   (models/<name>/ with onnx/model_quantized.onnx)
//
// NOTE (found 2026-12-08): Transformers.js 4.3.2 truncates AFTER adding special tokens, so a long input loses its
// final [SEP]; Python (tokenizers) keeps [CLS] ... [SEP]. S4 was trained with [SEP], so the in-browser wrapper
// tokenises without truncation and keeps the first (max-1) ids plus the [SEP] id.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { AutoTokenizer, AutoModelForSequenceClassification, Tensor, env } from '@huggingface/transformers';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const NAME = process.argv[2] || 's4_bge_small';
env.localModelPath = path.join(ROOT, 'models');
env.allowRemoteModels = false;
const tok = await AutoTokenizer.from_pretrained(NAME);
const model = await AutoModelForSequenceClassification.from_pretrained(NAME, { dtype: 'q8' });
const id2label = model.config.id2label, SEP = tok.sep_token_id, MAX = 512;

export async function classifyS4(text) {
  let ids = Array.from(tok(text, { add_special_tokens: true }).input_ids.data).map(Number);
  if (ids.length > MAX) ids = ids.slice(0, MAX - 1).concat([SEP]);
  const t = (a) => new Tensor('int64', BigInt64Array.from(a.map(BigInt)), [1, a.length]);
  const { logits } = await model({ input_ids: t(ids), attention_mask: t(ids.map(() => 1)), token_type_ids: t(ids.map(() => 0)) });
  const z = Array.from(logits.data), m = Math.max(...z), e = z.map((v) => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0);
  let k = 0; z.forEach((_, i) => { if (z[i] > z[k]) k = i; });
  return { label: id2label[k], p: e[k] / s };
}

const ref = fs.readFileSync(path.join(ROOT, 'data', 'p4', `${NAME}_py_ref.jsonl`), 'utf8').trim().split('\n').map(JSON.parse);
let agree = 0, maxdp = 0; const ms = [];
for (const r of ref) {
  const t0 = performance.now();
  const o = await classifyS4(r.input);
  ms.push(performance.now() - t0);
  if (o.label === r.label) agree++;
  maxdp = Math.max(maxdp, Math.abs(o.p - r.p));
}
ms.sort((a, b) => a - b);
const res = { name: NAME, n: ref.length, label_agreement: agree / ref.length, max_abs_diff_top_prob: +maxdp.toFixed(5),
  median_ms_node_cpu: +ms[ms.length >> 1].toFixed(1), p95_ms_node_cpu: +ms[Math.floor(ms.length * 0.95)].toFixed(1) };
fs.writeFileSync(path.join(ROOT, 'data', 'p4', `${NAME}_js_check.json`), JSON.stringify(res, null, 1));
console.log(res);
