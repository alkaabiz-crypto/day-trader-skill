import sys,numpy as np,pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix")
from dataguard_v2 import require
rng=np.random.default_rng(5)
def load(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True)
    return pd.Series(a[:,4],index=t)
def trades(c,cost):  # c close series (1-min); returns DataFrame d,h,ret_per_unit(price diff), px
    c=c[~c.index.duplicated()]
    idx=c.index; out=[]
    hrs=range(24)
    s5=c[(idx.minute==5)]; e=c[(idx.minute==0)]
    s5d=s5.copy(); e_d=e.copy()
    rows=[]
    for h in hrs:
        S=s5[s5.index.hour==h]; 
        E=e.reindex(S.index.floor("h")+pd.Timedelta(hours=4))
        d=pd.DataFrame({"s":S.values,"e":E.values,"px":S.values},index=S.index).dropna()
        d=d[(d.index.weekday<5)&~((d.index.year==2023)&(d.index.month>=2)&(d.index.month<=7))]
        d["h"]=h; rows.append(d)
    return pd.concat(rows)
def stats(d,h,dirn,cost,lo,hi,ratio=False):
    x=d[(d.h==h)&(d.index>=lo)&(d.index<hi)]
    r=dirn*((x.e-x.s)/x.px*1000 if ratio else (x.e-x.s))-cost
    return r
XAU=trades(load("XAUUSD"),0.4); XAG=trades(load("XAGUSD"),0)
best=None
for h in range(24):
    for dr in (1,-1):
        m=stats(XAU,h,dr,0.4,"2012","2018").mean()
        if best is None or m>best[0]: best=(m,h,dr)
print("selected on 2012-17: hour",best[1],"dir",best[2],"mean $/oz %.3f"%best[0])
_,h,dr=best
for lo,hi in (("2012","2018"),("2018","2024"),("2024","2100")):
    r=stats(XAU,h,dr,0.4,lo,hi); 
    pool=[stats(XAU,hh,dr,0.4,lo,hi).mean() for hh in range(24)]
    print("XAU",lo,"n%d mean %.3f win %.0f%% rnd(vs other 23 windows) %.0f%%"%(len(r),r.mean(),100*(r>0).mean(),100*np.mean(r.mean()>np.array(pool))))
    rg=stats(XAG,h,dr,0.0,lo,hi,ratio=True)-3   # bp-ish per $1000
    print("XAG(frozen)",lo,"n%d mean $/1000 net of 3bp %.2f"%(len(rg),rg.mean()))
