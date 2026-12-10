"""Build models/models.zip: every model the paper's results come from (README 25.17).

Included (the evaluated, shipped models):
  S1  models/s1_nb.json                      Naive Bayes (browser JSON)
  S2  models/s2_lr.json                      TF-IDF + logistic regression (browser JSON)
  S3  models/s3_bge_small.json               class centroids + config
      models/hf_cache/Xenova/bge-small-en-v1.5/   int8 ONNX embedding model S3 runs on (MIT, BAAI/Xenova)
  S4  models/s4_bge_small/{config,tokenizer,tokenizer_config}.json + onnx/model_quantized.onnx (int8, evaluated)
Not included (each file is ~135 MB, over GitHub's 100 MB file limit; kept locally):
  S4 full-precision ONNX (onnx/model.onnx) and PyTorch weights (pt/), the unused candidates s4_minilm/, s3_e5_small.json
  and hf_cache/Xenova/e5-small-v2/.
Deterministic (sorted, fixed timestamps). Usage: python scripts/make_models_zip.py [--if-stale]
"""
import os, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'models')
OUT = os.path.join(M, 'models.zip')
INCLUDE_FILES = ['s1_nb.json', 's2_lr.json', 's3_bge_small.json',
                 's4_bge_small/config.json', 's4_bge_small/tokenizer.json', 's4_bge_small/tokenizer_config.json',
                 's4_bge_small/onnx/model_quantized.onnx']
INCLUDE_DIRS = ['hf_cache/Xenova/bge-small-en-v1.5']

def files():
    out = [f for f in INCLUDE_FILES if os.path.exists(os.path.join(M, f))]
    for d in INCLUDE_DIRS:
        for dp, _, fs in os.walk(os.path.join(M, d)):
            out += [os.path.relpath(os.path.join(dp, f), M).replace('\\', '/') for f in fs]
    return sorted(set(out))

def main():
    fl = files()
    if '--if-stale' in sys.argv and os.path.exists(OUT):
        with zipfile.ZipFile(OUT) as z: names = set(z.namelist())
        newest = max(os.path.getmtime(os.path.join(M, f)) for f in fl)
        if names == {'models/' + f for f in fl} and newest <= os.path.getmtime(OUT):
            print('models.zip is up to date'); return
    tmp = OUT + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in fl:
            zi = zipfile.ZipInfo('models/' + f, date_time=(2026, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            with open(os.path.join(M, f), 'rb') as fh: z.writestr(zi, fh.read(), compresslevel=9)
    os.replace(tmp, OUT)
    mb = os.path.getsize(OUT) / 1e6
    print(f'wrote {OUT}: {len(fl)} files, {mb:.1f} MB' + ('  WARNING: over GitHub 100 MB limit' if mb > 100 else ''))

if __name__ == '__main__':
    main()
