import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
np.random.seed(145)
def sess(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm): x=df[(df.m<=mm)&(df.m>=mm-5)]; return x.groupby("d").c.last()
    S=pd.concat([at(479).rename("p8"),at(599).rename("p10"),at(959).rename("p16")],axis=1)
    S["prev"]=S.p16.shift(1); S=S.dropna(subset=["p8","p10","prev"])
    return S[[not R.early_close(str(d)) for d in S.index]]
for p,px,lot,cost in (("SPXUSD",6850,.14,1.2),("NSXUSD",27065,.05,4.24)):
    S=sess(p); g=S.p8/S.prev-1; rr=S.p10/S.p8-1
    for thr in (-.01,-.0075,-.015):
        for lo,hi,yrs in (("2012","2024",12),("2024","2100",2.9)):
            sel=((S.index.astype(str)>=lo)&(S.index.astype(str)<hi)); sig=sel&(g<=thr).values
            pl=(rr[sig]*px-cost)*lot; allr=rr[sel].values
            if len(pl)<5: print(p,thr,lo,"n",len(pl)); continue
            eq=np.cumsum(pl.values); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min(); beat=0
            for _ in range(1000): beat+=pl.sum()>((np.random.choice(allr,len(pl),replace=False)*px-cost)*lot).sum()
            print("%s thr%.4f %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(p,thr,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
