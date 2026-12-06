import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(154)
require("XAUUSD"); a=np.load("/tmp/claude-0/w/v2/XAUUSD.npy")
t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute; df=df[t.weekday<5]
def at(mm): x=df[(df.m<=mm)&(df.m>mm-6)]; return x.groupby("d").c.last()
S=pd.concat([at(479).rename("a"),at(659).rename("b"),at(989).rename("e")],axis=1).dropna(); s=S.index.astype(str); S=S[~((s>="2023-02-01")&(s<"2023-08-01"))]
mv=S.b/S.a-1; rr=S.e/S.b-1
for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
    sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi); sig=sel&(mv<=-.01).values
    pl=rr[sig]*4200-.3; A=rr[sel].values; beat=0
    for _ in range(1000): beat+=pl.sum()>(np.random.choice(A,len(pl),replace=False)*4200-.3).sum()
    eq=np.cumsum(pl.values); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
    print("XAU %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
