import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=1000.; CO=N*1.5e-4; ERAS=(("2012","2024",11.5),("2024","2100",2.9)); allT={e[0]:[] for e in ERAS}; allR={e[0]:[] for e in ERAS}
for p,inv in (("USDCHF",0),("NZDUSD",1),("EURUSD",1),("GBPUSD",1),("AUDUSD",1)):
    MAIN=p in ("USDCHF","NZDUSD")
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy"); t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    px=1/a[:,4] if inv else a[:,4]; po=1/a[:,1] if inv else a[:,1]
    df=pd.DataFrame({"c":px,"o":po},index=t); df["sd"]=(t+pd.Timedelta(hours=7)).date; df["m"]=t.hour*60+t.minute
    cl=df[(df.m<=1019)&(df.m>=1000)].groupby("sd").c.last(); en=df[(df.m>=1030)&(df.m<1040)].groupby("sd").o.first().shift(-1)
    S=pd.concat([cl.rename("cl"),en.rename("en")],axis=1).dropna(subset=["cl"]); S=S[[pd.Timestamp(i).weekday()<5 for i in S.index]]
    d=[str(i) for i in S.index]; c=S.cl.values; e=S.en.values
    def ex(k,c=c):
        for j in range(k+1,min(k+11,len(c))):
            if c[j]>c[j-1]: return j
        return min(k+10,len(c)-1)
    def r(k,c=c,e=e,ex=ex): return (c[ex(k)]-e[k])/e[k]*N-CO
    T=[];last=-1
    for k in range(3,len(c)-1):
        if k>last and c[k]<c[k-1]<c[k-2]<c[k-3] and not np.isnan(e[k]): T.append(k); last=ex(k)
    for lo,hi,yrs in ERAS:
        ok=lambda k: lo<=d[k]<hi and not("2023-02"<=d[k]<"2023-08"); tr=[k for k in T if ok(k)]; pl=np.array([r(k) for k in tr])
        if MAIN: allT[lo]+=list(pl); allR[lo].append(([i for i in range(3,len(c)-11) if ok(i) and not np.isnan(e[i])],len(pl),r))
        print(" %s%s %s n%d win%.0f%% $%.1f/yr t%.2f"%(p,"-inv" if inv else "",lo,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5))
random.seed(196)
for lo,_,_ in ERAS:
    tot=sum(allT[lo]); beat=sum(tot>sum(sum(f(k) for k in random.sample(idx,n)) for idx,n,f in allR[lo]) for _ in range(500))
    print("POOLED USDCHF+NZDinv %s n%d mean$%.2f rnd%.1f%%"%(lo,len(allT[lo]),np.mean(allT[lo]),beat/5))
