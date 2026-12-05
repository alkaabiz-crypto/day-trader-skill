import sys, numpy as np, pandas as pd
sys.path.insert(0,"/mnt/project-files/day-trader-skill-research/research/dca_ibs/code/dstfix"); from dataguard_v2 import require
np.random.seed(149)
for p,px,lot,cost in (("SPXUSD",6850,.14,.6),("NSXUSD",27065,.05,2.12)):
    require(p); a=np.load(f"/tmp/claude-0/w/v2/{p}.npy")
    t=pd.to_datetime(a[:,0],unit="ms",utc=True).tz_convert("America/New_York")
    df=pd.DataFrame({"c":a[:,4]},index=t); df["d"]=t.date; df["m"]=t.hour*60+t.minute
    marks=[630,690,750,810,870,930,960]
    rows=[]
    for mk in marks:
        x=df[(df.m<mk)&(df.m>=mk-5)].groupby("d").c.last(); rows.append(x.rename(mk))
    H=pd.concat(rows,axis=1).dropna(); s=H.index.astype(str); H=H[~((s>="2023-02-01")&(s<"2023-08-01"))]
    V=H.values; D=H.index.astype(str)
    sig=[];allx=[]
    for r,row in enumerate(V):
        for k in range(len(marks)-1):
            # exit: first higher close after k, else 16:00
            j=next((q for q in range(k+1,len(marks)) if row[q]>row[q-1]),len(marks)-1)
            pl=((row[j]/row[k]-1)*px-cost)*lot
            allx.append((D[r],pl))
            if k>=3 and row[k]<row[k-1]<row[k-2]<row[k-3]: sig.append((D[r],pl))
    for lo,hi,yrs in (("2012","2024",11.5),("2024","2100",2.9)):
        x=np.array([v for d,v in sig if lo<=d<hi]); A=np.array([v for d,v in allx if lo<=d<hi]); beat=0
        for _ in range(1000): beat+=x.sum()>np.random.choice(A,len(x),replace=False).sum()
        eq=np.cumsum(x); dd=(eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min()
        print("%s %s n%d win%.0f%% $%.0f/yr t%.2f rnd%.1f%% drop$%.0f"%(p,lo,len(x),100*(x>0).mean(),x.sum()/yrs,x.mean()/x.std()*len(x)**.5,beat/10,dd))
