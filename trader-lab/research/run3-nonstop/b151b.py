import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(1512)
for p,tz,a0,b0,e0,x0,shift in (("UKXGBP","Europe/London",959,989,1000,509,0),("JPXJPY","Asia/Tokyo",869,899,910,569,30)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    late=df.index.date>=pd.Timestamp("2024-11-05").date() if shift else np.zeros(len(df),bool)
    df.loc[late,"m"]=df.loc[late,"m"]-shift
    def at(mm,w=6): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    S=pd.concat([at(a0).rename("a"),at(b0).rename("b"),at(e0,4).rename("e"),at(x0).rename("x")],axis=1)
    S["nx"]=S.x.shift(-1); S=S.dropna(subset=["a","b","e","nx"]); s=S.index.astype(str); S=S[~((s>="2023-02-01")&(s<"2023-08-01"))]
    mv=S.b/S.a-1; rr=S.nx/S.e-1-2e-4
    for lo,hi in (("2012","2024"),("2024","2100")):
        sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi); sig=sel&(mv<=-.005).values
        x=rr[sig].values; A=rr[sel].values; beat=0
        for _ in range(1000): beat+=x.sum()>np.random.choice(A,len(x),replace=False).sum()
        print("%s %s n%d win%.0f%% mean%.1fbp t%.2f rnd%.1f%%"%(p,lo,len(x),100*(x>0).mean(),1e4*x.mean(),x.mean()/x.std()*len(x)**.5,beat/10))
