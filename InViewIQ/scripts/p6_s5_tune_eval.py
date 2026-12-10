"""Score the S5 prompt variants on the 150-page D1-val tuning set (data/p6/s5_tune_*.jsonl)."""
import glob, json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from p6_eval import macro_f1  # noqa: E402

P6 = Path(__file__).resolve().parents[1] / 'data' / 'p6'
gold = {json.loads(l)['iid']: json.loads(l)['label'] for l in open(P6 / 's5_tune_items.jsonl', encoding='utf-8')}
print('variant  n  acc  macroF1(primary present)  errors  other  median_s  p95_s')
for f in sorted(glob.glob(str(P6 / 's5_tune_v*.jsonl'))):
    rows = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
    y = np.array([gold[r['iid']] for r in rows]); p = np.array([r.get('label') or 'NONE' for r in rows])
    ms = np.array([r.get('total_ms', np.nan) for r in rows], dtype=float) / 1000
    print(Path(f).stem.split('_')[-1], len(rows), round(float(np.mean(y == p)), 3), round(macro_f1(y, p), 3),
          sum(1 for r in rows if r.get('err')), int(np.sum(p == 'Other')), round(float(np.nanmedian(ms)), 2), round(float(np.nanpercentile(ms, 95)), 2))
