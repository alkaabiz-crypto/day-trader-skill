import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
N=4200.0; COST=N*3e-4
for p in ("XAUUSD","XAGUSD"):
    random.seed(162)
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4],"l":a[:,3]},index=t); df["sd"]=(t+pd.Timedelta(hours=7)).date; df["m"]=t.hour*60+t.minute
    cl=df[(df.m>=1000)&(df.m<1020)].groupby("sd").c.last()
    en=df[(df.m>=1140)&(df.m<1150)].groupby("sd").c.first()
    lo=df.groupby("sd").l.min()
    S=pd.concat([cl.rename("cl"),en.rename("en"),lo.rename("lo")],axis=1).dropna(subset=["cl"]); d=S.index; c=S.cl.values; e=S.en.values; L=S.lo.values
    sma=pd.Series(c).rolling(100).mean().values; mn10=pd.Series(c).rolling(10).min().values
    def ex(k):
        for j in range(k+2,min(k+12,len(c))):
            if c[j]>c[j-1]: return j
        return min(k+11,len(c)-1)
    def r(k,j): return (c[j]-e[k+1])/e[k+1]*N-COST
    T=[];last=-1
    for k in range(100,len(c)-2):
        if k>last and c[k]<=mn10[k] and c[k]>sma[k] and not np.isnan(e[k+1]): j=ex(k); T.append((k,j)); last=j
    for lo_,hi,yrs in (("2000","2012",12),("2012","2024",11.5),("2024","2100",2.9)):
        tr=[(k,j) for k,j in T if lo_<=str(d[k])<hi and not ("2023-02"<=str(d[k])<"2023-08")]
        if not tr: continue
        pl=np.array([r(k,j) for k,j in tr]); eq=pk=dd=0
        for (k,j),u in zip(tr,pl):
            m=np.nanmin(L[k+1:j+1]); dd=min(dd,eq+(m-e[k+1])/e[k+1]*N-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
        idx=[i for i in range(100,len(c)-12) if lo_<=str(d[i])<hi and not ("2023-02"<=str(d[i])<"2023-08") and not np.isnan(e[i+1])]; beat=0
        for _ in range(1000): beat+=pl.sum()>sum(r(k,ex(k)) for k in random.sample(idx,len(pl)))
        print("%s L10 %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(p,lo_,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
