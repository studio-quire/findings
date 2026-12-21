"""Where OGLE-IV looked, chip by chip, from its own lists: a position is covered if it falls on one of the 32 chips of a field.

The camera (ogle.astrouw.edu.pl/main/OGLEIV/mosaic.html): chips of 2048 x 4102 pixels of 0.2585 arcsec, 9 columns in the two
middle rows and 7 in the outer ones, gaps of 100 pixels between columns, 64 across the middle and 374 between the other rows.
Field centres are published to about a second of time, so each field's real offset (and its chips' edges) is fitted to the
stars OGLE lists there, whose names say which chip they're on, and the chips' centres to the stack of all fields (the scale
comes out 0.5% larger than published). Coverage falls off over the last 20 arcsec or so at a chip's edge, so "well covered"
means INSIDE arcsec within it. `python footprint.py` (from runs/sky) fits, checks and writes ogle_fields/footprint.npz.
Rowen (Claude Opus 5.5), 2026-12-20."""
import os, re, sys
import numpy as np, pandas as pd
PIX = 0.2585; W, H = 2048 * PIX, 4102 * PIX; GX, GM, GO = 100 * PIX, 64 * PIX, 374 * PIX; INSIDE = 25.0

def layout():
    """Chip number -> (column offset, row offset) of its centre, arcsec, columns counted towards +x (east or west: the data say)."""
    ys = [-(GM / 2 + 1.5 * H + GO), -(GM / 2 + H / 2), GM / 2 + H / 2, GM / 2 + 1.5 * H + GO]; out = {}; n = 1
    for row, cols in enumerate((7, 9, 9, 7)):
        for c in range(cols): out[n] = ((c - (cols - 1) / 2) * (W + GX), ys[row]); n += 1
    return np.array([out[i] for i in range(1, 33)])
CHIPS = layout()

def tangent(ra, dec, ra0, dec0):
    """Gnomonic coordinates (arcsec; x towards east) of positions about a centre, all in degrees."""
    r, d, r0, d0 = (np.radians(x) for x in (ra, dec, ra0, dec0)); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(r - r0)
    k = np.degrees(1) * 3600 / c; return k * np.cos(d) * np.sin(r - r0), k * (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(r - r0)), c

LINE = re.compile(r'^(OGLE-\S+)\s+(\S+)?\s+(\d\d):(\d\d):(\d\d\.\d+)\s+([+-])(\d\d):(\d\d):(\d\d\.\d+)(.*)$')
def ident(path):
    """An OCVS ident.dat as a table: id, type, ra, dec (degrees), OGLE-IV name with its field and chip ('' if it has none)."""
    R = []
    for l in open(path, encoding='latin1'):
        m = LINE.match(l.rstrip()); i, t, h, mi, s, sg, d, am, sec, rest = m.groups(); iv = re.search(r'\b([A-Z]+\d{3,4})\.(\d\d)\.(\w+)', rest)
        R.append((i, t or '', 15 * (int(h) + int(mi) / 60 + float(s) / 3600), (-1 if sg == '-' else 1) * (int(d) + int(am) / 60 + float(sec) / 3600), *((iv.group(1), int(iv.group(2)), iv.group(0)) if iv else ('', 0, '')), rest.strip()))
    return pd.DataFrame(R, columns=['id', 'type', 'ra', 'dec', 'field', 'chip', 'ogle4', 'names'])

def fields():
    """The published field centres of every region."""
    R = []
    for r in ('BLG', 'GD', 'DG', 'LMC', 'SMC'):
        for l in open(f'ogle_fields/fields-OGLE-IV-{r}.txt'):
            p = l.split()
            if len(p) >= 12 and not l.startswith('#'): R.append((p[0], float(p[6]) * 15, float(p[7])))
    return pd.DataFrame(R, columns=['field', 'ra0', 'dec0']).drop_duplicates('field').set_index('field')

def fit(I, F, rounds=8):
    """Chip centres common to all fields and each field's offset from its published centre, from the stars' named chips."""
    C = CHIPS * [-1, 1]; c = F.loc[I.field]; x, y, _ = tangent(I.ra.values, I.dec.values, c.ra0.values, c.dec0.values); code, names = pd.factorize(I.field, sort=True); n = np.bincount(code)
    P = np.c_[x, y]; off = np.zeros((len(names), 2)); half = np.array([W / 2, H / 2]); ch = I.chip.values - 1; big = n[code] > 1500
    for _ in range(rounds):
        r = P - C[ch] - off[code]
        for k in (0, 1):      # a field's offset: the shift that leaves the least total overhang past the edges
            o = pd.Series(r[:, k]); g = o.groupby(code); lo, hi = g.quantile(.02).values, g.quantile(.98).values; off[:, k] += (lo + hi) / 2
        r = P - C[ch] - off[code]
        for j in range(32):
            m = big & (ch == j); C[j] += (np.quantile(r[m], .02, axis=0) + np.quantile(r[m], .98, axis=0)) / 2
        s = C.mean(0); C -= s; off += s
    return names, off, n, C

def cover(ra, dec, fp, every=False):
    """For positions (degrees): arcsec inside the nearest edge of the best chip that holds them (negative: in a gap or off every field) and that field's index."""
    from scipy.spatial import cKDTree
    v = lambda a, d: np.c_[np.cos(np.radians(d)) * np.cos(np.radians(a)), np.cos(np.radians(d)) * np.sin(np.radians(a)), np.sin(np.radians(d))]
    best = np.full(len(ra), -9999.0); who = np.full(len(ra), -1); count = np.zeros(len(ra), int); T = cKDTree(v(ra, dec)); C = fp['chips']
    for i, (r0, d0) in enumerate(zip(fp['ra0'], fp['dec0'])):
        m = np.array(T.query_ball_point(v(np.array([r0]), np.array([d0]))[0], np.radians(0.98)), dtype=int)
        if not len(m): continue
        x, y, _ = tangent(ra[m], dec[m], r0, d0); dx = W / 2 - np.abs((x - fp['off'][i, 0])[:, None] - C[None, :, 0]); dy = H / 2 - np.abs((y - fp['off'][i, 1])[:, None] - C[None, :, 1])
        e = np.minimum(dx, dy).max(1); count[m] += e > INSIDE; b = e > best[m]; best[m[b]] = e[b]; who[m[b]] = i
    return (best, who, count) if every else (best, who)

def deep_fields(I):
    """OGLE's standard bulge fields (100 s exposures; the shallow survey's have 25 s), told by their photometric errors, which fall in two
    clear groups. Start: fields with over 100 stars of the 2016 edition, which was meant to cover just the standard ones; then each bulge
    field goes to the nearer of the two curves of error against magnitude, until none moves. (Until 12-21 the start was the answer:
    15 shallow fields the 2016 edition had touched counted as deep, their S twice too large. Found through Fable's review.)"""
    n = I[I.id.str.contains('BLG')]; k = n.id.str.extract(r'(ECL|ELL)-(\d+)$'); old = k[1].astype(int) <= k[0].map({'ECL': 425193, 'ELL': 25405}); c = n[old].groupby('field').size(); start = set(c.index[(c > 100) & (c.index != '')])
    E = pd.read_csv('ogle_fields/epochs.csv'); E = E[(E.n > 0) & ~E.field.str.startswith(('LMC', 'SMC', 'MBR'))]; f = pd.Series(E.field.unique()); deep = f.isin(start).set_axis(f); b = np.arange(11, 21.6, .5); u = E[E.imag.between(15, 19.5)]
    for _ in range(20):
        C = {}
        for k in (True, False): g = E[E.field.map(deep) == k]; g = g.groupby(pd.cut(g.imag, b, labels=b[:-1] + .25), observed=True).err; m = g.median()[g.size() >= 5]; C[k] = (m.index.to_numpy(float), np.log(m.to_numpy(float)))
        d = pd.DataFrame({k: np.log(u.err) - np.interp(u.imag, *C[k]) for k in C}).groupby(u.field).median(); new = (d[True].abs() < d[False].abs()) & d.index.str.startswith('BLG'); same = (new == deep.reindex(new.index)).all(); deep.loc[new.index] = new
        if same: break
    return set(deep.index[deep])

if __name__ == '__main__':
    I = pd.concat([ident(f) for f in ('ogle26/blg-ident.dat', 'ogle26/gd-ident.dat', 'ogle_other/lmc-ecl-ident.dat', 'ogle_other/smc-ecl-ident.dat')], ignore_index=True); I.to_parquet('ogle_fields/listed.parquet'); F = fields(); J = I[I.field.isin(F.index)]
    names, off, n, C = fit(J, F); f = F.loc[names]; np.savez('ogle_fields/footprint.npz', names=np.array(names, str), ra0=f.ra0.values, dec0=f.dec0.values, off=off, n=n, chips=C); fp = np.load('ogle_fields/footprint.npz')
    i = pd.Series(np.arange(len(names)), names)[J.field].values; x, y, _ = tangent(J.ra.values, J.dec.values, fp['ra0'][i], fp['dec0'][i]); r = np.c_[x, y] - off[i] - C[J.chip.values - 1]; e = np.minimum(W / 2 - np.abs(r[:, 0]), H / 2 - np.abs(r[:, 1]))
    print(len(names), 'fields; chip centres against the nominal, arcsec:', (C - CHIPS * [-1, 1]).round(0).astype(int).tolist())
    for lo, hi in ((17, 100), (100, 300), (300, 1000), (1000, 1e9)): m = (n[i] >= lo) & (n[i] < hi); print(f'fields of {lo:g} to {hi:g} stars: {m.sum()} stars, on their chip {100 * (e[m] > 0).mean():.1f}%, within 10 arcsec {100 * (e[m] > -10).mean():.1f}%, within 25 {100 * (e[m] > -25).mean():.1f}%')
    # surface density against distance inside the edge: the chip's area at each distance is known
    q = np.arange(-30, 62, 4.0); h = np.histogram(e, q)[0]; a = (W - 2 * q[:-1] - 4) * (H - 2 * q[:-1] - 4); ring = 2 * 4 * ((W - 2 * (q[:-1] + 2)) + (H - 2 * (q[:-1] + 2))); deep = (e > 60).sum() / ((W - 120) * (H - 120))
    print('density by distance inside the edge, relative to the interior:', dict(zip(q[:-1].astype(int).tolist(), (h / ring / deep).round(2).tolist())))
