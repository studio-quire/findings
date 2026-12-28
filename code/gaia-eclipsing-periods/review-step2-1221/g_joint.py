"""Where ZTF alone falls short (margin under 20, or too few readings to search): the same search on both telescopes' readings together."""
import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
from multiprocessing import Pool
def one(j):
    i, g, z = j; a = N.join(g, z)
    if len(a) < 30: return i, None
    try: return i, N.solve(a)
    except Exception as e: return i, repr(e)
if __name__ == '__main__':
    K = known(); L = gaia(); R = cands(); P = K2.prior(); J = []; kind = {}
    for i in K.index:
        if i not in L or not os.path.exists(f'ztf/{i}.npz'): continue
        S = R.get(i); z = ztf(i)
        if isinstance(S, dict):
            c = N.choose(S, P)
            if c['margin'] < 20: J.append((i, L[i], z)); kind[i] = ('low', c['margin'], K2.rel(c['freq'], K.ogle_period[i]), c['n'])
        else: J.append((i, L[i], z if len(z) else None)); kind[i] = ('unsearched', np.nan, 'none', len(z))
    print(len(J), 'stars', flush=True)
    with Pool(4) as p: out = dict(p.map(one, J, chunksize=1))
    pickle.dump(out, open(f'{OUT}/joint.pkl', 'wb')); rows = []
    for i, S in out.items():
        if not isinstance(S, dict): continue
        c = N.choose(S, P); rows.append(dict(source_id=i, kind=kind[i][0], m_ztf=kind[i][1], rel_ztf=kind[i][2], n_ztf=kind[i][3], n=c['n'], margin=c['margin'], rel=K2.rel(c['freq'], K.ogle_period[i]), g=K.g_mag[i]))
    D = pd.DataFrame(rows); D.to_parquet(f'{OUT}/joint.parquet'); D['two'] = D.rel.isin(['1/1', '1/2', '2/1']); D['two_ztf'] = D.rel_ztf.isin(['1/1', '1/2', '2/1']); pd.set_option('display.width', 250)
    for k, d in D.groupby('kind'): print(k, len(d), 'stars; ZTF alone right up to two', d.two_ztf.sum(), '; together', d.two.sum(), '; together with margin>20:', (d.margin > 20).sum(), 'of which right', (d.two & (d.margin > 20)).sum(), '; margin>40:', (d.margin > 40).sum(), 'right', (d.two & (d.margin > 40)).sum())
    print(D[(D.margin > 20) & ~D.two].round(2).to_string())
