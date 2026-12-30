import numpy as np, pandas as pd
pd.set_option('display.width',260); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',500)
A=pd.read_parquet('sky/review-step3tests-1228/fable/all.parquet')
A['r']=A.period/A.known; A['ar']=A.ztf_period/A.known
c=['source_id','set','kind','g_mag','b','crowd','a_excess','nz','ng','route','word','liked','ztf_period','aw','period','known','r','w','p_two','p_right','margin','chi','theirs','why','own','ztf','said']
a=A[A.answered&A.a3]
print('== 3a answers wrong even up to two, all sets'); print(a[~a.two][c].round(3).sort_values(['set','route','p_two'],ascending=[True,False,False]).to_string(index=False))
print('\n== joint 3a answers, test3/tess3/agree3/css3 (all)'); j=a[(a.route=='joint')&(a.set!='bulge3')]
print(j[c].round(3).sort_values(['set','p_two']).to_string(index=False))
print('\n== apart'); print(A[A.answered&~A.a3&(A.set!='bulge3')][['apart']+c].round(3).to_string(index=False))
print('\n== witness, ASAS-SN period >= 20 d'); print(a[(a.route=='witness')&(a.ztf_period>=20)][c].round(4).to_string(index=False))
print('\n== unanswered'); print(A[~A.answered][['source_id','set','g_mag','nz','ng','route']].to_string(index=False))
print('\n== witness: relation by set'); print(pd.crosstab(a[a.route=='witness'].set,a[a.route=='witness'].w))
print(pd.crosstab([a.set,a.route],a.w))
print('\n== ASAS-SN alone (aw) by set, all stars with an ASAS answer'); z=A[A.ztf_period.notna()]; print(pd.crosstab(z.set,z.aw))
print('\n== Gaia word by set x two (3a answers)'); print(pd.crosstab([a.set,a.word.fillna('none')],a.two))
