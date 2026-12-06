import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
sys.path.insert(0, "/mnt/project-files/day-trader-skill-research/mix_paper"); import robust_rules as R
np.random.seed(155)
def load(p,tz):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert(tz)
    df=pd.DataFrame({"o":a[:,1],"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute; return df
def at(df,mm): x=df[(df.m<=mm)&(df.m>mm-6)]; return x.groupby("d").c.last()
J=load("JPXJPY","Asia/Tokyo"); jc=at(J,899); late=[d for d in jc.index if str(d)>="2024-11-05"]; jc.loc[late]=at(J,929).reindex(late); jr=jc.dropna().pct_change()
H=load("HKXHKD","Asia/Hong_Kong"); hr=at(H,959).dropna().pct_change()
for p,px,lot,cost in (("SPXUSD",6850,.14,.6),("NSXUSD",27065,.05,2.12)):
    U=load(p,"America/New_York"); o=U[(U.m>=570)&(U.m<573)].groupby("d").o.first(); S=pd.concat([o.rename("o"),at(U,959).rename("c")],axis=1).dropna()
    s=S.index.astype(str); S=S[~((s>="2023-02-01")&(s<"2023-08-01"))&np.array([not R.early_close(str(d)) for d in S.index])]; rr=S.c/S.o-1
    for nm,sig in (("JP",jr),("HK",hr)):
        f=sig.reindex(S.index)<=-.015
        for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
            sel=(S.index.astype(str)>=lo)&(S.index.astype(str)<hi); k=sel&f.values
            pl=(rr[k]*px-cost)*lot; A=rr[sel].values; beat=0
            for _ in range(1000): beat+=pl.sum()>((np.random.choice(A,len(pl),replace=False)*px-cost)*lot).sum()
            print("%s<-%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%%"%(p,nm,lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10))
