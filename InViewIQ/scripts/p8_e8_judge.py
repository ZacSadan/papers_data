"""E8: Claude as the server-side reference ("what the reader sees") vs. server and client full-page classification.

Design (pre-registered in README section 17 before any judge call):
  reference  = judge(V0 visible text of a viewport)          -- "what the reader sees"
  server     = judge(full page text)                          -- today's crawler-side practice
  client     = S1..S5 on V0 / on the full page                -- evaluated in P6
The same judge model labels viewport and full page, so any difference comes from the input only.
Judge validation: judge(V0) vs construction labels on D3-test viewports; judge(page) vs gold labels on D1-test.

Usage: python p8_e8_judge.py pilot            (about 300 calls; prints token use and agreement)
Judge model: env E8_JUDGE_MODEL (default claude-haiku-5-5, thinking disabled). Opus is NOT used without approval.
Credentials: anthropic.Anthropic() resolves ANTHROPIC_API_KEY or an `ant auth login` profile.
Outputs: data/e8/<run>_calls.jsonl, data/e8/<run>_summary.json
"""
import json, os, sys, time, random, threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import anthropic

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from iab_map import RULES
from p4_s12_train import page_input

OUT = ROOT / 'data' / 'e8'; OUT.mkdir(parents=True, exist_ok=True)
MODEL = os.environ.get('E8_JUDGE_MODEL', 'claude-haiku-5-5')
assert 'opus' not in MODEL, 'Opus runs need explicit approval from the author'
CATS = list(RULES) + ['Other']
MAX_WORDS_PAGE, MAX_WORDS_VIEW = 2500, 800
SYSTEM = ("You are an expert content analyst for contextual advertising. You read text that a person sees on a web "
          "page and decide which IAB Content Taxonomy Tier-1 category best describes its main topic. Ignore navigation, "
          "advertising, cookie notices and other boilerplate when deciding. If no listed category fits or the text has "
          "no clear topic, answer Other. Categories: " + '; '.join(CATS) + '.')
SCHEMA = {'type': 'object', 'properties': {'category': {'type': 'string', 'enum': CATS}}, 'required': ['category'],
          'additionalProperties': False}
client = anthropic.Anthropic()


def cut(t, n):
    w = (t or '').split()
    return ' '.join(w[:n])


def judge(item):
    kind = 'the text currently visible on the screen' if item['unit'] == 'view' else 'the text of a whole web page'
    msg = f"Here is {kind}:\n<text>\n{item['text']}\n</text>\nWhich category best describes its main topic?"
    t0 = time.time()
    try:
        r = client.messages.create(model=MODEL, max_tokens=200, system=SYSTEM,
                                   messages=[{'role': 'user', 'content': msg}],
                                   thinking={'type': 'disabled'},
                                   extra_body={'output_config': {'format': {'type': 'json_schema', 'schema': SCHEMA}}})
        txt = ''.join(b.text for b in r.content if b.type == 'text')
        cat = json.loads(txt)['category'] if r.stop_reason != 'refusal' else None
        return {**{k: v for k, v in item.items() if k != 'text'}, 'judge': cat, 'stop': r.stop_reason,
                'in_tok': r.usage.input_tokens, 'out_tok': r.usage.output_tokens, 'ms': int((time.time() - t0) * 1000)}
    except Exception as e:
        return {**{k: v for k, v in item.items() if k != 'text'}, 'judge': None, 'error': str(e)[:300]}


def pilot_items():
    R = random.Random(8)
    d3 = pd.read_parquet(ROOT / 'data' / 'p3' / 'd3r_viewports.parquet')
    d3 = d3[d3.llm_subset].sample(120, random_state=8)
    items = [{'set': 'd3', 'unit': 'view', 'id': r.id, 'vw': int(r.vw), 'k': int(r.k), 'ref': r.label,
              'text': cut(r.texts['v0_all'], MAX_WORDS_VIEW)} for r in d3.itertuples()]
    for tag, n in (('d4r', 40), ('d4xr', 40)):
        v = pd.read_parquet(ROOT / 'data' / 'p3' / f'{tag}_viewports.parquet')
        v = v[v.texts.map(lambda t: len(t['v0_all'].split()) >= 30)].sample(n, random_state=8)
        pages = pd.read_json(ROOT / 'data' / 'p3' / f'{tag}_pages.jsonl', lines=True).set_index(['id', 'vw'])
        for r in v.itertuples():
            items.append({'set': tag, 'unit': 'view', 'id': r.id, 'vw': int(r.vw), 'k': int(r.k), 'ref': r.label,
                          'text': cut(r.texts['v0_all'], MAX_WORDS_VIEW)})
        for (pid, vw) in sorted(set(zip(v.id, v.vw))):
            items.append({'set': tag, 'unit': 'page', 'id': pid, 'vw': int(vw), 'k': -1, 'ref': None,
                          'text': cut(pages.loc[(pid, vw)].full['all'], MAX_WORDS_PAGE)})
    d1 = pd.read_parquet(ROOT / 'data' / 'p1' / 'd1.parquet')
    d1 = d1[d1.split == 'test'].sample(40, random_state=8)
    items += [{'set': 'd1', 'unit': 'page', 'id': r.url, 'vw': 0, 'k': -1, 'ref': r.label,
               'text': cut(page_input(r.title, r.text), MAX_WORDS_PAGE)} for r in d1.itertuples()]
    return items


def main():
    run = sys.argv[1]
    items = pilot_items() if run == 'pilot' else sys.exit('only the pilot is implemented; the full run needs approval')
    print(len(items), 'calls with', MODEL, flush=True)
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(judge, items))
    with open(OUT / f'{run}_calls.jsonl', 'w', encoding='utf-8') as f:
        for r in res: f.write(json.dumps(r) + '\n')
    df = pd.DataFrame(res)
    ok = df[df.judge.notna()]
    s = {'model': MODEL, 'calls': len(df), 'errors': int(df.judge.isna().sum()),
         'in_tok_mean': round(ok.in_tok.mean(), 1), 'out_tok_mean': round(ok.out_tok.mean(), 1), 'ms_median': int(ok.ms.median())}
    lab = ok[ok.ref.notna() & (ok.ref != 'UNK')]
    s['judge_vs_d3_construction_acc'] = round(float((lab[lab.set == 'd3'].judge == lab[lab.set == 'd3'].ref).mean()), 3)
    s['judge_vs_d1_gold_acc'] = round(float((lab[lab.set == 'd1'].judge == lab[lab.set == 'd1'].ref).mean()), 3)
    s['judge_vs_d4_teaser_gold_acc'] = round(float((lab[lab.set.isin(['d4r', 'd4xr'])].judge == lab[lab.set.isin(['d4r', 'd4xr'])].ref).mean()), 3) if len(lab[lab.set.isin(['d4r', 'd4xr'])]) else None
    pg = ok[ok.unit == 'page'].set_index(['id', 'vw']).judge
    vv = ok[(ok.unit == 'view') & ok.set.isin(['d4r', 'd4xr'])].copy()
    vv['page_judge'] = [pg.get((i, w)) for i, w in zip(vv.id, vv.vw)]
    vv = vv[vv.page_judge.notna()]
    s['real_pages_view_ne_page_rate'] = round(float((vv.judge != vv.page_judge).mean()), 3)
    s['real_pages_view_ne_page_n'] = int(len(vv))
    s['est_cost_usd_this_run'] = round(ok.in_tok.sum() / 1e6 * 0.10 + ok.out_tok.sum() / 1e6 * 0.50, 4) if 'haiku' in MODEL else None
    json.dump(s, open(OUT / f'{run}_summary.json', 'w'), indent=1)
    print(json.dumps(s, indent=1))


if __name__ == '__main__':
    main()
