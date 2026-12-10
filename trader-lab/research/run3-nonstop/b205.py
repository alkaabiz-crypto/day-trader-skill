import glob,numpy as np,pandas as pd
S="/tmp/claude-0/-home-user/a2ae9b93-f4ce-530a-aef6-aecc10044afa/scratchpad/"
def bars(c):
    x=pd.concat([pd.read_csv(f,header=None,usecols=[0,4]) for f in sorted(glob.glob(S+"b35d/bn1h/"+c+"-*.csv"))])
    ts=x[0].values.astype("int64"); ts=np.where(ts>1e14,ts//1000,ts)
    s=pd.Series(x[4].values,index=pd.to_datetime(ts,unit="ms",utc=True)+pd.Timedelta(hours=1)).sort_index(); return s[~s.index.duplicated()]
def tr(c):
    e=c[c.index.hour==1]; x=e.shift(-1)  # next entry hour = 24h later if consecutive
    gap=(e.index.to_series().shift(-1)-e.index.to_series())==pd.Timedelta(days=1)
    r=(x/e-1)[gap.values].dropna(); return pd.DataFrame({"r":r.values*1000,"wd":r.index.weekday},index=r.index)
cs=sorted({f.split("/")[-1].split("-")[0] for f in glob.glob(S+"b35d/bn1h/*-2024-01.csv")})
T={c:tr(bars(c)) for c in cs}
def m(d,wd,dr,lo,hi,cost=1.0*10/1): 
    x=d[(d.wd==wd)&(d.index>=lo)&(d.index<hi)]; return (dr*x.r-cost).mean(),len(x)
B=T["BTCUSDT"]
best=max(((m(B,w,dr,"2019","2022")[0],w,dr) for w in range(7) for dr in (1,-1)))
print("selected on BTC 2019-21: weekday",best[1],"dir",best[2],"mean bp/trade %.1f"%best[0]); _,w,dr=best
for lo,hi in (("2019","2022"),("2022","2024"),("2024","2100")):
    pool=[m(B,ww,d,lo,hi)[0] for ww in range(7) for d in (1,-1) if (ww,d)!=(w,dr)]
    v,n=m(B,w,dr,lo,hi); oth=np.mean([m(T[c],w,dr,lo,hi)[0] for c in cs if c!="BTCUSDT" and len(T[c][(T[c].index>=lo)&(T[c].index<hi)])>50])
    print(lo,"BTC n%d mean %.1f bp rnd %.0f%% | other coins mean %.1f bp"%(n,v,100*np.mean(v>np.array(pool)),oth))
