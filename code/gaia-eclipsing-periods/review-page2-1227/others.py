"""Who had the periods before: own parse of the VizieR answers (Fable 5.2 review). Run from runs/sky."""
import glob, numpy as np, pandas as pd
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint']) & (T.p_two > .9)].copy()
ra, dec = np.radians(A.ra), np.radians(A.dec); A['b'] = np.degrees(np.arcsin(np.sin(dec) * np.sin(np.radians(27.12825)) + np.cos(dec) * np.cos(np.radians(27.12825)) * np.cos(ra - np.radians(192.85948))))
found = dict(zip(A.source_id, A.period))
def rd(k):
    F = glob.glob(f'step2/others/solve-{k}-*.tsv'); D = pd.concat([pd.read_csv(f, sep='\t', dtype=str, keep_default_na=False) for f in F], ignore_index=True)
    D['source_id'] = D.source_id.astype('int64'); return D, len(F)
f = lambda s: pd.to_numeric(s.str.strip(), errors='coerce')
rows = []
D, n = rd('vsx'); print('vsx files', n, 'rows', len(D)); P = f(D.Period); src = np.where(D.Name.str.strip().str.startswith('Gaia DR3'), 'vsx: Gaia DR3', 'vsx: other'); rows.append(pd.DataFrame(dict(source_id=D.source_id, src=src, P=P, name=D.Name.str.strip())))
print('  vsx other-survey name prefixes:', pd.Series([x.split()[0] if x else '' for x in D.Name.str.strip()[src == 'vsx: other']]).value_counts().head(15).to_dict())
D, n = rd('atlas'); print('atlas files', n, 'rows', len(D)); P = f(D['fp-period']).fillna(f(D['fp-lngfitper'])).fillna(f(D['ls-Pday'])); rows.append(pd.DataFrame(dict(source_id=D.source_id, src=np.where(D.Class.str.strip() == 'dubious', 'atlas: dubious', 'atlas: class'), P=P)))
# ATLAS gives several periods: does "any of its periods" change the picture?
Pall = pd.DataFrame(dict(source_id=D.source_id, cls=D.Class.str.strip(), a=f(D['fp-period']), b=f(D['fp-lngfitper']), c=f(D['ls-Pday'])))
D, n = rd('ztf'); print('ztf files', n, 'rows', len(D)); rows.append(pd.DataFrame(dict(source_id=D.source_id, src='ztf', P=f(D.Per))))
D, n = rd('asassn'); print('asassn files', n, 'rows', len(D)); rows.append(pd.DataFrame(dict(source_id=D.source_id, src='asassn', P=f(D.Per))))
D, n = rd('gaiadr3'); print('gaiadr3 files', n, 'rows', len(D)); rows.append(pd.DataFrame(dict(source_id=D.source_id, src='gaiadr3', P=1 / f(D.Freq))))
print('expected files per list:', int(np.ceil(len(pd.read_parquet('step2/solve.parquet')) / 400)))
O = pd.concat(rows, ignore_index=True); O = O[O.P > 0]; O = O[O.source_id.isin(found)]; O['found'] = O.source_id.map(found); r = O.P / O.found
for tol in (.002, .01):
    O['two'] = (np.abs(r - 1) < tol) | (np.abs(r - 2) < 2 * tol) | (np.abs(r - .5) < .5 * tol)
    for head, ids in (('solve', set(A[A.found_in == 'solve'].source_id)), ('second test', set(A[A.found_in != 'solve'].source_id))):
        M = O[O.source_id.isin(ids)]; print(f'\n{head}: {len(ids)} stars, tolerance {tol}')
        for s, v in M.groupby('src'): q = v.groupby('source_id').two.any(); print(f'  {s:16s} {len(q):6d} up to two {int(q.sum()):5d} {q.mean():.3f}')
        q = M.groupby('source_id').two.any(); print('  any list', len(q), 'up to two', int(q.sum()), '| nobody up to two', len(ids) - int(q.sum()), f'{1 - q.sum() / len(ids):.3f}', '| in no list', len(ids) - len(q))
        if head == 'solve' and tol == .002:
            had = set(q.index[q]); N = A[(A.found_in == 'solve') & ~A.source_id.isin(had)]; print('  expected right among nobody-had:', (N.p_binary * N.p_two).sum(), (N.p_binary * N.p_right).sum(), '| of them witness', (N.answer == 'witness').sum(), 'joint cap', ((N.answer == 'joint') & (N.p_two >= .97 - 1e-9)).sum(), 'joint .9-.97', ((N.answer == 'joint') & (N.p_two < .97 - 1e-9)).sum())
            # simple ratios beyond two: how many list periods are 3/2, 2/3, 3, 1/3 etc of the found one
            J = M[M.src.isin(['asassn', 'ztf', 'vsx: other'])].merge(A[['source_id', 'g_mag', 'b', 'answer']], on='source_id'); g = J.groupby('source_id').agg(two=('two', 'any'), g=('g_mag', 'first'), b=('b', 'first'), ans=('answer', 'first'))
            print('  relative look: bright', (g.g < 16).sum(), g[g.g < 16].two.mean(), '| faint', (g.g >= 16).sum(), g[g.g >= 16].two.mean(), '| faint off plane', ((g.g >= 16) & (g.b.abs() >= 10)).sum(), g[(g.g >= 16) & (g.b.abs() >= 10)].two.mean(), '| witness', (g.ans == 'witness').sum(), g[g.ans == 'witness'].two.mean(), 'joint', (g.ans == 'joint').sum(), g[g.ans == 'joint'].two.mean())
            for lab, k in (('faint', g.g >= 16), ('bright', g.g < 16), ('G>=17.5', g.g >= 17.5), ('G>=18.5', g.g >= 18.5)):
                n_, x = int(k.sum()), int(g[k].two.sum()); p = x / n_; print(f'    {lab}: {x}/{n_} = {p:.3f} +/- {np.sqrt(p * (1 - p) / n_):.3f}')
            # the disagreements: what ratio is the survey's period to the found one?
            Jd = J[~J.source_id.isin(g.index[g.two])].copy(); rr = Jd.P / Jd.found; lab = np.full(len(Jd), 'other', object)
            for v, nm in ((1.5, '3/2'), (2 / 3, '2/3'), (3, '3'), (1 / 3, '1/3'), (4, '4'), (.25, '1/4')): lab[np.abs(rr / v - 1) < .005] = nm
            lab[(np.abs(rr - 1) < .02) & (lab == 'other')] = 'within 2% (not 0.2%)'; lab[((np.abs(rr / 2 - 1) < .02) | (np.abs(rr * 2 - 1) < .02)) & (lab == 'other')] = 'half/twice within 2%'
            dd = np.abs(1 / Jd.P - 1 / Jd.found); day = np.zeros(len(Jd), bool)
            for k_ in (1, 2, 3): day |= (np.abs(dd - k_ * 1.0027379) < .003) | (np.abs(dd - k_) < .003) | (np.abs(2 * dd - k_ * 1.0027) < .006)
            lab[day & (lab == 'other')] = 'a day alias apart'
            Jd['lab'] = lab; print('  the disagreeing judges (rows; a star may have two):', Jd.lab.value_counts().to_dict(), '| stars', Jd.source_id.nunique()); print('   by brightness, disagreeing stars rows:', Jd.groupby(Jd.g_mag >= 16).lab.value_counts().unstack(fill_value=0).to_string())
            print('   disagreeing rows by source:', Jd.src.value_counts().to_dict())
            Jd.to_csv('../../sky/review-page2-1227/look-disagree.csv', index=False)
            Pa = Pall[Pall.source_id.isin(ids) & (Pall.cls != 'dubious')].copy(); Pa['found'] = Pa.source_id.map(found)
            anyp = np.zeros(len(Pa), bool)
            for c in 'abc': rr = Pa[c] / Pa.found; anyp |= ((np.abs(rr - 1) < .002) | (np.abs(rr - 2) < .004) | (np.abs(rr - .5) < .001)).fillna(False).to_numpy()
            print('  ATLAS classed, any of its three periods up to two:', Pa.assign(k=anyp).groupby('source_id').k.any().agg(['size', 'sum', 'mean']).to_dict(), '| classes', Pa.cls.value_counts().head(12).to_dict())
dr3 = O[O.src == 'gaiadr3'].merge(T[['source_id', 'gaia_period', 'found_in']], on='source_id'); dr3 = dr3[dr3.found_in == 'solve']; rr = dr3.P / dr3.gaia_period; print("\nDR3's period = DR4's listed (0.2%):", (np.abs(rr - 1) < .002).groupby(dr3.source_id).any().agg(['size', 'mean']).to_dict(), '| up to two', ((np.abs(rr - 1) < .002) | (np.abs(rr - 2) < .004) | (np.abs(rr - .5) < .001)).groupby(dr3.source_id).any().mean())
