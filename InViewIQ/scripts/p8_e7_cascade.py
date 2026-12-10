"""E7: expected accuracy/latency of the device router (tools/harness/public/router.js) under device-mix scenarios.
Accuracy per tier = measured V3 viewport accuracy on D4 (data/p6/mix_v0_all.csv) and agreement with the E8 judge (data/e8/cc/summary.json);
latency = measured browser medians/p95 (data/p6/e5_browser.jsonl, paper tab:e5). Tier shares are ESTIMATES (E6), given as low/mid/high scenarios."""
import json, csv
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
mix = {(r['sys'], r['exp']): r for r in csv.DictReader(open(ROOT / 'data/p6/mix_v0_all.csv'))}
e8 = {r['sys']: r for r in json.load(open(ROOT / 'data/e8/cc/summary.json'))['A_systems']}
tier = {  # accuracy on D4 (V3), agreement with E8 judge (V3), latency median / p95 ms per viewport
 'server': dict(acc=float(mix[('s4', 'D4')]['acc_crawler']), e8=e8['s4']['agree_crawler'], ms=0, p95=0),
 's2':     dict(acc=float(mix[('s2', 'D4')]['acc_mix']), e8=e8['s2']['agree_v3'], ms=0.1, p95=0.5),
 's4':     dict(acc=float(mix[('s4', 'D4')]['acc_mix']), e8=e8['s4']['agree_v3'], ms=71, p95=323),
 's4-mt':  dict(acc=float(mix[('s4', 'D4')]['acc_mix']), e8=e8['s4']['agree_v3'], ms=38, p95=165)}
# E6 estimates (shares of page views): no-JS/bot-like 1-3%; low-end (deviceMemory<=2, <=2 cores, saveData) 5-30%;
# cross-origin isolated pages with >=4 cores 0-30% (COOP/COEP is rare on publisher pages); the rest S4 single-thread.
# Router v2 (after throttled E5): S4 only on laptop-class devices (>= 8 GB, >= 8 cores, not mobile). Mobile ~52% of page views
# (StatCounter 2026) -> S2; plus non-laptop-class desktops. Scenarios vary the laptop-class share of desktop traffic.
scen = {'few-laptop-class': {'server': .03, 's2': .85, 's4-mt': 0.0}, 'mid': {'server': .02, 's2': .70, 's4-mt': .03},
        'many-laptop-class': {'server': .01, 's2': .55, 's4-mt': .10}}
rows = []
for name, sh in scen.items():
    sh = dict(sh); sh['s4'] = 1 - sum(sh.values())
    r = {'scenario': name, **{f'share_{k}': round(v, 2) for k, v in sh.items()}}
    for m in ['acc', 'e8']:
        r[f'exp_{m}'] = round(sum(sh[k] * tier[k][m] for k in sh), 3)
    r['exp_ms_mean'] = round(sum(sh[k] * tier[k]['ms'] for k in sh), 1)
    r['share_within_100ms_median'] = round(sum(sh[k] for k in sh if tier[k]['ms'] <= 100), 2)
    r['crawler_only_acc'] = tier['server']['acc']; r['crawler_only_e8'] = tier['server']['e8']
    rows.append(r)
with open(ROOT / 'data/e7/cascade.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps(tier, indent=0)); [print(r) for r in rows]
