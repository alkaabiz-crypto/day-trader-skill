import glob, numpy as np, pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def bars(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    return pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index()
for c in "SOLUSDT DOGEUSDT AVAXUSDT DOTUSDT ATOMUSDT ETCUSDT XLMUSDT TRXUSDT FILUSDT NEARUSDT".split():
    C=bars(c); v=C.values; t=C.index; m20=C.rolling(20).mean().values; sd=C.rolling(20).std().values; m200=C.rolling(200).mean().values
    last=-1
    for r in range(200,len(v)-12):
        if r<=last or t[r].weekday()<5 or t[r]<pd.Timestamp("2021-12-03",tz="UTC"): continue
        if v[r]<m20[r]-2*sd[r] and v[r]>m200[r]:
            last=r+12
            for dd in (0,1): print(c,(t[r]-pd.Timedelta(days=dd)).strftime("%Y-%m-%d"))
