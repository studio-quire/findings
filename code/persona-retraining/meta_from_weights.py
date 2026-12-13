#!/usr/bin/env python3
"""Read what a weight file holds besides its weights into data/inplace/, as the files there were made:

  python meta_from_weights.py RUNS_LM NAME [NAME ...]      (needs torch; runs on the CPU)

NAME: a file in RUNS_LM without its .pt. inplace-*: everything but the factors (the curve, steps, settings, how far
the factors moved). kd-broad-*: the teacher's settings, held-out groups and floor, and its rows' count (not the
requests, the answers or the twin's distributions). akd-* and xkd-*: the settings, the held-out rows and the rows'
count. Each goes to data/inplace/NAME.json.gz beside this script; an existing file is not overwritten."""
import gzip, json, os, sys

import torch

HERE = os.path.dirname(os.path.abspath(__file__))


def plain(v):
    """Plain data only: a tensor left in would be a weight."""
    if torch.is_tensor(v):
        raise TypeError('a tensor')
    if isinstance(v, dict):
        return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    assert v is None or isinstance(v, (str, int, float, bool)), type(v)
    return v


def meta(name, d):
    if name.startswith('inplace-'):
        return {k: plain(v) for k, v in d.items() if k != 'factors'}
    if name.startswith('kd-broad-'):
        keep = {k: plain(d[k]) for k in ('a', 'b', 'k', 'prep', 'readout', 'held_groups', 'held_floor', 'pool_file')}
        return dict(keep, pool_rows=len(d['pool']), ct_rows=sorted(int(i) for i in d['rows']))
    if name.startswith(('akd-', 'xkd-')):
        keep = {k: plain(d[k]) for k in ('a', 'b', 'k', 'prep', 'answers', 'text_persona', 'held_floor') if k in d}
        return dict(keep, held=[int(i) for i in d['held']], rows=len(d['rows']))
    sys.exit(f'{name}: not a kind this script reads')


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    runs = sys.argv[1]
    for name in sys.argv[2:]:
        out = os.path.join(HERE, 'data', 'inplace', name + '.json.gz')
        if os.path.exists(out):
            print(f'{out} is there already')
            continue
        d = torch.load(os.path.join(runs, name + '.pt'), map_location='cpu', mmap=True, weights_only=False)
        with gzip.open(out, 'wt', encoding='utf-8') as f:
            json.dump(meta(name, d), f, ensure_ascii=False)
        print(f'wrote {out}')


if __name__ == '__main__':
    main()
