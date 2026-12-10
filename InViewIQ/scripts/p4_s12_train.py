"""P4: train S1 (multinomial Naive Bayes) and S2 (TF-IDF + logistic regression) on D1-train; select on D1-val.

Input string (shared by all systems): title + "\n\n" + text.
Tokenizer (identical in tools/models/bow.js): lowercase, NFKD, drop combining marks, tokens [a-z0-9]{2,}.
Selection: macro-F1 on D1-val (gold) over the primary classes present in val. The test split is not used here.
Exports (for in-browser inference): models/s1_nb.json, models/s2_lr.json; results: data/p4/s12_grid.json
"""
import json, re, time, unicodedata, itertools, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, accuracy_score

ROOT = Path(__file__).resolve().parent.parent
OUT, MOD = ROOT / 'data' / 'p4', ROOT / 'models'
OUT.mkdir(parents=True, exist_ok=True); MOD.mkdir(exist_ok=True)
TOK = re.compile(r'[a-z0-9]{2,}')


def tok(s):
    s = unicodedata.normalize('NFKD', (s or '').lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return TOK.findall(s)


def page_input(title, text):
    t = title if isinstance(title, str) else ''      # NaN when Readability found no title
    return t + '\n\n' + (text if isinstance(text, str) else '')


def main():
    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet')
    primary = json.load(open(ROOT / 'data' / 'p1' / 'd1_test_frozen.json'))['primary_metric_classes']
    tr, va = d1[d1.split == 'train'], d1[d1.split == 'val']
    Xtr = [page_input(a, b) for a, b in zip(tr.title, tr.text)]; ytr = tr.label.values
    Xva = [page_input(a, b) for a, b in zip(va.title, va.text)]; yva = va.label.values
    eval_labels = [c for c in primary if c in set(yva)]
    mf1 = lambda y, p: f1_score(y, p, labels=eval_labels, average='macro', zero_division=0)
    grid, best = [], {}
    for ngram, maxf in itertools.product([(1, 1), (1, 2)], [20000, 50000]):
        cv = CountVectorizer(tokenizer=tok, lowercase=False, token_pattern=None, ngram_range=ngram, max_features=maxf, min_df=3)
        Ctr = cv.fit_transform(Xtr); Cva = cv.transform(Xva)
        for alpha in [0.01, 0.03, 0.1, 0.3, 1.0]:
            m = MultinomialNB(alpha=alpha).fit(Ctr, ytr); p = m.predict(Cva)
            r = dict(sys='S1', ngram=ngram, max_features=maxf, alpha=alpha, val_macro_f1=round(mf1(yva, p), 4), val_acc=round(accuracy_score(yva, p), 4))
            grid.append(r); print(r, flush=True)
            if r['val_macro_f1'] > best.get('S1', ({},))[0].get('val_macro_f1', -1): best['S1'] = (r, cv, m)
        tf = TfidfTransformer(sublinear_tf=True); Ttr = tf.fit_transform(Ctr); Tva = tf.transform(Cva)
        for C, cw in itertools.product([1.0, 4.0, 16.0], [None, 'balanced']):
            t0 = time.time()
            m = LogisticRegression(C=C, class_weight=cw, max_iter=3000).fit(Ttr, ytr); p = m.predict(Tva)
            r = dict(sys='S2', ngram=ngram, max_features=maxf, C=C, class_weight=cw, val_macro_f1=round(mf1(yva, p), 4),
                     val_acc=round(accuracy_score(yva, p), 4), fit_s=round(time.time() - t0, 1))
            grid.append(r); print(r, flush=True)
            if r['val_macro_f1'] > best.get('S2', ({},))[0].get('val_macro_f1', -1): best['S2'] = (r, cv, m, tf)
    json.dump({'grid': grid, 'best': {k: v[0] for k, v in best.items()}, 'eval_labels': eval_labels}, open(OUT / 's12_grid.json', 'w'), indent=1)

    # ---- export (rounded floats; JS agreement is checked separately)
    r1, cv1, nb = best['S1']
    vocab = cv1.get_feature_names_out().tolist()
    json.dump({'type': 'nb', 'ngram': list(r1['ngram']), 'classes': nb.classes_.tolist(), 'vocab': vocab,
               'class_log_prior': np.round(nb.class_log_prior_, 5).tolist(),
               'feature_log_prob': np.round(nb.feature_log_prob_, 4).tolist(), 'selection': r1},
              open(MOD / 's1_nb.json', 'w'), separators=(',', ':'))
    r2, cv2, lr, tf2 = best['S2']
    json.dump({'type': 'lr', 'ngram': list(r2['ngram']), 'classes': lr.classes_.tolist(), 'vocab': cv2.get_feature_names_out().tolist(),
               'idf': np.round(tf2.idf_, 5).tolist(), 'coef': np.round(lr.coef_, 4).tolist(), 'intercept': np.round(lr.intercept_, 5).tolist(),
               'selection': r2}, open(MOD / 's2_lr.json', 'w'), separators=(',', ':'))
    # Python reference predictions on val for the JS agreement check
    ref = []
    for i, x in enumerate(Xva[:500]):
        p1 = nb.predict_proba(cv1.transform([x]))[0]; p2 = lr.predict_proba(tf2.transform(cv2.transform([x])))[0]
        ref.append({'i': i, 'input': x, 's1': nb.classes_[p1.argmax()], 's1_p': float(p1.max()), 's2': lr.classes_[p2.argmax()], 's2_p': float(p2.max())})
    with open(OUT / 's12_py_ref.jsonl', 'w', encoding='utf-8') as f:
        for r in ref: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for k in ('S1', 'S2'): print('BEST', k, best[k][0])


if __name__ == '__main__':
    main()
