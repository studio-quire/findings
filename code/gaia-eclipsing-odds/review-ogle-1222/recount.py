import sys,re
import pandas as pd, numpy as np
B=sys.argv[1]; S=B+'/runs/sky/'; D=B+'/findings/code/gaia-eclipsing-odds/data/'
def load(p):
    d={}; dup=0
    for l in open(p,encoding='latin1',newline=''):
        k=l.split()[0]; dup+=k in d; d[k]=l
    if dup: print('DUP',p,dup)
    return d
pairs=[('blg','ogle26/blg-ecl.dat','ogle26-1222/blg-ecl.dat'),('gd','ogle26/gd-ecl.dat','ogle26-1222/gd-ecl.dat'),('gdell','ogle26/gd-ell.dat','ogle26-1222/gd-ell.dat'),('lmc','ogle_other/lmc-ecl-ecl.dat','ogle26-1222/lmc-ecl-ecl.dat'),('lmcell','ogle_other/lmc-ecl-ell.dat','ogle26-1222/lmc-ecl-ell.dat'),('smc','ogle_other/smc-ecl-ecl.dat','ogle26-1222/smc-ecl-ecl.dat')]
al=pd.read_csv(D+'ogle-daily-aliases.csv',dtype={'source_id':str}); L=set(al.ogle_id)
print(len(al),al.ogle_id.nunique(),al.source_id.nunique(),al.verdict.value_counts().to_dict())
now={};old={};changed=set()
for n,a,b in pairs:
    o=load(S+a);w=load(S+b)
    print(n,len(o),len(w),'same ids',o.keys()==w.keys(),'same order',list(o)==list(w))
    ch=[k for k in o if o[k]!=w.get(k)]
    fld={}; 
    for k in ch:
        x=o[k].split();y=w[k].split()
        t=tuple(i for i in range(max(len(x),len(y))) if (x[i:i+1]!=y[i:i+1]))
        fld[t]=fld.get(t,0)+1
        if t in((),) or len(o[k])!=len(w[k]): print('   odd',repr(o[k]),repr(w[k]))
        if 3 in t or float(x[3])!=float(y[3]): changed.add(k)
    print('  lines changed',len(ch),'by field',fld,'in list',len(set(ch)&L),'not in list',[k for k in ch if k not in L][:10])
    for k in L&o.keys(): old[k]=o[k].split();now[k]=w[k].split()
miss=L-now.keys(); print('listed not in these files',miss)
al=al[~al.ogle_id.isin(miss)] if miss else al
al['old']=[float(old[k][3]) for k in al.ogle_id]; al['now']=[float(now[k][3]) for k in al.ogle_id]
print('list period vs old file max diff',abs(al.old-al.ogle_period).max())
al['ch']=al.now!=al.old
al['epch']=[old[k][4]!=now[k][4] for k in al.ogle_id]
al['I']=[float(old[k][1]) if old[k][1]!='-' else np.nan for k in al.ogle_id]
print('changed',al.ch.sum(),'epoch changed',al.epch.sum())
al['coll']=al.ogle_id.str[5:12]; print(al.groupby('coll').ch.agg(['size','sum']))
al['r']=al.now/al.gaia_period
c=al[al.ch].copy()
dev=abs(c.r-1); eq=dev<1e-2
print('Gaia',eq.sum(),'max%',dev[eq].max()*100,'median',dev[eq].median(),'all1292 median',dev.median(),'top',np.sort(dev[eq])[-6:])
print('devquant',dev[eq].quantile([.5,.9,.99]).to_dict()); print(c[~eq][['ogle_id','gaia_period','old','now','r','G','verdict']].to_string())
# coherence over 1900 d: drift in cycles
dr=1900*abs(1/c.now-1/c.gaia_period); print('drift cycles >0.25 among same',(dr[eq]>.25).sum(), dr[eq].max())
weak=(al.verdict=='gaia')&(al.explained_at_gaia_period<.5)
print('weak',weak.sum(),'changed',(weak&al.ch).sum()); print(pd.crosstab(al.verdict,al.ch))
u=al[~al.ch]; print(u[(u.verdict!='gaia')|(u.explained_at_gaia_period<.5)][['ogle_id','G','gaia_period','old','explained_at_gaia_period','explained_at_ogle_period','verdict']].to_string())
g=al[al.verdict=='gaia']; ug=g[~g.ch]
print('unch gaia',len(ug),'G>18',(ug.G>18).sum(),'I>18',(ug.I>18).sum(),'Pgaia<.5',(ug.gaia_period<.5).sum(),'Pogle<.5',(ug.old<.5).sum(),'both',((ug.G>18)&(ug.gaia_period<.5)).sum())
print('all 60: ',(u.G>18).sum(),(u.gaia_period<.5).sum())
for nm,m in [('faint',g.G>18),('shortG',g.gaia_period<.5),('faint&shortG',(g.G>18)&(g.gaia_period<.5)),('faint|short',(g.G>18)|(g.gaia_period<.5)),('shortO',g.old<.5),('faint&shortO',(g.G>18)&(g.old<.5))]:
    print(nm,'n',m.sum(),'left',(m&~g.ch).sum(),round(100*(m&~g.ch).sum()/m.sum(),2),'| rest',(~m).sum(),(~m&~g.ch).sum(),round(100*(~m&~g.ch).sum()/(~m).sum(),2))
print('listed base: G>18',(g.G>18).mean(),'P<.5',(g.gaia_period<.5).mean(),'both',((g.G>18)&(g.gaia_period<.5)).mean(),'G med',g.G.median(),ug.G.median(),'P med',g.gaia_period.median(),ug.gaia_period.median())
print('G missing',al.G.isna().sum(),'unch max/min G',ug.G.min(),ug.G.max())
for col in ['gaia_class','coll','cycles_a_day_apart','gaia_readings']:
    if col=='gaia_readings': print(g.groupby('ch')[col].median(),g.groupby('ch')[['explained_at_gaia_period','explained_at_ogle_period']].median())
    else: print(pd.crosstab(g[col],g.ch))
g2=g.assign(q=pd.cut(g.G,[0,17,18,18.5,19,19.5,20,22]),p=pd.cut(g.gaia_period,[0,.25,.3,.35,.4,.5,1,100])); print(g2.groupby('q',observed=True).ch.agg(['size',lambda x:(~x).sum()])); print(g2.groupby('p',observed=True).ch.agg(['size',lambda x:(~x).sum()]))
print('ratio old/gaia among unchanged',(ug.old/ug.gaia_period).describe().to_dict())
# new csv
n=pd.read_csv(D+'ogle-corrections-2026-12-22.csv',dtype={'source_id':str}); m=n.merge(al,on=['source_id','ogle_id'],suffixes=('_n',''))
print('csv',len(n),len(m),'period_now diff',abs(m.ogle_period_now-m.now).max(),'old',abs(m.ogle_period_n-m.old).max(),'gaiaP',abs(m.gaia_period_n-m.gaia_period).max(),'G',abs(m.G_n-m.G).max(),'cls',(m.gaia_class_n!=m.gaia_class).sum(),'verd',(m.verdict_n!=m.verdict).sum(),'corr',(m.corrected.astype(bool)!=m.ch).sum(), 'same order',list(n.source_id)==list(al.source_id))
print(pd.crosstab(m.now_vs_gaia.fillna('NaN'),[m.corrected,m.verdict])); print(m[~m.now_vs_gaia.isin(['gaia'])].groupby(['now_vs_gaia','corrected']).r.describe())
