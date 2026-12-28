"""Is SNAD's `mjd` ZTF's `hmjd` renamed? Three stars of step2/known.parquet whose ztf/ID.npz came from the release's own tiles (written before SNAD's job began, 12-21 09:01;
ztf_tiles.py reads `hmjd`), asked again from SNAD by curl (checks-1227/fetch.sh), matched by filter and error to 1e-4 mag, and the times compared in seconds.
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-27."""
import json, os, sys
sys.path.insert(0, os.path.abspath('../../sky'))
import numpy as np
import snad
for line in open('checks-1227/known3.stars'):
    sid = line.split()[0]; a = snad.curve(json.load(open(f'checks-1227/snad-{sid}.json'))); b = np.load(f'ztf/{sid}.npz')['a']
    def idx(x):
        d = {}
        for t, m, e, o, f in x: d.setdefault((int(f), round(float(e), 4)), []).append(t)
        return d
    A, B = idx(a), idx(b); d = []
    for k in set(A) & set(B):
        if len(A[k]) == 1 and len(B[k]) == 1: d.append((A[k][0] - B[k][0]) * 86400)      # an error value shared by one reading each side
    d = np.array(d); near = np.abs(d) < 60
    print(sid, f'readings SNAD {len(a)}, tiles {len(b)}; matched one-to-one by filter and error: {len(d)}, of which within a minute: {near.sum()};',
          f'SNAD - tiles in seconds over those: median {np.median(d[near]):.4f}, max |d| {np.abs(d[near]).max():.4f}')
print('nearest reading in time, same filter:')
for line in open('checks-1227/known3.stars'):
    sid = line.split()[0]; a = snad.curve(json.load(open(f'checks-1227/snad-{sid}.json'))); b = np.load(f'ztf/{sid}.npz')['a']; out = []
    for f in np.unique(a[:, 4]):
        ta, tb = np.sort(a[a[:, 4] == f, 0]), np.sort(b[b[:, 4] == f, 0]); j = np.clip(np.searchsorted(tb, ta), 1, len(tb) - 1); near = np.where(np.abs(ta - tb[j - 1]) < np.abs(ta - tb[j]), tb[j - 1], tb[j]); out.append((ta - near) * 86400)
    d = np.concatenate(out); print(sid, f'{len(d)} SNAD readings: the same time to the microsecond {np.sum(np.abs(d) < 1e-6 * 86400 / 86400)}; within 1 s {np.sum(np.abs(d) < 1)}; the nearest tile reading 1 to 600 s away {np.sum((np.abs(d) >= 1) & (np.abs(d) < 600))}; further {np.sum(np.abs(d) >= 600)}')
