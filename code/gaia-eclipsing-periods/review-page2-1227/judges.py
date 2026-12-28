"""Which surveys judge the faint stars in the relative look; the figure's eight stars. Run from runs/sky (Fable 5.2 review)."""
import glob, numpy as np, pandas as pd
T = pd.read_parquet('step2/table.parquet'); A = T[T.answer.isin(['witness', 'joint']) & (T.p_two > .9)]; S = A[A.found_in == 'solve']; found = dict(zip(S.source_id, S.period)); g = dict(zip(S.source_id, S.g_mag))
def rd(k): D = pd.concat([pd.read_csv(f, sep='\t', dtype=str, keep_default_na=False) for f in glob.glob(f'step2/others/solve-{k}-*.tsv')], ignore_index=True); D['source_id'] = D.source_id.astype('int64'); return D
f = lambda s: pd.to_numeric(s.str.strip(), errors='coerce'); R = []
D = rd('vsx'); D = D[~D.Name.str.strip().str.startswith('Gaia DR3')]; R.append(pd.DataFrame(dict(source_id=D.source_id, P=f(D.Period), fam=np.where(D.Name.str.strip().str.startswith('ZTF'), 'ZTF data', np.where(D.Name.str.strip().str.startswith('ASASSN'), 'ASAS-SN', 'other')))))
D = rd('ztf'); R.append(pd.DataFrame(dict(source_id=D.source_id, P=f(D.Per), fam='ZTF data'))); D = rd('asassn'); R.append(pd.DataFrame(dict(source_id=D.source_id, P=f(D.Per), fam='ASAS-SN')))
O = pd.concat(R); O = O[(O.P > 0) & O.source_id.isin(found)]; r = O.P / O.source_id.map(found); O['two'] = (np.abs(r - 1) < .002) | (np.abs(r - 2) < .004) | (np.abs(r - .5) < .001); O['faint'] = O.source_id.map(g) >= 16
q = O.groupby('source_id').agg(two=('two', 'any'), faint=('faint', 'first'), fams=('fam', lambda s: '+'.join(sorted(set(s)))))
print(q.groupby(['faint', 'fams']).two.agg(['size', 'sum', 'mean']).round(3).to_string())
onlyz = q.fams == 'ZTF data'; print('faint judged only from ZTF data:', (q.faint & onlyz).sum(), 'of', q.faint.sum(), '| faint with a judge not from ZTF data:', (q.faint & ~onlyz).sum(), 'agree', q[q.faint & ~onlyz].two.mean())
# independent judges only
I = O[O.fam != 'ZTF data'].groupby('source_id').agg(two=('two', 'any'), faint=('faint', 'first')); print('judges not built on ZTF data: bright', (~I.faint).sum(), I[~I.faint].two.mean(), '| faint', I.faint.sum(), I[I.faint].two.mean())
rng = np.random.default_rng(2251); print('\nfigure: stars at G, gaia_period, found from the caption'); 
for gp, fp in ((4.1307, 2.7537), (4.4962, 4.7355), (.6876, 5.8386), (5.1634, 6.1266), (3.3680, 6.7358), (.2640, 7.1531), (94.0740, 23.5257), (259.4216, 27.6924)):
    v = T[(np.abs(T.gaia_period - gp) < 6e-5) & (np.abs(T.period - fp) < 6e-5)]; print(v[['source_id', 'dec', 'g_mag', 'gaia_period', 'period', 'p_two', 'answer', 'found_in', 'n_ztf', 'n_gaia', 'gaia_says', 'gap_ztf', 'gap_both', 'ephemeris']].to_string(index=False, header=False))
