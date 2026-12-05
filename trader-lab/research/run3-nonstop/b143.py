import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
random.seed(143)
def sess(p):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    def at(mm):
        x=df[(df.m<=mm)&(df.m>=mm-5)]; return x.groupby("d").c.last()
    S=pd.concat([at(599).rename("p10"),at(929).rename("p1530"),at(959).rename("p16")],axis=1).dropna()
    S=S[[not R.early_close(str(d)) for d in S.index]]
    S["prev"]=S.p16.shift(1); return S.dropna()
for p,px,lot,cost in (("SPXUSD",6850,.14,.6),("NSXUSD",27065,.05,2.12)):
    S=sess(p); r1=S.p10/S.prev-1; last=S.p16/S.p1530-1
    S["pl"]=np.sign(r1)*last*px*lot-cost*lot; S["sig"]=r1.abs()>=.005
    for lo,hi,yrs in (("2012","2024",12),("2024","2100",2.9)):
        X=S[(S.index.astype(str)>=lo)&(S.index.astype(str)<hi)]; T=X[X.sig]; pl=T.pl.values
        eq=np.cumsum(pl); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
        allr=(X.p16/X.p1530-1).values; longs=(np.sign(r1[T.index])>0).mean(); beat=0
        for _ in range(1000):
            k=np.random.choice(len(allr),len(pl),replace=False); sg=np.where(np.random.rand(len(pl))<longs,1,-1)
            beat+=pl.sum()>(sg*allr[k]*px*lot-cost*lot).sum()
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f | gross mean %.1f bp"%(p,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd,1e4*(np.sign(r1[T.index])*(T.p16/T.p1530-1)).mean()))
