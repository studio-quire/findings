"""OGLE's period against the found one, each telescope by itself. Every hypothesis (OGLE's period, its half, its double, the found one) gets the same freedom: a window of +-0.5 cycle over 1,900 days
about it, the two-dip model refitted along it (newp.refine), best kept. For Gaia alone also 20 meaningless windows nearby, to say what nothing looks like. chi2 on the scale where the
best of all is one a reading. Stars: every development star whose answer is 'yes' by Gaia and wrong by OGLE, the near miss, the factor-two disagreements, and 12 ordinary right ones."""
import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
from multiprocessing import Pool
def best(a, F, hw=.5 / 1900):
    s = max(.0303 * F ** (2 / 3), .004); step = 1.5 * s / a['span']; fs = F + np.arange(-int(hw / step) - 1, int(hw / step) + 2) * step; out = None
    for f in fs:
        r = N.refine(a, f)
        if out is None or r[0] < out[0]: out = r
    return out
def one(j):
    i, o, ff, g, z, tag = j; Z = N.pack(N.join(None, z)); G = N.pack(N.join(g, None)); G1 = N.pack(N.join(g[g[:, 3] == 0], None)); row = dict(source_id=i, tag=tag, ogle=o, found=1 / ff, nz=len(Z['t']), ng=len(G['t']), ng1=len(G1['t'])); rng = np.random.default_rng(i % 2 ** 31)
    for name, a in (('z', Z), ('g', G), ('g1', G1)):
        flat = float(np.sum(a['w'] * a['yc'] ** 2)); res = {h: best(a, F) for h, F in (('o', 1 / o), ('o2', .5 / o), ('oh', 2 / o), ('f', ff), ('f2', ff / 2), ('fh', ff * 2))}; sc = max(min(r[0] for r in res.values()) / max(len(a['t']) - 10, 10), 1.)
        row[name + '_flat'] = flat / sc; row[name + '_scale'] = sc
        for h, r in res.items(): row[f'{name}_{h}'] = r[0] / sc; row[f'{name}_{h}_P'] = 1 / r[1][0]; row[f'{name}_{h}_d'] = (round(r[2][0], 3), round(r[2][1], 3))
        if name != 'z':
            nul = [best(a, ff * (1 + rng.choice([-1, 1]) * rng.uniform(.03, .12)))[0] / sc for k in range(20)]; row[name + '_null_min'] = min(nul); row[name + '_null_med'] = float(np.median(nul))
    return row
if __name__ == '__main__':
    K = known(); L = gaia(); R = cands(); P = K2.prior(); T = pd.read_parquet(f'{OUT}/witness-tries.parquet'); O = T[T.tag == 'own'].set_index('source_id'); S = pd.read_parquet('step2/settle.parquet')
    wrong = O[(~O.rel.isin(['1/1', '1/2', '2/1'])) & (O.ratio > 1.0)].index.tolist(); two = S[S.rel.isin(['1/2', '2/1'])].source_id.tolist(); rng = np.random.default_rng(5); right = rng.choice(O[(O.rel == '1/1') & (O.ratio > 1.1)].index, 12, replace=False).tolist(); J = []
    for tag, ids in (('wrong', wrong), ('two', two), ('right', right)):
        for i in ids:
            ff = N.choose(R[i], P)['freq'] if tag != 'two' else 1 / float(S.set_index('source_id').P[i]); J.append((i, K.ogle_period[i], ff, L[i], ztf(i), tag))
    print(len(J), 'stars', flush=True)
    with Pool(4) as p: D = pd.DataFrame(p.map(one, J, chunksize=1))
    D['ogle_id'] = D.source_id.map(K.ogle_id); D.to_pickle(f'{OUT}/judge.pkl'); print('done')
