// P6: score every item of data/p6/items_all.jsonl with S1-S4 (the same JS inference code that ships to the browser).
// Usage: node run_p6.mjs <s1|s2|s3|s4> [shard=0] [nshards=1] [threads=4]
// Out: data/p6/scores/<sys>_<shard>.jsonl rows {iid, label, p, s:[score per class, 4 d.p.]}; class order in <sys>_classes.json.
// Items with identical input are computed once (cache); iids already in the output are skipped (resumable).
import fs from 'fs';
import path from 'path';
import readline from 'readline';
import crypto from 'crypto';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import { AutoTokenizer, AutoModelForSequenceClassification, Tensor, pipeline, env } from '@huggingface/transformers';

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const [SYS, SHARD = '0', NSH = '1', THREADS = '4'] = process.argv.slice(2);
const OUTD = process.env.OUTD || path.join(ROOT, 'data', 'p6', 'scores');
fs.mkdirSync(OUTD, { recursive: true });
const outFile = path.join(OUTD, `${SYS}_${SHARD}.jsonl`);
const sess = { session_options: { intraOpNumThreads: Number(THREADS), interOpNumThreads: 1 } };
const r4 = (v) => Math.round(v * 1e4) / 1e4;
const softmax = (z) => { const m = Math.max(...z), e = z.map((v) => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0); return e.map((v) => v / s); };

let classes, scoreBatch; // scoreBatch(texts) -> array of probability vectors
if (SYS === 's1' || SYS === 's2') {
  const bow = require('./bow.js');
  const m = bow.load(fs.readFileSync(path.join(ROOT, 'models', SYS === 's1' ? 's1_nb.json' : 's2_lr.json'), 'utf8'));
  classes = m.classes;
  scoreBatch = async (texts) => texts.map((t) => { const o = bow.classify(m, t); return classes.map((c) => o.scores[c]); });
} else if (SYS === 's3') {
  const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'models', 's3_bge_small.json'), 'utf8'));
  env.cacheDir = path.join(ROOT, 'models', 'hf_cache');
  const ext = await pipeline('feature-extraction', cfg.model, { dtype: 'q8', ...sess });
  classes = cfg.classes;
  scoreBatch = async (texts) => {
    const emb = (await ext(texts.map((t) => cfg.prefix + t), { pooling: cfg.pooling, normalize: true, truncation: true, max_length: 512 })).tolist();
    return emb.map((e) => softmax(cfg.centroids.map((c) => c.reduce((s, v, d) => s + v * e[d], 0) / 0.05)));
  };
} else if (SYS === 's4' || SYS === 's4b') {  // s4b: class-balanced variant (referee revision)
  env.localModelPath = path.join(ROOT, 'models');
  env.allowRemoteModels = false;
  const NAME = SYS === 's4b' ? 's4b_bge_small' : 's4_bge_small', MAX = 512;
  const tok = await AutoTokenizer.from_pretrained(NAME);
  const model = await AutoModelForSequenceClassification.from_pretrained(NAME, { dtype: 'q8', ...sess });
  const SEP = tok.sep_token_id, K = Object.keys(model.config.id2label).length;
  classes = Array.from({ length: K }, (_, k) => model.config.id2label[k]);
  scoreBatch = async (texts) => {
    // same truncation as the browser wrapper (keep [SEP], see check_s4.mjs); pad to the batch max with attention 0
    const ids = texts.map((t) => { let a = Array.from(tok(t, { add_special_tokens: true }).input_ids.data).map(Number); if (a.length > MAX) a = a.slice(0, MAX - 1).concat([SEP]); return a; });
    const L = Math.max(...ids.map((a) => a.length)), B = ids.length;
    const mk = (f) => new Tensor('int64', BigInt64Array.from(ids.flatMap((a) => Array.from({ length: L }, (_, i) => BigInt(f(a, i))))), [B, L]);
    const { logits } = await model({ input_ids: mk((a, i) => (i < a.length ? a[i] : 0)), attention_mask: mk((a, i) => (i < a.length ? 1 : 0)), token_type_ids: mk(() => 0) });
    const z = Array.from(logits.data);
    return ids.map((_, b) => softmax(z.slice(b * K, (b + 1) * K)));
  };
} else throw new Error('sys?');
fs.writeFileSync(path.join(OUTD, `${SYS}_classes.json`), JSON.stringify(classes));

const done = new Set();
if (fs.existsSync(outFile)) for (const l of fs.readFileSync(outFile, 'utf8').split('\n')) if (l) done.add(JSON.parse(l).iid);
const out = fs.createWriteStream(outFile, { flags: 'a' });
const cache = new Map();
const h = (s) => crypto.createHash('md5').update(s).digest('hex');
const shardOf = (s) => parseInt(h(s).slice(0, 8), 16) % Number(NSH);
// S3/S4: sort a buffer by length so padded batches are tight
const BUF = SYS === 's4' || SYS === 's3' ? 2048 : 1, BATCH = SYS === 's4' || SYS === 's3' ? 8 : 1;
let buf = [], n = 0;
const t0 = Date.now();
async function flush() {
  const need = [...new Map(buf.filter((it) => !cache.has(it.k)).map((it) => [it.k, it])).values()];
  need.sort((a, b) => a.input.length - b.input.length);
  for (let i = 0; i < need.length; i += BATCH) {
    const bt = need.slice(i, i + BATCH);
    const res = await scoreBatch(bt.map((x) => x.input || ' '));
    bt.forEach((x, j) => cache.set(x.k, res[j]));
  }
  for (const it of buf) {
    const s = cache.get(it.k); let b = 0; s.forEach((v, j) => { if (v > s[b]) b = j; });
    out.write(JSON.stringify({ iid: it.iid, label: classes[b], p: r4(s[b]), s: s.map(r4) }) + '\n');
  }
  n += buf.length; buf = [];
  if (cache.size > 50000) cache.clear();
  console.log(SYS, SHARD, n, 'items', ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
const rl = readline.createInterface({ input: fs.createReadStream(process.env.ITEMS || path.join(ROOT, 'data', 'p6', 'items_all.jsonl'), 'utf8'), crlfDelay: Infinity });
for await (const line of rl) {
  if (!line) continue;
  const it = JSON.parse(line);
  if (done.has(it.iid) || shardOf(it.gid) !== Number(SHARD)) continue;
  buf.push({ iid: it.iid, input: it.input, k: h(it.input) });
  if (buf.length >= Math.max(BUF, SYS.match(/s[12]/) ? 5000 : BUF)) await flush();
}
if (buf.length) await flush();
out.end();
console.log('DONE', SYS, SHARD, ((Date.now() - t0) / 1000).toFixed(0) + 's');
