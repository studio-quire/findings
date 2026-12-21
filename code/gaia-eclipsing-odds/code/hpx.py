import numpy as np
def ang2pix_nest(ra, dec, order=12):
    """HEALPix nested pixel of positions in degrees; a Gaia source_id is this pixel at order 12 times 2**35 plus a counter."""
    n = 1 << order; z = np.sin(np.radians(dec)); za = np.abs(z); tt = (np.radians(ra) * 2 / np.pi) % 4
    t1, t2 = n * (0.5 + tt), n * z * 0.75
    jp, jm = np.floor(t1 - t2).astype(np.int64), np.floor(t1 + t2).astype(np.int64)
    fp, fm = jp >> order, jm >> order
    face = np.where(fp == fm, np.where(fp == 4, 4, fp + 4), np.where(fp < fm, fp, fm + 8)); face = np.where((fp == fm) & (fp != 4), (fp & 3) + 4, face)
    ix, iy = jm & (n - 1), n - (jp & (n - 1)) - 1
    k = np.minimum(tt.astype(np.int64), 3); tp = tt - k; s = n * np.sqrt(3 * (1 - za))
    a, b = np.minimum((tp * s).astype(np.int64), n - 1), np.minimum(((1 - tp) * s).astype(np.int64), n - 1)
    pole = za > 2 / 3
    face = np.where(pole, np.where(z >= 0, k, k + 8), face)
    ix = np.where(pole, np.where(z >= 0, n - b - 1, a), ix); iy = np.where(pole, np.where(z >= 0, n - a - 1, b), iy)
    def spread(v):
        v = v.astype(np.uint64); r = np.zeros_like(v)
        for i in range(order): r |= ((v >> np.uint64(i)) & np.uint64(1)) << np.uint64(2 * i)
        return r.astype(np.int64)
    return (face.astype(np.int64) << (2 * order)) + spread(ix) + (spread(iy) << 1)
