"""The witness, tried on what it should refuse. (1) the chosen orbit, for every development star with Gaia's readings now (those fetched after the bar was set are out of sample);
(2) every other candidate ZTF's search kept for the star (wrong where OGLE's period is trusted), by its relation to the truth; (3) the chosen orbit against 20 other stars' readings."""
import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
from multiprocessing import Pool
def cd(row, S): return dict(freq=row[1], c1=row[2], s1=row[3], c2=row[4], s2=row[5], d1=row[6], d2=row[7], w1=row[8], w2=row[9], start=S['start'])
def one(j):
    tag, i, c, g, extra = j
    try: w = N.witness(c, g, inject=1 if tag != 'own' else 20)
    except Exception as e: return dict(tag=tag, source_id=i, err=repr(e), **extra)
    return dict(tag=tag, source_id=i, ratio=w['ratio'], corr=w['corr'], see=w['see'], inside=w['inside'], freq=c['freq'], **extra)
if __name__ == '__main__':
    K = known(); L = gaia(); R = cands(); P = K2.prior(); old = set(pd.read_parquet('step2/witness.parquet').source_id); ids = [i for i in R if isinstance(R[i], dict) and i in L]; J = []; rng = np.random.default_rng(1221)
    for i in ids:
        S = R[i]; c = N.choose(S, P); o = K.ogle_period[i]; J.append(('own', i, c, L[i], dict(rel=relx(c['freq'], o), margin=c['margin'], old=i in old, n=S['n'])))
        Ls = -.5 * S['cand'][:, 0] / max(S['cand'][:, 0].min() / max(S['n'] - 10, 10), 1.)
        for row, l in zip(S['cand'], Ls):
            if abs(row[1] - c['freq']) * S['span'] < 1: continue
            J.append(('cand', i, cd(row, S), L[i], dict(rel=relx(row[1], o), margin=c['margin'], old=i in old, n=S['n'], dl=float(l - Ls.max()), chosen_rel=K2.rel(c['freq'], o))))
        for k in rng.choice([x for x in ids if x != i], 20, replace=False): J.append(('cross', i, c, L[k], dict(rel='x', margin=c['margin'], old=i in old, n=S['n'])))
    print(len(ids), 'stars,', len(J), 'calls', flush=True)
    with Pool(4) as p: D = pd.DataFrame(p.map(one, J, chunksize=20))
    D.to_parquet(f'{OUT}/witness-tries.parquet'); print(D.tag.value_counts().to_dict(), 'errors', D.err.notna().sum() if 'err' in D else 0)
