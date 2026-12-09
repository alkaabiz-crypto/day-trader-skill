import glob, io, zipfile, numpy as np, pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def mk(x):
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values.astype(float),index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
def bars(c):
    return mk(pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))]))
def bars2(c):
    xs=[]
    for f in sorted(glob.glob(S+"b174d/"+c+"-1h-*.zip")):
        with zipfile.ZipFile(f) as z:
            x=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None,usecols=[0,4]); x=x[pd.to_numeric(x[0],errors="coerce").notna()]; x[0]=x[0].astype("int64"); xs.append(x)
    return mk(pd.concat(xs))
cost=2e-3
rng=np.random.default_rng(2)
def run(P,top,name,eras):
    P=P[~P.index.duplicated()]; D=P[P.index.hour==0]; D.index=D.index.normalize()
    R=D.pct_change(); F=D.shift(-1)/D-1; rows=[]
    for d in R.index[1:-1]:
        r=R.loc[d].dropna(); f=F.loc[d]
        if len(r)<8 or f[r.index].isna().any(): continue
        w=r.nlargest(3).index
        rows.append((d,f[w].mean()-cost,f[r.index].mean()-cost,[f[rng.choice(r.index,3,replace=False)].mean()-cost for _ in range(200)]))
    T=pd.DataFrame(rows,columns=["d","p","mkt","rn"]).set_index("d")
    for lo,hi in eras:
        A=T[(T.index>=lo)&(T.index<hi)]
        rm=np.mean(np.array(list(A.rn)),axis=0)
        print(name,lo,hi,"n%d mean/day %.4f mkt %.4f rnd %.0f%% $/yr/$1000 %.0f"%(len(A),A.p.mean(),A.mkt.mean(),100*np.mean(A.p.mean()>rm),A.p.mean()*365*1000))
cs=sorted({f.split("/")[-1].split("-")[0] for f in glob.glob(S+"b35d/bn1h/*-2024-01.csv")})
run(pd.DataFrame({c:bars(c) for c in cs}),3,"MAIN",(("2019","2022"),("2022","2024"),("2024","2100"),("2019","2100")))
c2=sorted({f.split("/")[-1].split("-")[0] for f in glob.glob(S+"b174d/*-1h-*.zip")})
run(pd.DataFrame({c:bars2(c) for c in c2}),3,"FROZEN15",(("2024","2100"),))
