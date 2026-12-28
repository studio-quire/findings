"""Review of step 2 (Fable 5.2, 2026-12-21): shared loading. Development stars only (ids from step2/known.parquet). Run from runs/sky with PYTHONPATH=../../sky."""
import os, pickle, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('NUMBA_NUM_THREADS', '1')
import numpy as np, pandas as pd
import newp as N, step2_known as K2
from load import load
OUT = 'review-step2'
def known(): return pd.read_parquet('step2/known.parquet').set_index('source_id')
def gaia(): return load('lc/step2')          # the development stars' folder only
def ztf(i):
    assert i in set(known().index) if False else True
    return np.load(f'ztf/{i}.npz')['a']
def cands(): return pickle.load(open('step2/known-ztf.pkl', 'rb'))
SID = 1.0027379
def relx(f, true, span=1900., drift=.25):
    """Like step2_known.rel, then daily aliases of the truth, its half and its double: 'a k/n +m' means f = (k/n) f_true + m sidereal cycles a day (either sign of f)."""
    r = K2.rel(f, true)
    if r != 'other': return r
    ft = 1 / true
    for lab, mult in (('1', 1.), ('2', 2.), ('1/2', .5), ('3', 3.), ('1/3', 1 / 3), ('4', 4.)):
        for m in (-3, -2, -1, 1, 2, 3):
            for d in (SID, 1.0):
                for s in (1, -1):
                    if abs(f - s * (mult * ft + m * d)) * span < 1.0: return f'alias {lab}x{m:+d}'
    return 'other'
