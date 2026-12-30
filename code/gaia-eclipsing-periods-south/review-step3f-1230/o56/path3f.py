"""Shared pieces for the o56 review of design-step3f: the proposed flux reader, the depth conversion, and step 2's star()
with its stages kept, so variants can be run on the same light. Claude Opus 5.6, 2026-12-30."""
import os, sys
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ.setdefault(k, '1')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'sky'))
import numpy as np, pandas as pd
import step3_run as S3                     # chdir to runs/sky, lifts the 20-day limit
import newp as N
from step2_known import prior, rel
from asassn_read import visits, header
K = 1.0857; LNP = N.lnprior

def todmag(d, e, cap=.95):
    x = np.minimum(d / K, cap); return -2.5 * np.log10(1 - x), e / (1 - x)

def reader(v, mode, maxerr=.4):
    """visits (t f e camera band) -> newp's array. mode 'flux': the design's; '3a': the tested reader; 'nocut': flux, every visit
    (errors over 0.39 can't pass newp.group, so they are handled by raising group's own limit: see GROUP_CUT)."""
    parts = []; n = 0
    if mode == '3a': v = v[v.f / v.e >= 2.]
    for _, g in v.groupby(['camera', 'band'], sort=True):
        m = np.median(g.f)
        if m <= 0: continue
        y, e = (-2.5 * np.log10(g.f / m), K * g.e / g.f) if mode == '3a' else (-K * (g.f / m - 1), K * g.e / m)
        if (e < maxerr).sum() < 20: continue
        parts.append(np.c_[g.t, y, e, np.full(len(g), n), np.zeros(len(g))]); n += 1
    return np.concatenate(parts) if parts else None

def convert(S):
    C = S['cand']
    for k in (6, 7): C[:, k], C[:, k + 5] = todmag(np.maximum(C[:, k], 0), C[:, k + 5])
    return S

def star(z, g, R, conv=False, joint=True):
    """step2_run.star, stage by stage."""
    o = dict(nz=0 if z is None else len(z), route='none'); c = w = None
    if z is not None and len(z) >= 60:
        a = N.join(None, z)
        if len(a) >= 40:
            S = N.solve(a); S = convert(S) if conv else S; c = N.choose(S, R)
            o.update(p1=1 / c['freq'], m1=c['margin'], n1=c['n'], chi1=c['chi'], d1a=c['d1'], d2a=c['d2'], e1a=c['e1'], e2a=c['e2'])
    if c is not None and g is not None: w = N.witness(c, g); o.update(word=w['word'], ratio=w['ratio'], see=w['see'], corr=w['corr'])
    if w is not None and w['word'] == 'yes': s, _ = N.settle(c, g, z, R); o['route'] = 'witness'
    elif joint and g is not None:
        a = N.join(g, z)
        if len(a) < 40: return o
        s = N.choose(N.solve(a), R); o['route'] = 'joint'
    else: return o
    o.update(period=1 / s['freq'], share=s['share'], margin=s['margin'], depth1=s['d1'], depth2=s['d2'], sigma1=s['s1'], sigma2=s['s2']); return o
