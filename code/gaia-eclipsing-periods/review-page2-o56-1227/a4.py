import pandas as pd, numpy as np, glob, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',200)
T=pd.read_parquet('step2/table.parquet');A=T[T.answer.isin(['witness','joint'])].copy()
S=A[A.p_two>.9]; print('sure outside-epoch',((S.epoch_bjd_tdb<2456800)|(S.epoch_bjd_tdb>2461100)).sum())
def lst(name):
    out=[]
    def rd(k): return pd.concat([pd.read_csv(f,sep='\t',dtype=str) for f in glob.glob(f'step2/others/{name}-{k}-*.tsv')],ignore_index=True)
    n=lambda s:pd.to_numeric(s.str.strip(),errors='coerce')
    V=rd('vsx');nm=V.Name.str.strip();V=pd.DataFrame(dict(source_id=V.source_id,src=np.where(nm.str.startswith('Gaia DR3'),'vsx-dr3','vsx-other'),P=n(V.Period),name=nm));out.append(V)
    Z=rd('atlas');out.append(pd.DataFrame(dict(source_id=Z.source_id,src=np.where(Z.Class.str.strip()=='dubious','atlas-dub','atlas-class'),P=n(Z['fp-period']).fillna(n(Z['fp-lngfitper'])).fillna(n(Z['ls-Pday'])),name=Z.Class)))
    Z=rd('ztf');out.append(pd.DataFrame(dict(source_id=Z.source_id,src='ztf',P=n(Z.Per),name=Z.Type)))
    Z=rd('asassn');out.append(pd.DataFrame(dict(source_id=Z.source_id,src='asassn',P=n(Z.Per),name=Z.Type)))
    Z=rd('gaiadr3');out.append(pd.DataFrame(dict(source_id=Z.source_id,src='dr3',P=1/n(Z.Freq),name=Z.ModelType)))
    O=pd.concat(out,ignore_index=True);O['source_id']=O.source_id.astype('int64');return O
O=lst('solve'); O['P']=O.P.where(O.P>0)
t2=lambda a,b:(np.abs(a/b-1)<.002)|(np.abs(2*a/b-1)<.002)|(np.abs(a/b/2-1)<.002)
D=S[S.found_in=='solve']; M=O.merge(D[['source_id','period','gaia_period','answer','g_mag','p_two','gap_ztf','n_ztf']],on='source_id'); 
print('sure solve',len(D),'any entry (with or without period)',M.source_id.nunique(),'with period',M[M.P.notna()].source_id.nunique())
M=M[M.P.notna()]; M['ok']=t2(M.P,M.period); M['gok']=t2(M.P,M.gaia_period); M['fg']=t2(M.period,M.gaia_period)
print(M.groupby('src').agg(stars=('source_id','nunique')).T, M.groupby(['src','source_id']).ok.any().groupby('src').agg(['sum','mean']))
print('nobody',len(D)-M.groupby('source_id').ok.any().sum())
any_=M.groupby('source_id').ok.any()
nob=D[~D.source_id.isin(any_[any_].index)]
print('nobody total',len(nob),'expected',(nob.p_binary*nob.p_two).sum(),(nob.p_binary*nob.p_right).sum(),'rel to own gaia period up to two (found is Gaia DR4 listed):',t2(nob.period,nob.gaia_period).sum())
J=M[M.src.isin(['asassn','ztf','vsx-other'])]; q=J.groupby('source_id').agg(ok=('ok','any'),allok=('ok','all'),gok=('gok','any'),fg=('fg','first'),G=('g_mag','first'),ans=('answer','first'),n=('P','size'))
print('judges',len(q),q.ok.mean(),'all agree',q.allok.mean(),'survey bears out Gaia listed',q.gok.mean(),'found = gaia',q.fg.mean())
for nm,s in (('found=Gaia',q[q.fg]),('found!=Gaia',q[~q.fg]),('survey=Gaia listed',q[q.gok]),('survey != Gaia',q[~q.gok])):
  print(nm,len(s),s.ok.mean().round(3), s.groupby('ans').ok.agg(['size','mean']).round(3).to_dict('index'), 'faint',s[s.G>=16].ok.agg(['size','mean']).round(3).tolist(),'bright',s[s.G<16].ok.agg(['size','mean']).round(3).tolist())
print('vsx-other names',M[M.src=='vsx-other'].name.str.split().str[0].str.slice(0,8).value_counts().head(25).to_dict())
bad=J[(~J.source_id.map(q.ok))&(J.answer=='witness')].copy(); bad['r']=bad.period/bad.P; print(bad[['source_id','src','name','g_mag','P','period','r','gaia_period','gok','n_ztf']].sort_values('source_id').round(4).to_string())
# in OGLE's sky (known)
K=lst('known');R=pd.read_parquet('step2/run-known.parquet'); from importlib import import_module
sys.path.insert(0,'../../sky');from step2_run import odds;import json
R=R[R.route.isin(['witness','joint'])].copy();R['q'],_=odds(R,json.load(open('step2/odds-test.json')));R=R[R.q>.9].merge(pd.read_parquet('step2/known.parquet')[['source_id','g_mag','ogle_period']],on='source_id')
m=K[K.src.isin(['asassn','ztf','vsx-other'])&(K.P>0)].merge(R,on='source_id');m=m[~m.name.str.contains('OGLE')];m['ok']=t2(m.P,m.period);k=m.groupby('source_id').agg(ok=('ok','any'),G=('g_mag','first'),r=('route','first'));print("in OGLE's sky, VSX OGLE names dropped:",len(k),k.ok.mean(),k.groupby(k.G>=16).ok.agg(['size','mean']))
bad.drop_duplicates('source_id').to_csv('../../sky/review-page2-o56-1227/bad.csv',index=False)
bj=J[(~J.source_id.map(q.ok))&(J.answer=='joint')].copy(); bj['r']=bj.period/bj.P; bj.drop_duplicates('source_id').to_csv('../../sky/review-page2-o56-1227/badjoint.csv',index=False); print(bj.drop_duplicates('source_id')[['source_id','src','name','g_mag','P','period','r','gaia_period','p_two','n_ztf']].round(4).to_string())
print('look by route and mag',q.groupby(['ans',q.G>=16]).ok.agg(['size','sum','mean']).round(3))
d3=M[M.src=='dr3'].drop_duplicates('source_id');print('DR3 period = DR4 listed up to two',d3.gok.mean(),len(d3),'exact',(np.abs(d3.P/d3.gaia_period-1)<.002).mean(), 'DR3=found but DR4 differs',(d3.ok&~d3.gok).sum())
w=D.merge(q[q.ok][[]],left_on='source_id',right_index=True);e=J[J.ok].assign(e=lambda x:np.abs(x.P/x.period-1)<.002).groupby('source_id').e.any();print('exact among agreeing',e.mean())
C=pd.read_parquet('step2/ogle-check-test.parquet');print(C.columns.tolist(),len(C));print(C.describe().T.to_string())
