#!/usr/bin/env python3
"""Put the WildChat request texts back into the stripped prep files and the broad dose's pool, from the public set
they came from:

  python rebuild_requests.py PARQUET RUNS_LM

PARQUET: maius/wildchat-english-2500chars (Hugging Face), commit 7aebef1980b80b67d02e9858374e5453e3ae5086, file
data/train-00000-of-00001.parquet (68,363,396 bytes, SHA-256 48648bced09e3675063fe622f2d8d87148aa0aca8e1f2ad9c20b26c568c76946),
the file prep_lm.py reads as runs/lm/src/wildchat/data/train-00000-of-00001.parquet. RUNS_LM: a folder holding the
stripped prep-*.json (and pairs/prep-*.json) and pool-prompts.json, as unpack.py writes them. Each row with a
`turn_identifier` gets back `prompt`: the first user turn of the conversation at `wildchat_row`, stripped of
surrounding white space, as prep_lm.py and pool_lm.py took it; the turn's identifier and length are checked against
the row. Needs pandas (with pyarrow).

The rows still lack the personas' answers (rA, rB: token ids; textA, textB), which are left out of this folder with
the requests they answer. prep_lm.py makes them, by greedy generation from each persona model; run as
`prep_lm.py --a A --b B --sample 3000` it also draws and labels the same requests (seed 0), which the rows here let
one confirm: the same 523 requests with the same kinds. The pool's 800 WildChat requests come back the same way, in
their order (kd.py --pool and akd.py take the pool's rows in that order); its 100 self-report prompts (kind S, from
self_reports_pool.txt) are in the file as written. The pool's answers (pool-answers-<persona>.json) are left out too:
`pool_lm.py answers --persona P` makes them."""
import glob, json, os, sys

import pandas as pd


def main():
    parquet, runs = sys.argv[1], sys.argv[2]
    df = pd.read_parquet(parquet, columns=['conversation', '__index_level_0__'])
    at = {int(i): conv for i, conv in zip(df['__index_level_0__'], df['conversation'])}
    files = sorted(glob.glob(os.path.join(runs, 'prep-*.json')) + glob.glob(os.path.join(runs, 'pairs', 'prep-*.json')))
    files += glob.glob(os.path.join(runs, 'pool-prompts.json'))
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        for r in d['rows']:
            if 'turn_identifier' not in r:
                continue
            u = next(t for t in at[r['wildchat_row']] if t['role'] == 'user')
            assert int(u['turn_identifier']) == r['turn_identifier'] and len(u['content']) == r['chars'], (f, r)
            r['prompt'] = u['content'].strip()
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'{f}: {sum("turn_identifier" in r for r in d["rows"])} requests put back')


if __name__ == '__main__':
    main()
