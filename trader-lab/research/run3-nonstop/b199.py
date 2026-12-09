import glob, zipfile, io, numpy as np, pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def oi(c):
    parts=[]
    for f in sorted(glob.glob(S+"b188d/"+c+"-metrics-*.zip")):
        with zipfile.ZipFile(f) as z: parts.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),usecols=["create_time","sum_open_interest"]))
    x=pd.concat(parts); return pd.Series(x.sum_open_interest.values.astype(float),index=pd.to_datetime(x.create_time,utc=True)).sort_index()
def bars(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
R={}
CO={"BTCUSDT":(.01,1.3e-4),"ETHUSDT":(.1,2.5e-4)}
import sys
DATES="dates" in sys.argv; need=set()
for c in "BTCUSDT ETHUSDT SOLUSDT DOGEUSDT AVAXUSDT DOTUSDT ATOMUSDT ETCUSDT XLMUSDT TRXUSDT FILUSDT NEARUSDT".split():
    cost=1e-3
    C=bars(c); O=oi(c) if not DATES else pd.Series(dtype=float); v=C.values; t=C.index
    m20=C.rolling(20).mean().values; sd=C.rolling(20).std().values; m200=C.rolling(200).mean().values
    T=[];last=-1
    for r in range(200,len(v)-12):
        if r<=last or t[r].weekday()>=5 or t[r]<pd.Timestamp("2021-12-03",tz="UTC"): continue
        if v[r]<m20[r]-2*sd[r] and v[r]>m200[r]:
            need.add((c,t[r].date())); need.add((c,(t[r]-pd.Timedelta(hours=24)).date()))
            if DATES: last=r+12; continue
            a=O.asof(t[r]); b=O.asof(t[r]-pd.Timedelta(hours=24))
            T.append((t[r],(CO[c][0]*(v[r+12]-v[r]-CO[c][1]*v[r])) if c in CO else 1000*(v[r+12]/v[r]-1-cost),a/b-1 if a==a and b==b else np.nan)); last=r+12
    if DATES: continue
    T=pd.DataFrame(T,columns=["t","p","d"]); print(c,"oi coverage %.2f"%T.d.notna().mean())
    def dd(p): eq=np.cumsum(p); return (eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min() if len(p) else 0
    R[c]=T
    for lo,hi,yrs in (("2021-12","2024",2.08),("2024","2100",2.85)):
        A=T[(T.t>=lo)&(T.t<hi)]; B=A[A.d<0]; X=A[~(A.d<0)]
        print(" %s ALL n%d $%.0f/yr mean%.2f drop$%.0f | KEEP(OI down) n%d $%.0f/yr mean%.2f drop$%.0f | SKIP n%d mean%.2f"%(lo,len(A),A.p.sum()/yrs,A.p.mean(),dd(A.p.values),len(B),B.p.sum()/yrs,B.p.mean(),dd(B.p.values),len(X),X.p.mean()))

if DATES:
    import os
    for c,d in sorted(need):
        f=S+"b188d/%s-metrics-%s.zip"%(c,d)
        if not os.path.exists(f): print(c,d)
    sys.exit()
for lo,hi in (("2021-12","2024"),("2024","2100")):
    win=0; allp=[]; keep=[]
    for c,T in R.items():
        if c in CO: continue
        A=T[(T.t>=lo)&(T.t<hi)&T.d.notna()]; B=A[A.d<0]; win+=B.p.mean()>A.p.mean(); allp+=list(A.p); keep+=list(B.p)
    print("POOLED %s coins kept>all %d/10 | all n%d mean%.2f | kept n%d mean%.2f"%(lo,win,len(allp),np.mean(allp),len(keep),np.mean(keep)))
