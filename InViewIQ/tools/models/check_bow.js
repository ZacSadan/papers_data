// P4 check: JS (bow.js) vs Python (scikit-learn) predictions for S1/S2 on 500 validation pages.
const fs = require('fs'), path = require('path');
const bow = require('./bow.js');
const ROOT = path.resolve(__dirname, '..', '..');
const ref = fs.readFileSync(path.join(ROOT, 'data', 'p4', 's12_py_ref.jsonl'), 'utf8').trim().split('\n').map(JSON.parse);
const res = {};
for (const [sys, file] of [['s1', 's1_nb.json'], ['s2', 's2_lr.json']]) {
  const m = bow.load(fs.readFileSync(path.join(ROOT, 'models', file), 'utf8'));
  let agree = 0, maxdp = 0; const ms = [];
  for (const r of ref) {
    const o = bow.classify(m, r.input);
    if (o.label === r[sys]) agree++;
    maxdp = Math.max(maxdp, Math.abs(o.p - r[sys + '_p'])); ms.push(o.ms);
  }
  ms.sort((a, b) => a - b);
  res[sys] = { n: ref.length, label_agreement: agree / ref.length, max_abs_diff_top_prob: +maxdp.toFixed(5),
               median_ms: +ms[ms.length >> 1].toFixed(3), p95_ms: +ms[Math.floor(ms.length * 0.95)].toFixed(3),
               model_bytes: fs.statSync(path.join(ROOT, 'models', file)).size };
}
fs.writeFileSync(path.join(ROOT, 'data', 'p4', 's12_js_check.json'), JSON.stringify(res, null, 1));
console.log(res);
