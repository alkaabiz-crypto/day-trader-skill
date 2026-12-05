import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
np.random.seed(144)
def sess(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"o":a[:,1],"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm,col="c"):
        x=df[(df.m<=mm)&(df.m>=mm-5)]; return x.groupby("d")[col].last()
    op=df[(df.m>=570)&(df.m<=575)].groupby("d").o.first()
    S=pd.concat([op.rename("op"),at(949).rename("p1550"),at(959).rename("p16"),at(599).rename("p10")],axis=1).dropna()
    S=S[[not R.early_close(str(d)) for d in S.index]]; S["n10"]=S.p10.shift(-1); return S
for p,px,lot,cost,thr in (("SPXUSD",6850,.14,.6,-.01),("NSXUSD",27065,.05,2.12,-.01),("XAUUSD",4200,1,.2,-.01)):
    S=sess(p); dm=S.p1550/S.op-1
    for nm,ex in (("A 16:00",S.p16),("B next 10:00",S.n10)):
        rr=(ex/S.p1550-1)
        for lo,hi,yrs in (("2012","2024",12),("2024","2100",2.9)):
            sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi)&rr.notna().values
            sig=sel&(dm<=thr).values
            pl=(rr[sig]*px-cost)*lot; allr=rr[sel].values
            if len(pl)<5: print(p,nm,lo,"n",len(pl)); continue
            eq=np.cumsum(pl.values); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min(); beat=0
            for _ in range(1000): beat+=pl.sum()>((np.random.choice(allr,len(pl),replace=False)*px-cost)*lot).sum()
            print("%s %-13s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(p,nm,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
