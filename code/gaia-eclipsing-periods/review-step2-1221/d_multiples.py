"""The eight 'yes' (or nearly) answers that OGLE contradicts: is the found period a multiple of a shorter one that fits ZTF as well? And does Gaia bear out OGLE's own period, given the same
treatment as the found one (best two-dip fit to ZTF in a window about OGLE's period, its half, its double; carried back; newp.witness), in all bands and in G alone?"""
import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
from multiprocessing import Pool
from c_judge import best
def cd(r, a): q, z = r[1], r[2]; return dict(freq=q[0], c1=q[1], s1=q[2], c2=q[3], s2=q[4], d1=z[0], d2=z[1], w1=z[2], w2=z[3], start=a['start'])
def one(j):
    i, o, ff, g, z = j; Z = N.pack(N.join(None, z)); flat = float(np.sum(Z['w'] * Z['yc'] ** 2)); out = dict(source_id=i, ogle=o, found=1 / ff); res = {}
    for k in (1, 2, 3, 4, 5, 6, 7, 8, 9): res[f'F/{k}'] = best(Z, ff * k, .25 / 1900)
    for k in (2, 3): res[f'F*{k}'] = best(Z, ff / k, .25 / 1900)
    for lab, m in (('O', 1), ('O*2', .5), ('O/2', 2), ('O*3', 1 / 3)): res[lab] = best(Z, m / o)
    sc = max(min(r[0] for r in res.values()) / (len(Z['t']) - 10), 1.); G1 = g[g[:, 3] == 0]
    for lab, r in res.items():
        out['gain ' + lab] = round((flat - r[0]) / sc)
        if lab in ('F/1', 'O', 'O*2', 'O/2', 'F/2', 'F/3'):
            w = N.witness(cd(r, Z), g, inject=1); w1 = N.witness(cd(r, Z), G1, inject=1); out['wit ' + lab] = (round(w['ratio'], 2), round(w['corr'], 2)); out['witG ' + lab] = (round(w1['ratio'], 2), round(w1['corr'], 2))
    return out
if __name__ == '__main__':
    K = known(); L = gaia(); R = cands(); P = K2.prior(); T = pd.read_parquet(f'{OUT}/witness-tries.parquet'); O = T[T.tag == 'own'].set_index('source_id'); wrong = O[(~O.rel.isin(['1/1', '1/2', '2/1'])) & (O.ratio > 1.0)].index.tolist()
    J = [(i, K.ogle_period[i], N.choose(R[i], P)['freq'], L[i], ztf(i)) for i in wrong]
    with Pool(4) as p: D = pd.DataFrame(p.map(one, J, chunksize=1))
    D['ogle_id'] = D.source_id.map(K.ogle_id); D.to_pickle(f'{OUT}/multiples.pkl'); pd.set_option('display.width', 300); pd.set_option('display.max_columns', 60); print(D.set_index('ogle_id').drop(columns='source_id').T.to_string())
