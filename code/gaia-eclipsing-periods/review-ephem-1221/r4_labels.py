"""Review (Fable 5.2): the deeper-eclipse label and runaway depths in ephem-known. Run from runs/sky."""
import sys; sys.path.insert(0, '../../sky')
import numpy as np, pandas as pd
import step2_ephem_check as C
pd.set_option('display.width', 250)
E = pd.read_parquet('step2/ephem-known.parquet').merge(pd.read_parquet('step2/run-known.parquet')[['source_id', 'route', 'nz', 'ng', 'depth1', 'depth2', 'depth1_error', 'depth2_error', 'period', 'inside']], on='source_id').merge(pd.read_parquet('step2/known.parquet')[['source_id', 'g_mag']], on='source_id')
E = E[E.g_mag >= 12.5]; print(len(E), 'answered development stars, G 12.5 and fainter')
big = E.e_depth > 3 * np.maximum(E[['depth1', 'depth2']].max(axis=1), .3); print('fitted primary depth over 3 times the search\'s deeper depth (and over 0.9 mag):', int(big.sum()), '| over 5 mag:', int((E.e_depth > 5).sum()), '| by route', E[big].route.value_counts().to_dict(), '| ZTF readings (nz) median', E[big].nz.median(), 'against', E.nz.median())
print('  of them the label moved from the search\'s deeper dip:', int(((E.e_primary == 2) != (E.depth2 > E.depth1))[big].sum()), '; all stars:', int(((E.e_primary == 2) != (E.depth2 > E.depth1)).sum()))
print('  epoch error missing:', int(E.e_epoch_error.isna().sum()), '| epoch error over a tenth of the period:', int((E.e_epoch_error > .1 * E.e_period).sum()), '| negative second depth:', int((E.e_depth2 < 0).sum()))
print('  period moved from the scored one by more than 5 of the fit\'s errors:', int((E.e_shift.abs() > 5).sum()), '; relative move max', float(np.max(np.abs(E.e_period / E.period - 1))), '; in cycles over the span, max', float(np.max(np.abs(E.e_period / E.period - 1) * E.e_cycles)))
r = E.e_depth2 / E.e_depth; print('second depth over first: under 0.5:', int((r < .5).sum()), ', 0.8 to 1:', int((r > .8).sum()), ', 0.9 to 1:', int((r > .9).sum()), 'of', len(E))
R = pd.read_csv('review-ephem-1221/r1_read.csv'); ph = ((R.list_epoch - R.e_epoch) / R.P + .5) % 1 - .5; ph2 = ((R.list_epoch - R.e_epoch) / R.P - R.e_gap + .5) % 1 - .5; other = np.abs(ph2) < np.abs(ph); flipI = R.amp2 > R.amp1; rr = R.e_depth2 / R.e_depth
print('OGLE check stars:', len(R), '| OGLE lists its epoch at my other dip:', int(other.sum()), '| my refit of OGLE\'s I readings finds my other dip deeper:', int(flipI.sum()), '| both:', int((other & flipI).sum()))
for lab, m in (('ratio under 0.5', rr < .5), ('0.5 to 0.8', (rr >= .5) & (rr < .8)), ('0.8 to 0.9', (rr >= .8) & (rr < .9)), ('over 0.9', rr >= .9)): print(f'   my depth ratio {lab}: {int(m.sum())} stars, OGLE\'s epoch at my other dip for {int((other & m).sum())}, I-band refit flips for {int((flipI & m).sum())}')
print('   by route:', {g: f'{int(other[R.route == g].sum())}/{int((R.route == g).sum())}' for g in R.route.unique()}, '| by m:', {g: f'{int(other[R.m == g].sum())}/{int((R.m == g).sum())}' for g in R.m.unique()})
near = np.where(other, ph2, ph); R['near'] = near; R['other'] = other; far = R[np.abs(near) > .02]; print('OGLE\'s listed epoch over 0.02 cycles from either of my dips:', len(far)); print(far[['ogle_id', 'route', 'm', 'P', 'near', 'e_gap', 'zP', 'zT', 'e_depth', 'e_depth2', 'e_n']].to_string())
