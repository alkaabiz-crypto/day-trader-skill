import json,numpy as np,pandas as pd,datetime as dt
Y="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/yahoo_sec/"
def ld(s):
    d=json.load(open(Y+s+".json"))["chart"]["result"][0]; a=d["indicators"]["adjclose"][0]["adjclose"]
    return pd.Series(a,index=pd.to_datetime([dt.datetime.utcfromtimestamp(t).date() for t in d["timestamp"]])).dropna()
S="XLK XLF XLE XLV XLY XLP XLI XLU XLB".split()
P=pd.DataFrame({s:ld(s) for s in S}).dropna(); P=P[P.index>="2011-12-01"]
R=P.pct_change(); F=P.shift(-1)/P-1
rng=np.random.default_rng(7)
for cost in (0.0008,0.0016):
    rows=[]
    for d in R.index[1:-1]:
        r=R.loc[d]; f=F.loc[d]
        w=r.nsmallest(2).index
        rows.append((d,f[w].mean()-cost,f.mean()-cost,[f[rng.choice(S,2,replace=False)].mean()-cost for _ in range(300)]))
    T=pd.DataFrame(rows,columns=["d","p","m","rn"]).set_index("d")
    for lo,hi in (("2012","2018"),("2018","2024"),("2024","2100"),("2012","2100")):
        A=T[(T.index>=lo)&(T.index<hi)]; rm=np.mean(np.array(list(A.rn)),axis=0)
        print("cost%dbp"%(cost*1e4/2),lo,"n%d mean/day %.5f mkt %.5f rnd %.0f%% $/yr per $1k %.0f"%(len(A),A.p.mean(),A.m.mean(),100*np.mean(A.p.mean()>rm),A.p.mean()*252*1000))
