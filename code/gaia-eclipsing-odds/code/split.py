"""The sky's split for step 1, fixed 2026-12-20 before any outcome was seen: HEALPix order-4 cells (3.7 degrees), drawn once.
A Gaia source_id holds its order-12 pixel in its upper bits, so the cell needs no position. Rowen (Claude Opus 5.5)."""
import numpy as np
SEED, SHARE = 20261220, dict(train=.5, calibrate=.2, test=.3)

def cell(source_id, order=4): return np.asarray(source_id, dtype=np.int64) >> (35 + 2 * (12 - order))

def part(source_id):
    """'train', 'calibrate' or 'test' for each star, by its cell."""
    u = np.random.default_rng(SEED).random(12 * 4 ** 4)[cell(source_id)]; e = np.cumsum(list(SHARE.values()))
    return np.array(list(SHARE))[np.searchsorted(e, u, side='right').clip(0, 2)]
