import sys,io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.join(sys.argv[1],'runs/sky/review-ogle-1222/recount.py')).read())
c['drift']=dr; print(c[eq&(c.drift>.05)][['ogle_id','gaia_period','now','drift','verdict']].to_string())
e=c[eq]; x=e[abs(e.now-e.gaia_period)>=.6e-7]; print('non-identical n',len(x),'median rel',(x.r-1).abs().median())
print('open changed',c[c.verdict=='open'][['ogle_id','G','gaia_period','old','now','explained_at_gaia_period','explained_at_ogle_period']].to_string())
F=g.G>18;P=g.gaia_period<.5
for a in(0,1):
  for b in(0,1):
    m=(F==bool(a))&(P==bool(b)); print('faint',a,'short',b,m.sum(),'left',(m&~g.ch).sum())
for p in ['ogle26/gd-ecl.dat','ogle26/blg-ecl.dat','ogle26-1222/gd-ecl.dat','ogle26-1222/blg-ecl.dat']:
    d=[l.split() for l in open(S+p)]; print(p,'depth>5:',sum(float(t[-2])>5 for t in d),'I<9:',sum(float(t[1])<9 for t in d if t[1]!='-'))
print(old['OGLE-GD-ECL-402049'],now['OGLE-GD-ECL-402049']);print(old['OGLE-GD-ECL-568025'],now['OGLE-GD-ECL-568025'])
