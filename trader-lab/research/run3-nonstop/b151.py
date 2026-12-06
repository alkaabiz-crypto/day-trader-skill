import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
np.random.seed(151)
for p,px,lot,cost in (("SPXUSD",6850,.14,.9),("NSXUSD",27065,.05,3.2)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm,w=6): x=df[(df.m<=mm)&(df.m>mm-w)]; return x.groupby("d").c.last()
    S=pd.concat([at(929).rename("a"),at(959).rename("b"),at(970,4).rename("e"),at(599).rename("x")],axis=1)
    S["nx"]=S.x.shift(-1); S=S.dropna(subset=["a","b","e","nx"])
    s=S.index.astype(str); S=S[~((s>="2023-02-01")&(s<"2023-08-01"))&np.array([not R.early_close(str(d)) for d in S.index])]
    mv=S.b/S.a-1; rr=S.nx/S.e-1
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi); sig=sel&(mv<=-.005).values
        pl=(rr[sig]*px-cost)*lot; A=rr[sel].values; beat=0
        for _ in range(1000): beat+=pl.sum()>((np.random.choice(A,len(pl),replace=False)*px-cost)*lot).sum()
        eq=np.cumsum(pl.values); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(p,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
