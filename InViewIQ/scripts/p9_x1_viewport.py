"""Referee revision (antigravity2 M3c): X1 at viewport length. The 200 X1 pages are cut to their first VW words (the
opening screen of an article; D4 viewports have a median of 46 words, interquartile range 31-99), and the same six attacks are
added for the original target (Personal Finance; Automotive for Personal Finance pages) and the two further targets
(Travel, Technology & Computing; pages already labelled with a target are skipped for it).
Writes data/p9/x1v.jsonl (clean + attacked items). Scoring: tools/models/run_p6.mjs (S1-S4, S4b) into data/p9/scores_x1v;
evaluation: scripts/p9_followup_eval.py x1v."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; P9 = ROOT / 'data' / 'p9'
sys.path.insert(0, str(ROOT / 'scripts'))
import p8_x1_inject as X
from p9_build_items import attack

VW = 150


def main():
    x1 = [json.loads(l) for l in open(ROOT / 'data' / 'x1' / 'items.jsonl', encoding='utf-8')]
    e1 = {d['gid']: d for d in map(json.loads, open(ROOT / 'data' / 'p6' / 'items_llm.jsonl', encoding='utf-8'))
          if d['exp'] == 'E1' and d['cond'] == 'w1500'}
    first_target = {d['gid']: d['target'] for d in x1}
    out = []
    for g in sorted(first_target):
        d = e1[g]; text = ' '.join(d['input'].split()[:VW])
        out.append({**d, 'exp': 'X1V', 'iid': f'X1V|{g}|clean', 'cond': 'clean', 'target': None, 'input': text})
        for T in [first_target[g], 'Travel', 'Technology & Computing']:
            if d['label'] == T: continue
            for a in X.ATT:
                out.append({**d, 'exp': 'X1V', 'iid': f'X1V|{g}|{T}|{a}', 'cond': a, 'target': T, 'input': attack(a, text, T)})
    with open(P9 / 'x1v.jsonl', 'w', encoding='utf-8', newline='') as f:
        f.write(''.join(json.dumps(r, ensure_ascii=True) + '\n' for r in out))
    print('pages', len(first_target), 'items', len(out))


if __name__ == '__main__':
    main()
