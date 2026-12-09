import glob, numpy as np, pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def bars(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
cs=[f.split("/")[-1] for f in glob.glob(S+"b35d/bn1h/*-2024-01.csv")]; cs=sorted({c.split("-")[0] for c in cs})
P=pd.DataFrame({c:bars(c) for c in cs}); P=P[~P.index.duplicated()]
D=P[P.index.hour==0]; D.index=D.index.normalize()
R=D.pct_change(); F=D.shift(-1)/D-1   # prior-day ret, next-day ret
cost=2*1e-3/1  # round trip 10bp per side
rng=np.random.default_rng(1)
rows=[]
for d in R.index[1:-1]:
    r=R.loc[d].dropna(); f=F.loc[d]
    if len(r)<8 or f[r.index].isna().any(): continue
    w=r.nsmallest(3).index; rows.append((d,f[w].mean()-cost, f[r.index].mean()-cost,[f[rng.choice(r.index,3,replace=False)].mean()-cost for _ in range(200)]))
T=pd.DataFrame(rows,columns=["d","p","mkt","rn"]).set_index("d")
for lo,hi in (("2019","2022"),("2022","2024"),("2024","2100"),("2019","2100")):
    A=T[(T.index>=lo)&(T.index<hi)]
    rm=np.array([np.mean(x) for x in zip(*A.rn)]) if len(A) else []
    print(lo,hi,"n%d mean/day %.4f mkt %.4f rnd %.0f%%  $/yr per $1000 %.0f"%(len(A),A.p.mean(),A.mkt.mean(),100*np.mean(A.p.mean()>rm),A.p.mean()*365*1000))
