import pandas as pd, numpy as np
pd.set_option('display.width',250)
T=pd.read_csv('sky/review-page3f-1230-input/tests3f.csv',dtype={'source_id':str})
print(T.kind.value_counts().to_dict(), T.answer_frozen.value_counts().to_dict(), T.excused.value_counts().to_dict(), T.why.value_counts().to_dict())
for s,g in T.groupby('set'):
    w=g[(g.kind=='witness')&g.answer_frozen]; j=g[(g.kind!='witness')&g.answer_frozen]
    own=(w.why=='own readings')&(w.right_up_to_two==0)
    print(s,'rows',len(g),'answers',g.answer_frozen.sum(),'| witness',len(w),'right2',w.right_up_to_two.sum(),'excused(a)',own.sum(),'any excused',((w.excused==1)&(w.right_up_to_two==0)).sum(),'exact',w.right.sum(),'said',round(w.p_right_frozen.mean(),3),'| joint ans',len(j),j.kind.unique(),'right2',j.right_up_to_two.sum(),'exact',j.right.sum(), '| answered w/ curve>=60',(g.n_asassn>=60).sum())
t=T[T.set=='test3f']; w=t[(t.kind=='witness')&t.answer_frozen]
print('test3f witness groups',w.groupby(w.p_right_frozen.round(4)>=0.9193).agg(n=('right','size'),said=('p_right_frozen','mean'),found=('right','mean')))
print('test3f witness P>20d',(w.period>20).sum(),w[w.period>20].right_up_to_two.sum(),' P>40',(w.period>40).sum(),' P<1',(w.period<1).sum())
J=T[T.set.isin(['test3f','north3f'])]; wj=J[(J.kind=='witness')&J.answer_frozen]
print('judged witness: P>20',(wj.period>20).sum(),wj[wj.period>20].right_up_to_two.sum(),'P>40',(wj.period>40).sum(),'P<1',(wj.period<1).sum(), 'gaia_ratio<1.3',(wj.gaia_ratio<1.3).sum(),wj[wj.gaia_ratio<1.3].right_up_to_two.sum(), 'share',round((wj.gaia_ratio<1.3).mean(),3))
print('judged witness by crowding', wj.groupby(pd.cut(wj.crowding,[-1,20,50,80,101]),observed=True).right_up_to_two.agg(['size','sum']).to_dict())
print('|b| of north3f witness: min',J[J.set=='north3f'].b.abs().min())
# test3f yield by crowding>80
c=t[t.n_asassn>=60]; print('test3f with curve',len(c),'answered',c.answer_frozen.sum(), 'crowd>80:',(c.crowding>80).sum(),c[c.crowding>80].answer_frozen.sum(), ' all rows crowd>80',(t.crowding>80).sum(),t[t.crowding>80].answer_frozen.sum())
S=pd.read_parquet('runs/sky/step3f/test3f.parquet'); print('test3f stars',len(S), 'G>=16.75',(S.g_mag>=16.75).sum(), 'of them with curve',S[S.g_mag>=16.75].source_id.astype(str).isin(c.source_id).sum())
d=T[T.set=='dev_disk_f']; c=d[d.n_asassn>=60]; print('dev disk curve',len(c),'answered',c.answer_frozen.sum(), round(c.answer_frozen.mean(),3))
dv=T[T.set.isin(['dev_disk_f','north3f_dev'])]; print('dev outside bulge answers',dv.answer_frozen.sum(),dv[dv.answer_frozen].right_up_to_two.sum())
al=T[(T.kind=='witness')&T.answer_frozen]; print('all witness answers',len(al),'by set',al.set.value_counts().to_dict())
print('answer_table vs frozen differ',(T.answer_frozen!=T.answer_table).sum(), T[T.answer_frozen!=T.answer_table][['set','source_id','period','apart_now']].to_dict('records'))
aj=T[(T.kind!='witness')&T.answer_frozen&T.set.isin(['test3f','north3f','dev_disk_f','north3f_dev'])]; print('agreeing joint judged+dev outside bulge',len(aj),aj.right_up_to_two.sum())
R=pd.read_parquet('runs/sky/step3f/run-solve3f.parquet'); print(R[(R.a_visits>0)&(R.a_visits<60)][['a_rows','a_visits','a_kept','route']], (R.a_visits>=60).sum(),(R.a_visits>0).sum(), R.a_kept.notna().sum(), (R.a_kept>=60).sum())
