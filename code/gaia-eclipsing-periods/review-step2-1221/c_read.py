import sys; sys.path.insert(0, '../../sky/review-step2-1221')
from common import *
pd.set_option('display.width', 300); pd.set_option('display.max_columns', 60)
D = pd.read_pickle(f'{OUT}/judge.pkl'); r = lambda x: np.round(x, 0)
for name, lab in (('z', 'ZTF alone'), ('g', 'Gaia alone, three bands'), ('g1', 'Gaia G alone')):
    print('\n' + lab + ': chi2 below flat (bigger is better) for OGLE period o, its double o2, half oh; found f, its double f2, half fh; the best and median of 20 meaningless windows')
    T = pd.DataFrame({'tag': D.tag, 'ogle_id': D.ogle_id, 'ogle': D.ogle.round(4), 'found': D.found.round(4), 'n': D['n' + name], 'scale': D[name + '_scale'].round(2)})
    for h in ('o', 'o2', 'oh', 'f', 'f2', 'fh'): T[h] = r(D[name + '_flat'] - D[f'{name}_{h}'])
    if name != 'z': T['null_best'] = r(D[name + '_flat'] - D[name + '_null_min']); T['null_med'] = r(D[name + '_flat'] - D[name + '_null_med'])
    T['f-o*'] = T.f - T[['o', 'o2', 'oh']].max(1); print(T.to_string(index=False))
print('\ndepths at OGLE period and at found, Gaia G alone'); print(D[['ogle_id', 'g1_o_d', 'g1_f_d', 'z_o_d', 'z_f_d']].to_string(index=False))
