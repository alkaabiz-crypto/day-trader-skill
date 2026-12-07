import glob, zipfile, io, numpy as np, pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def fund(c):
    parts=[]
    for f in sorted(glob.glob(S+"b187d/"+c+"-fundingRate-*.zip")):
        with zipfile.ZipFile(f) as z:
            x=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
            parts.append(x.iloc[:,[0,2]] if x.shape[1]>=3 else x.iloc[:,[0,1]])
    x=pd.concat(parts); x.columns=["t","r"]; x=x[pd.to_numeric(x.t,errors="coerce").notna()].astype(float)
    return pd.Series(x.r.values,index=pd.to_datetime(x.t.values.astype("int64"),unit="ms",utc=True)).sort_index()
def bars(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
for c,lot,cost in (("BTCUSDT",.01,1.3e-4),("ETHUSDT",.1,2.5e-4)):
    C=bars(c); F=fund(c); v=C.values; t=C.index
    m20=C.rolling(20).mean().values; sd=C.rolling(20).std().values; m200=C.rolling(200).mean().values
    fi=F.reindex(t,method="ffill").values
    T=[];last=-1
    for r in range(200,len(v)-12):
        if r<=last or t[r].weekday()<5: continue
        if v[r]<m20[r]-2*sd[r] and v[r]>m200[r]:
            pnl=lot*(v[r+12]-v[r]-cost*v[r]); T.append((t[r],pnl,fi[r])); last=r+12
    T=pd.DataFrame(T,columns=["t","p","f"]); T=T[T.t>="2019-09-15"]
    print(c,"fund coverage",T.f.notna().mean())
    for lo,hi,yrs in (("2019","2024",4.3),("2024","2100",2.85)):
        k=(T.t>=lo)&(T.t<hi); A=T[k]; B=A[A.f<=1e-4]; X=A[A.f>1e-4]
        def dd(p): eq=np.cumsum(p); return (eq-np.maximum.accumulate(np.r_[0,eq])[1:]).min() if len(p) else 0
        print(" %s ALL n%d $%.0f/yr mean%.2f drop$%.0f | KEEP n%d $%.0f/yr mean%.2f drop$%.0f | SKIPPED n%d mean%.2f"%(lo,len(A),A.p.sum()/yrs,A.p.mean(),dd(A.p.values),len(B),B.p.sum()/yrs,B.p.mean(),dd(B.p.values),len(X),X.p.mean() if len(X) else 0))
