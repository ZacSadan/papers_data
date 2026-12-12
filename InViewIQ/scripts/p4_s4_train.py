"""P4: S4 = fine-tuned compact encoder, exported to ONNX (fp32 + dynamic int8) for Transformers.js.

Usage: python p4_s4_train.py <hf_model_id> <out_name> [batch] [grad_accum] [lr]
Protocol (README 13.3): fp16, <= 3 epochs, max length 512 (head of title + "\n\n" + text), evaluation on D1-val
every half epoch, keep the checkpoint with the best val macro-F1 (primary classes present in val) = early stopping.
Train = D1-train (gold + silver). The test split is not used.
Outputs: models/<out_name>/{config.json, tokenizer files, onnx/model.onnx, onnx/model_quantized.onnx},
         data/p4/<out_name>_train.json (curve, timings), data/p4/<out_name>_py_ref.jsonl (500 val pages, ORT int8)
"""
import json, sys, time, math, random
from pathlib import Path
import numpy as np, pandas as pd, torch
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification, get_linear_schedule_with_warmup
from sklearn.metrics import f1_score, accuracy_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from p4_s12_train import page_input

MODEL_ID, NAME = sys.argv[1], sys.argv[2]
BATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 16
ACCUM = int(sys.argv[4]) if len(sys.argv) > 4 else 1
LR = float(sys.argv[5]) if len(sys.argv) > 5 else 5e-5
EPOCHS, MAXLEN, SEED = 3, 512, 13
import os
EXPORT_ONLY = os.environ.get('EXPORT_ONLY') == '1'
# referee revision (README 25.22): CLASS_WEIGHT=1 trains the class-balanced variant (S4b): cross-entropy weighted by
# (N / (K * n_c)) ** 0.5, i.e. the square root of inverse class frequency, so rare classes are not ignored.
CLASS_WEIGHT = os.environ.get('CLASS_WEIGHT') == '1'
OUTM, OUTD = ROOT / 'models' / NAME, ROOT / 'data' / 'p4'
OUTM.mkdir(parents=True, exist_ok=True); OUTD.mkdir(parents=True, exist_ok=True)
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)


def main():
    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet')
    primary = json.load(open(ROOT / 'data' / 'p1' / 'd1_test_frozen.json'))['primary_metric_classes']
    classes = sorted(d1[d1.split == 'train'].label.unique())
    c2i = {c: i for i, c in enumerate(classes)}
    tr, va = d1[d1.split == 'train'], d1[d1.split == 'val']
    eval_labels = [c for c in primary if c in set(va.label)]
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID, num_labels=len(classes),
             id2label={i: c for c, i in c2i.items()}, label2id=c2i).cuda()

    def enc(df):
        e = tok([page_input(a, b) for a, b in zip(df.title, df.text)], truncation=True, max_length=MAXLEN)
        return [dict({k: e[k][i] for k in e}, labels=c2i[l]) for i, l in enumerate(df.label)]
    t0 = time.time(); Etr, Eva = enc(tr), enc(va); tok_s = time.time() - t0
    cnt = np.bincount([c2i[l] for l in tr.label], minlength=len(classes)).astype(float)
    CW = torch.tensor((cnt.sum() / (len(classes) * np.maximum(cnt, 1))) ** 0.5, dtype=torch.float32).cuda()
    coll = lambda b: tok.pad(b, return_tensors='pt')
    # length-bucketed batches cut padding (sorted chunks, shuffled order)
    def batches(E, shuffle):
        idx = sorted(range(len(E)), key=lambda i: len(E[i]['input_ids']))
        bs = [idx[i:i + BATCH] for i in range(0, len(idx), BATCH)]
        if shuffle: random.shuffle(bs)
        return bs
    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01)
    steps_per_epoch = math.ceil(len(Etr) / BATCH / ACCUM)
    sch = get_linear_schedule_with_warmup(opt, int(0.06 * steps_per_epoch * EPOCHS), steps_per_epoch * EPOCHS)
    scaler = torch.amp.GradScaler()

    def evaluate():
        model.eval(); P = []
        with torch.no_grad():
            for b in batches(Eva, False):
                x = coll([Eva[i] for i in b]); x.pop('labels')
                with torch.autocast('cuda', dtype=torch.float16):
                    lg = model(**{k: v.cuda() for k, v in x.items()}).logits
                P += list(zip(b, lg.argmax(-1).tolist()))
        model.train()
        pred = [classes[p] for _, p in sorted(P)]
        return f1_score(va.label, pred, labels=eval_labels, average='macro', zero_division=0), accuracy_score(va.label, pred)

    curve, best, t_train = [], (-1, None), time.time()
    if EXPORT_ONLY:
        EPOCHS_RUN = 0
    else:
        EPOCHS_RUN = EPOCHS
    model.train(); step = 0
    for ep in range(EPOCHS_RUN):
        bl = batches(Etr, True); half = len(bl) // 2
        for bi, b in enumerate(bl):
            x = coll([Etr[i] for i in b])
            with torch.autocast('cuda', dtype=torch.float16):
                if CLASS_WEIGHT:
                    lab = x.pop('labels').cuda()
                    lg = model(**{k: v.cuda() for k, v in x.items()}).logits.float()
                    loss = torch.nn.functional.cross_entropy(lg, lab, weight=CW) / ACCUM
                else:
                    loss = model(**{k: v.cuda() for k, v in x.items()}).loss / ACCUM
            scaler.scale(loss).backward()
            if (bi + 1) % ACCUM == 0:
                scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                scaler.step(opt); scaler.update(); opt.zero_grad(); sch.step(); step += 1
            if bi + 1 in (half, len(bl)):
                f1, acc = evaluate()
                curve.append({'epoch': ep + (0.5 if bi + 1 == half else 1.0), 'val_macro_f1': round(f1, 4), 'val_acc': round(acc, 4),
                              'loss': round(loss.item() * ACCUM, 4), 'min': round((time.time() - t_train) / 60, 1)})
                print(curve[-1], flush=True)
                if f1 > best[0]:
                    best = (f1, curve[-1]); model.save_pretrained(OUTM / 'pt'); tok.save_pretrained(OUTM / 'pt')
    train_min = (time.time() - t_train) / 60

    # ---- export best checkpoint to ONNX + int8
    from onnxruntime.quantization import quantize_dynamic, QuantType
    import onnxruntime as ort
    best_m = AutoModelForSequenceClassification.from_pretrained(OUTM / 'pt').eval()
    (OUTM / 'onnx').mkdir(exist_ok=True)
    # dynamo exporter: the legacy tracer fails on transformers-5 mask code. Dummy batch of 2 with padding, so the
    # batch dimension is not specialised to 1.
    dummy = tok(['hello world, this is a test sentence', 'another one'], padding=True, return_tensors='pt')
    names = list(dummy.keys())
    Bd, Sd = torch.export.Dim('batch', min=1, max=64), torch.export.Dim('seq', min=2, max=MAXLEN)
    ep = torch.onnx.export(best_m, args=(), kwargs={k: dummy[k] for k in names}, dynamo=True,
                           dynamic_shapes={k: {0: Bd, 1: Sd} for k in names}, input_names=names, output_names=['logits'])
    ep.save(str(OUTM / 'onnx' / 'model.onnx'), external_data=False)
    import onnx                                   # the dynamo graph carries stale value_info shapes that break
    om = onnx.load(str(OUTM / 'onnx' / 'model.onnx'))   # ORT's shape inference during quantisation: drop them
    del om.graph.value_info[:]
    onnx.save(om, str(OUTM / 'onnx' / 'model.onnx'))
    quantize_dynamic(str(OUTM / 'onnx' / 'model.onnx'), str(OUTM / 'onnx' / 'model_quantized.onnx'), weight_type=QuantType.QInt8)
    best_m.config.save_pretrained(OUTM); tok.save_pretrained(OUTM)
    sess = ort.InferenceSession(str(OUTM / 'onnx' / 'model_quantized.onnx'), providers=['CPUExecutionProvider'])
    ref, agree_fp = [], 0
    for i, r in enumerate(va.head(500).itertuples()):
        x = page_input(r.title, r.text)
        e = tok([x], truncation=True, max_length=MAXLEN, return_tensors='np')
        lg = sess.run(None, {k: e[k].astype(np.int64) for k in names})[0][0]
        p = np.exp(lg - lg.max()); p /= p.sum()
        ref.append({'i': i, 'input': x, 'label': classes[int(p.argmax())], 'p': float(p.max())})
    with open(OUTD / f'{NAME}_py_ref.jsonl', 'w', encoding='utf-8') as f:
        for r in ref: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    # int8 vs fp32-best on val: macro-F1 of the quantized model on all val pages
    preds = []
    for r in va.itertuples():
        e = tok([page_input(r.title, r.text)], truncation=True, max_length=MAXLEN, return_tensors='np')
        preds.append(classes[int(sess.run(None, {k: e[k].astype(np.int64) for k in names})[0][0].argmax())])
    q_f1 = f1_score(va.label, preds, labels=eval_labels, average='macro', zero_division=0)
    info = {'model_id': MODEL_ID, 'classes': classes, 'batch': BATCH, 'accum': ACCUM, 'lr': LR, 'epochs': EPOCHS, 'maxlen': MAXLEN,
            'tokenize_s': round(tok_s, 1), 'train_min': round(train_min, 1), 'curve': curve, 'best': best[1],
            'int8_val_macro_f1': round(q_f1, 4), 'onnx_mb': round((OUTM / 'onnx' / 'model.onnx').stat().st_size / 1e6, 1),
            'onnx_int8_mb': round((OUTM / 'onnx' / 'model_quantized.onnx').stat().st_size / 1e6, 1),
            'gpu': torch.cuda.get_device_name(0)}
    json.dump(info, open(OUTD / f'{NAME}_train.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in info.items() if k not in ('classes', 'curve')}, indent=1))


if __name__ == '__main__':
    main()
