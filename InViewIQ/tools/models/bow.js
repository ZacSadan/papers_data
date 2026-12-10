// In-browser bag-of-words classifiers S1 (multinomial NB) and S2 (TF-IDF + logistic regression).
// Model JSON is exported by scripts/p4_s12_train.py. Tokenizer must match Python's exactly:
// lowercase -> NFKD -> drop combining marks -> tokens [a-z0-9]{2,}; n-grams joined with a single space
// (scikit-learn's convention). TF-IDF: sublinear tf (1 + ln tf), idf from training, L2 normalisation.
(function (root) {
  function tokenize(s) {
    s = (s || '').toLowerCase().normalize('NFKD').replace(/\p{M}/gu, '');
    return s.match(/[a-z0-9]{2,}/g) || [];
  }
  function counts(model, text) {
    const toks = tokenize(text), [lo, hi] = model.ngram, c = new Map();
    for (let n = lo; n <= hi; n++)
      for (let i = 0; i + n <= toks.length; i++) {
        const g = n === 1 ? toks[i] : toks.slice(i, i + n).join(' ');
        const j = model.index.get(g);
        if (j !== undefined) c.set(j, (c.get(j) || 0) + 1);
      }
    return c;
  }
  function softmax(z) {
    const m = Math.max(...z), e = z.map((v) => Math.exp(v - m)), s = e.reduce((a, b) => a + b, 0);
    return e.map((v) => v / s);
  }
  function load(json) {
    const m = typeof json === 'string' ? JSON.parse(json) : json;
    m.index = new Map(m.vocab.map((w, i) => [w, i]));
    return m;
  }
  function classify(m, text) {
    const t0 = (typeof performance !== 'undefined' ? performance : Date).now();
    const c = counts(m, text), K = m.classes.length, z = new Array(K);
    if (m.type === 'nb') {
      for (let k = 0; k < K; k++) {
        let s = m.class_log_prior[k]; const flp = m.feature_log_prob[k];
        for (const [j, n] of c) s += n * flp[j];
        z[k] = s;
      }
    } else {
      const x = []; let norm = 0;
      for (const [j, n] of c) { const v = (1 + Math.log(n)) * m.idf[j]; x.push([j, v]); norm += v * v; }
      norm = Math.sqrt(norm) || 1;
      for (let k = 0; k < K; k++) {
        let s = m.intercept[k]; const w = m.coef[k];
        for (const [j, v] of x) s += w[j] * v / norm;
        z[k] = s;
      }
    }
    const p = softmax(z); let best = 0;
    for (let k = 1; k < K; k++) if (p[k] > p[best]) best = k;
    const scores = {}; m.classes.forEach((c, k) => (scores[c] = p[k]));
    return { label: m.classes[best], p: p[best], scores, ms: (typeof performance !== 'undefined' ? performance : Date).now() - t0 };
  }
  const api = { tokenize, load, classify };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.InViewBow = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
