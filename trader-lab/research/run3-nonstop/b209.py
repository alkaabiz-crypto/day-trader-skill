import json,numpy as np,pandas as pd,datetime as dt,warnings
warnings.filterwarnings("ignore")
Y="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def ld(p,key="close"):
    d=json.load(open(p))["chart"]["result"][0]
    a=d["indicators"]["adjclose"][0]["adjclose"] if key=="adj" else d["indicators"]["quote"][0]["close"]
    return pd.Series(a,index=pd.to_datetime([dt.datetime.utcfromtimestamp(t).date() for t in d["timestamp"]])).dropna()
spy=ld(Y+"yahoo/SPY.json","adj"); vix=ld(Y+"yahoo_sec/%5EVIX.json"); v3=ld(Y+"yahoo_sec/%5EVIX3M.json"); v9=ld(Y+"yahoo_sec/%5EVIX9D.json")
D=pd.DataFrame({"s":spy,"v":vix,"v3":v3,"v9":v9}).dropna(); D=D[D.index>="2011-12-01"]
D["f"]=D.s.shift(-1)/D.s-1; D=D.iloc[:-1]
print(len(D),D.index[0].date(),D.index[-1].date())
rng=np.random.default_rng(9)
for name,sig in (("S1 VIX9D/VIX>1",D.v9/D.v>1),("S2 VIX/VIX3M>1",D.v/D.v3>1)):
  for cost in (0.0008,0.0016):
    for lo,hi in (("2012","2018"),("2018","2024"),("2024","2100"),("2012","2100")):
        A=D[(D.index>=lo)&(D.index<hi)]; k=sig[A.index]; r=A.f[k]
        if len(r)<5: print(name,lo,"n",len(r)); continue
        rm=np.array([A.f.values[rng.choice(len(A),len(r),replace=False)].mean() for _ in range(1000)])
        print(name,"cost%dbp"%(cost*1e4/2),lo,"n%d mean %.4f win %.0f%% rnd %.0f%%"%(len(r),(r-cost).mean(),100*((r-cost)>0).mean(),100*np.mean(r.mean()>rm)))
