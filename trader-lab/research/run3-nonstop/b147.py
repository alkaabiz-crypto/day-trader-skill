import sys, numpy as np, pandas as pd, random
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
random.seed(147)
require("XAUUSD"); a=np.load("/tmp/claude-0/w/v2/XAUUSD.npy")
t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
df=pd.DataFrame({"c":a[:,4],"l":a[:,3]},index=t); sd=(t+pd.Timedelta(hours=7)).date; df["sd"]=sd; df["m"]=t.hour*60+t.minute
cl=df[(df.m>=1000)&(df.m<1020)].groupby("sd").c.last()   # ~16:40-17:00
en=df[(df.m>=1085)&(df.m<1095)].groupby("sd").c.first()  # 18:05 (belongs to next session day)
lo=df.groupby("sd").l.min()
S=pd.concat([cl.rename("cl"),en.rename("en"),lo.rename("lo")],axis=1).dropna(subset=["cl"]); d=S.index; c=S.cl.values; e=S.en.values; L=S.lo.values
def ex(k):
    for j in range(k+2,min(k+12,len(c))):
        if c[j]>c[j-1]: return j
    return min(k+11,len(c)-1)
T=[];last=-1
for k in range(3,len(c)-2):
    if k>last and c[k]<c[k-1]<c[k-2]<c[k-3] and not np.isnan(e[k+1]): j=ex(k); T.append((k,j)); last=j
for lo_,hi,yrs in (("2012","2024",12),("2024","2100",2.9)):
    tr=[(k,j) for k,j in T if lo_<=str(d[k])<hi and not ("2023-02"<=str(d[k])<"2023-08")]
    pl=np.array([(c[j]-e[k+1])*4200/c[j]-.3 for k,j in tr])
    eq=pk=dd=0
    for (k,j),u in zip(tr,pl):
        m=np.nanmin(L[k+1:j+1]); dd=min(dd,eq+(m-e[k+1])*4200/c[j]-pk); eq+=u; pk=max(pk,eq); dd=min(dd,eq-pk)
    idx=[i for i in range(3,len(c)-12) if lo_<=str(d[i])<hi and not np.isnan(e[i+1])]; beat=0
    for _ in range(1000): beat+=pl.sum()>sum((c[ex(k)]-e[k+1])*4200/c[ex(k)]-.3 for k in random.sample(idx,len(pl)))
    print("XAU DN3 %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(lo_,len(pl),100*(pl>0).mean(),pl.sum()/yrs,pl.mean()/pl.std()*len(pl)**.5,beat/10,dd))
