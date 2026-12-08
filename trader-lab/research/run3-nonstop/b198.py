import glob, zipfile, io, numpy as np, pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def met(c):
    parts=[]
    for f in sorted(glob.glob(S+"b198d/"+c+"-1h-*.zip")):
        with zipfile.ZipFile(f) as z: parts.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None,usecols=[0,4]))
    x=pd.concat(parts); x=x[pd.to_numeric(x[0],errors="coerce").notna()].astype(float)
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
def bars(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
def trades(c,lot,cost,usd):
    C=bars(c); M=met(c); v=C.values; t=C.index; m20=C.rolling(20).mean().values; sd=C.rolling(20).std().values; m200=C.rolling(200).mean().values
    T=[];last=-1
    for r in range(200,len(v)-12):
        if r<=last or t[r].weekday()<5 or t[r]<pd.Timestamp("2021-12-03",tz="UTC"): continue
        if v[r]<m20[r]-2*sd[r] and v[r]>m200[r]:
            w=M[(M.index<=t[r])&(M.index>t[r]-pd.Timedelta(minutes=30))]
            p=1000*(v[r+12]/v[r]-1-cost) if usd else lot*(v[r+12]-v[r]-cost*v[r])
            T.append((t[r],p,w.mean() if len(w) else np.nan)); last=r+12
    return pd.DataFrame(T,columns=["t","p","q"])
E=(("2021-12","2024"),("2024","2100"))
for c,lot,cost in (("BTCUSDT",.01,1.3e-4),("ETHUSDT",.1,2.5e-4)):
    T=trades(c,lot,cost,False)
    for lo,hi in E:
        A=T[(T.t>=lo)&(T.t<hi)&T.q.notna()]; B=A[A.q<0]
        print("%s %s all n%d mean%.2f | kept n%d mean%.2f"%(c,lo,len(A),A.p.mean(),len(B),B.p.mean()))
R={c:trades(c,0,1e-3,True) for c in "SOLUSDT DOGEUSDT AVAXUSDT DOTUSDT ATOMUSDT ETCUSDT XLMUSDT TRXUSDT FILUSDT NEARUSDT".split()}
for lo,hi in E:
    w=0;al=[];kp=[]
    for c,T in R.items():
        A=T[(T.t>=lo)&(T.t<hi)&T.q.notna()]; B=A[A.q<0]; w+=B.p.mean()>A.p.mean(); al+=list(A.p); kp+=list(B.p)
    print("FROZEN10 %s kept>all %d/10 | all n%d mean%.2f | kept n%d mean%.2f"%(lo,w,len(al),np.mean(al),len(kp),np.mean(kp)))
