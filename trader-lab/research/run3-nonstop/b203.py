import sys,numpy as np,pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix")
from dataguard_v2 import require
rng=np.random.default_rng(4)
def trades(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"o":a[:,1],"c":a[:,4],"h":a[:,2],"l":a[:,3]},index=t)
    m=t.hour*60+t.minute
    # Friday close
    fr=df[(t.weekday==4)&(m>=1015)&(m<1020)].c.groupby(t[(t.weekday==4)&(m>=1015)&(m<1020)].date).last()
    d17=df[(m>=1015)&(m<1020)&(t.weekday<5)].c; d17=d17.groupby(d17.index.date).last(); dm=d17.diff().abs().rolling(20).median().shift(1)
    out=[]
    for fd,fc in fr.items():
        fts=pd.Timestamp(fd,tz="America/New_York"); mon=fts+pd.Timedelta(days=3)
        if (mon.year==2023 and 2<=mon.month<=7): continue
        w=df[(df.index>=fts+pd.Timedelta(days=2,hours=16,minutes=55))&(df.index<=mon+pd.Timedelta(hours=17))]
        if len(w)<100: continue
        o=w.o.iloc[0]; g=o-fc; th=0.5*dm.get(fd,np.nan)
        if not (abs(g)>=th) : continue
        s=-np.sign(g); stop=o+s*-1*0+(-s)*2*abs(g)  # stop beyond entry by 2x gap against fade
        ret=None
        for h,l,c in zip(w.h.values,w.l.values,w.c.values):
            if (s>0 and h>=fc) or (s<0 and l<=fc): ret=s*(fc-o)/o; break
            if (s>0 and l<=o-2*abs(g)) or (s<0 and h>=o+2*abs(g)): ret=-2*abs(g)/o; break
        if ret is None: ret=s*(w.c.iloc[-1]-o)/o
        out.append((pd.Timestamp(fd),s,ret*1000-0.3))
    return pd.DataFrame(out,columns=["d","s","p"])
def era(T,lo,hi): return T[(T.d>=lo)&(T.d<hi)]
for name,ps in (("MAIN","EURUSD GBPUSD USDJPY AUDUSD".split()),("FROZEN","USDCAD USDCHF NZDUSD".split())):
    T=pd.concat([trades(p) for p in ps])
    for lo,hi in (("2012","2024"),("2024","2100")):
        A=era(T,lo,hi); 
        if not len(A): continue
        rm=[np.mean(rng.choice(A.p.values,len(A))*0+A.p.values*rng.choice([-1,1],len(A))) for _ in range(1000)]
        print(name,lo,"n%d mean$/trade %.3f win %.0f%% rnd %.0f%%"%(len(A),A.p.mean(),100*(A.p>0).mean(),100*np.mean(A.p.mean()>np.array(rm))))
