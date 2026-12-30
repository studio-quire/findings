import pandas as pd, numpy as np, sys
t = pd.read_parquet(sys.argv[1])
ap = t[t.answer == 'set apart']
print('set apart', len(ap), 'G<9:', (ap.g_mag < 9).sum(), ap[ap.g_mag < 9].apart.value_counts().to_dict())
print('set-apart non-empty answer-like cols:', {c: int(ap[c].notna().sum()) for c in ['period','asassn_period','gaia_says','gaia_ratio','gaia_rival','p_two','p_right','asassn_agrees','epoch_bjd_tdb']})
a = t[t.answer.isin(['witness','joint'])]
od = a[a.one_dip_a_cycle == True]
print('one dip', len(od), od.answer.value_counts().to_dict())
print('witness one-dip p_right/p_two', (od[od.answer=='witness'].p_right/od[od.answer=='witness'].p_two).describe()[['min','max']].to_dict(), 'mean p_right', od[od.answer=='witness'].p_right.mean())
j = od[od.answer=='joint']
print('joint one-dip: p_two, p_right'); print(j[['p_two','p_right','asassn_agrees','g_mag','period']].round(3).to_string())
print('over .9 & test_set null:', ((a.p_two>.9)&a.test_set.isna()).sum(), ' over .9:', (a.p_two>.9).sum(), 'test answered', a.test_set.notna().sum(), a.test_set.value_counts().to_dict())
print('sum pbin*p_right', (a.p_binary*a.p_right).sum(), 'sum pbin*p_two', (a.p_binary*a.p_two).sum())
jb = a[(a.answer=='joint')&(a.p_two<.97-1e-9)]
print('joint below cap', len(jb), 'p_right/p_two', (jb.p_right/jb.p_two).round(4).value_counts().to_dict())
print('quick start: sure', (t.p_two>.9).sum(), 'timed', ((t.p_two>.9)&(t.ephemeris=='ok')).sum())
print('witness G<9', ((a.answer=='witness')&(a.g_mag<9)).sum(), 'joint G<9', ((a.answer=='joint')&(a.g_mag<9)).sum())
